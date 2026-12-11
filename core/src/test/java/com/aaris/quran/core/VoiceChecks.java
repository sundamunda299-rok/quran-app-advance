package com.aaris.quran.core;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/** Deterministic microphone-intent and transcript regressions; no microphone/network required. */
public final class VoiceChecks {
    private static int checks;

    public static void main(String[] args) {
        run();
        System.out.println("Voice session and transcript checks passed: " + checks);
    }

    public static int run() {
        checks = 0;
        persistentSilence();
        pendingFinalAndStaleEvents();
        retryAndLifecycle();
        transcriptRevisions();
        transcriptBoundaries();
        boundedHypotheses();
        return checks;
    }

    private static void persistentSilence() {
        VoiceSessionPolicy p = new VoiceSessionPolicy();
        p.start(0);
        long clock = 0;
        int rounds = 0;
        while (clock < 10 * 60 * 1000) {
            long epoch = p.epoch(), request = p.begin(clock);
            require(request != 0, "Every silence interval can start a request");
            require(p.begin(clock) == 0, "A second recognizer cannot overlap a listening request");
            clock += 6000;
            VoiceSessionPolicy.End cause = rounds % 2 == 0 ? VoiceSessionPolicy.End.SILENCE : VoiceSessionPolicy.End.NO_MATCH;
            require(p.finish(epoch, request, cause, clock), "Silence endpoint completes its request");
            require(p.isEnabled(), "Ten-minute silence/no-match sequence must not turn the user's switch off");
            require(!p.finish(epoch, request, cause, clock), "Duplicate endpoint cannot schedule an extra restart");
            require(p.begin(p.nextStartAt() - 1) == 0, "Rearm respects the minimum provider gap");
            clock = p.nextStartAt();
            rounds++;
        }
        require(rounds > 90, "Test simulates the full ten-minute quiet interval");
        long epoch = p.epoch(), request = p.begin(clock);
        require(p.finish(epoch, request, VoiceSessionPolicy.End.RESULT, clock + 1000), "Speech after long silence is accepted");
        require(p.isEnabled(), "A recognized phrase does not stop the persistent microphone");
    }

    private static void pendingFinalAndStaleEvents() {
        VoiceSessionPolicy p = new VoiceSessionPolicy();
        p.start(0);
        long epoch = p.epoch(), first = p.begin(0);
        // onEndOfSpeech is not a terminal event. Even a long recognition response
        // must not cause a second request until the Android owner ends the first.
        require(p.begin(300000) == 0, "A five-minute active request remains singular until a terminal event");
        require(p.accepts(epoch, first), "Active recognition tokens survive a long utterance");
        p.finish(epoch, first, VoiceSessionPolicy.End.TRANSIENT, 300000);
        long due = p.nextStartAt();
        p.stop();
        require(!p.isEnabled() && p.begin(due + 60000) == 0, "Stopping while retry is queued prevents restart");
        require(!p.accepts(epoch, first), "Late callbacks after stop cannot change search or UI");
        p.start(due + 60000);
        long nextEpoch = p.epoch(), second = p.begin(due + 60000);
        require(second != first && nextEpoch != epoch, "New session has new epoch and request identity");
        require(!p.finish(epoch, first, VoiceSessionPolicy.End.RESULT, due + 60001), "Old final cannot finish the new microphone request");
        require(p.accepts(nextEpoch, second), "Stale event leaves new request active");
    }

    private static void retryAndLifecycle() {
        VoiceSessionPolicy p = new VoiceSessionPolicy();
        p.start(0);
        long clock = 0, previousDelay = 0;
        for (int i = 0; i < 20; i++) {
            long e = p.epoch(), r = p.begin(clock);
            p.finish(e, r, VoiceSessionPolicy.End.TRANSIENT, clock);
            long delay = p.nextStartAt() - clock;
            require(delay >= previousDelay && delay <= 10000, "Transient failures back off without runaway delay");
            previousDelay = delay;
            clock = p.nextStartAt();
        }
        require(previousDelay == 10000 && p.isEnabled(), "Busy providers reach bounded retry while user's intent stays armed");
        long e = p.epoch(), r = p.begin(clock);
        p.finish(e, r, VoiceSessionPolicy.End.SILENCE, clock);
        require(p.consecutiveFailures() == 0, "Silence is normal input, not an accumulating provider failure");
        clock = p.nextStartAt();
        r = p.begin(clock);e = p.epoch();
        p.setForeground(false, clock + 10);
        require(p.isEnabled() && !p.isForeground(), "Background suspension preserves only the user's intent");
        require(!p.accepts(e, r) && p.begin(clock + 10000) == 0, "Suspended audio callbacks and restarts are rejected");
        p.setForeground(true, clock + 20000);
        require(p.begin(clock + 20000) != 0, "Foreground return can resume a still-armed session");
        e=p.epoch();r=p.activeRequest();
        p.finish(e,r,VoiceSessionPolicy.End.FATAL,clock+20001);
        require(!p.isEnabled() && p.begin(clock+40000)==0,"Permission/model failure must not retry forever");
        p.start(clock+40000);require(p.begin(clock+40000)!=0,"An explicit new start can retry after a corrected fatal condition");
        p.close();p.start(clock+50000);
        require(p.isClosed()&&!p.isEnabled()&&p.begin(clock+50000)==0,"Closed activity cannot resurrect capture");

        VoiceSessionPolicy limited=new VoiceSessionPolicy();limited.start(0);clock=0;
        for(int i=0;i<12;i++){
            long request=limited.begin(clock);
            limited.finish(limited.epoch(),request,VoiceSessionPolicy.End.RATE_LIMIT,clock);
            require(limited.nextStartAt()-clock>=5000&&limited.nextStartAt()-clock<=30000,"Rate limits avoid a tight retry loop");
            clock=limited.nextStartAt();
        }
    }

    private static void transcriptRevisions() {
        VoiceTranscript t=new VoiceTranscript();
        VoiceTranscript.Update first=t.accept(1,Arrays.asList("अल हम दो", "अल हम्दु"),false,100);
        require(first!=null&&!first.isFinal&&first.hypotheses.size()==2,"N-best partials are retained as alternatives");
        VoiceTranscript.Update correction=t.accept(1,Collections.singletonList("अलहम्दुलिल्लाह"),false,200);
        require(correction.displayText.equals("अलहम्दुलिल्लाह"),"Partial corrections replace text instead of duplicating it");
        require(t.accept(1,Collections.singletonList("अलहम्दुलिल्लाह"),false,250)==null,"Identical partial does not trigger another search");
        VoiceTranscript.Update done=t.accept(1,Collections.singletonList("अलहम्दुलिल्लाह"),true,300);
        require(done!=null&&done.isFinal,"A final is delivered even if its words equal the last partial");
        require(t.accept(1,Collections.singletonList("अलहम्दुलिल्लाह"),true,310)==null,"A final is committed only once");
        require(t.accept(1,Collections.singletonList("stale correction"),false,320)==null,"Finalized utterances ignore delayed partials");
        VoiceTranscript.Update next=t.accept(2,Collections.singletonList("رب العالمين"),true,1000);
        require(next.displayText.equals("अलहम्दुलिल्लाह رب العالمين"),"Adjacent utterances retain useful rolling context");
        require(next.utteranceHypotheses.get(0).equals("رب العالمين"),"Caller can retrieve current utterance without old context");
        require(t.accept(1,Collections.singletonList("stale"),true,1100)==null,"Older utterance cannot overwrite newer text");
        VoiceTranscript.Update partial=t.accept(3,Collections.singletonList("uncertain provisional"),false,1200);
        require(partial!=null,"Next partial exists");t.discardPartial(3);
        VoiceTranscript.Update fourth=t.accept(4,Collections.singletonList("new phrase"),true,2000);
        require(!fourth.displayText.contains("uncertain"),"No-match partial is not committed to future context");
    }

    private static void transcriptBoundaries() {
        VoiceTranscript t=new VoiceTranscript();
        t.accept(1,Collections.singletonList("previous unrelated question"),true,1000);
        VoiceTranscript.Update fresh=t.accept(2,Collections.singletonList("إنما الأعمال بالنيات"),true,6001);
        require(fresh.displayText.equals("إنما الأعمال بالنيات"),"A pause over five seconds starts an uncontaminated new query");
        t.reset();
        t.accept(10,Collections.singletonList("فَبِأَيِّ آلَاءِ رَبِّكُمَا تُكَذِّبَانِ"),true,1);
        VoiceTranscript.Update repeated=t.accept(11,Collections.singletonList("فَبِأَيِّ آلَاءِ رَبِّكُمَا تُكَذِّبَانِ"),true,1000);
        require(count(repeated.displayText,"تُكَذِّبَانِ")==2,"A genuinely repeated Quran refrain is not erased");
        t.reset();t.accept(1,Collections.singletonList("one two three four"),true,1);
        VoiceTranscript.Update overlap=t.accept(2,Collections.singletonList("three four five six"),true,500);
        require(overlap.displayText.equals("one two three four five six"),"Multi-word streaming boundary overlap is joined once");
        t.reset();t.accept(1,Collections.singletonList("الله"),true,1);
        VoiceTranscript.Update repeatedWord=t.accept(2,Collections.singletonList("الله أكبر"),true,300);
        require(repeatedWord.displayText.equals("الله الله أكبر"),"Single repeated words are not guessed away");
    }

    private static void boundedHypotheses() {
        VoiceTranscript t=new VoiceTranscript();long clock=0;
        for(int i=1;i<=300;i++){
            List<String> candidates=new ArrayList<>();
            for(int j=0;j<8;j++)candidates.add("word"+i+" alternative"+j+" ending");
            candidates.add(0,candidates.get(0));
            VoiceTranscript.Update u=t.accept(i,candidates,true,clock+=1000);
            require(u.hypotheses.size()<=5&&u.utteranceHypotheses.size()<=5,"N-best cost is bounded over five minutes");
            require(words(u.displayText)<=48,"Five minutes of speech never fills UI with unbounded dictation");
            for(String q:u.hypotheses)require(words(q)<=24,"Retrieval uses a bounded rolling query");
        }
        t.reset();
        String exact="قَالَ\u00a0رَسُولُ\u2003اللهِ ﷺ";
        VoiceTranscript.Update u=t.accept(1,Arrays.asList(null,"",exact,exact),true,0);
        require(u.displayText.equals("قَالَ رَسُولُ اللهِ ﷺ")&&u.hypotheses.size()==1,"Only whitespace is cleaned; scripture characters/diacritics remain unchanged");
        require(t.accept(2,Arrays.asList(null," \t"),false,10)==null,"Empty alternatives cannot wipe the recognized text");
        boolean immutable=false;try{u.hypotheses.add("mutation");}catch(UnsupportedOperationException expected){immutable=true;}
        require(immutable,"Published hypotheses cannot be mutated by UI consumers");
        t.reset();String massive="😀".repeat(10000);
        VoiceTranscript.Update bounded=t.accept(1,Collections.singletonList(massive),true,0);
        require(bounded.displayText.length()<=VoiceTranscript.DISPLAY_CHARS,"A malformed provider's unbroken token still has a display bound");
        require(bounded.hypotheses.get(0).length()<=VoiceTranscript.SEARCH_CHARS,"An unbroken provider token still has a retrieval bound");
        require(!Character.isLowSurrogate(bounded.displayText.charAt(0)),"Character limits do not create an unpaired leading UTF-16 surrogate");
    }

    private static int words(String value){return value.trim().isEmpty()?0:value.trim().split("\\s+").length;}
    private static int count(String value,String needle){int n=0,at=0;while((at=value.indexOf(needle,at))>=0){n++;at+=needle.length();}return n;}
    private static void require(boolean value,String message){checks++;if(!value)throw new AssertionError(message);}
}
