package com.aaris.quran.core;

import java.util.Arrays;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Provider-origin alternatives may aid search without rewriting the displayed primary. */
public final class VoiceBeamChecks {
    private static int checks;
    public static void main(String[] args){run();System.out.println("Voice alternative-context checks passed: "+checks);}
    public static int run(){
        checks=0;historicalAlternativeSurvivesEndpoint();rankSumReachesTheConsumerBudget();
        alternativeContextLifecycle();longSessionBoundsAndLiteralOrigins();modeAwareDispatch();return checks;
    }
    private static void historicalAlternativeSurvivesEndpoint(){
        VoiceTranscript transcript=new VoiceTranscript();
        VoiceTranscript.Update first=transcript.accept(1,Arrays.asList("لا الأعمال","إنما الأعمال"),true,0);
        require(first.hypotheses.size()==2,"The provider supplies both earlier alternatives");
        VoiceTranscript.Update next=transcript.accept(2,Collections.singletonList("بالنيات"),true,1000);
        require(next.displayText.equals("لا الأعمال بالنيات"),"The displayed primary is never corrected against a source");
        require(next.hypotheses.get(0).equals(next.displayText),"Provider-primary wording stays first");
        require(next.hypotheses.contains("إنما الأعمال بالنيات"),"A prior provider alternative must survive the next utterance endpoint");
        require(next.primaryContextHypotheses.equals(Collections.singletonList("لا الأعمال بالنيات")),
            "Historical alternatives cannot enter reader continuity evidence");
        require(next.utteranceHypotheses.equals(Collections.singletonList("بالنيات")),
            "The current utterance remains separate from assembled recent speech");
        transcript.reset();
        transcript.accept(1,Arrays.asList("لَا","إِنَّمَا"),true,0);
        VoiceTranscript.Update exactSource=transcript.accept(2,Collections.singletonList("الأَعْمَالُ"),true,1);
        require(exactSource.hypotheses.equals(Arrays.asList("لَا الأَعْمَالُ","إِنَّمَا الأَعْمَالُ")),
            "Assembly preserves the provider's actual letters, vowel marks and negative words");
    }
    private static void rankSumReachesTheConsumerBudget(){
        VoiceTranscript transcript=new VoiceTranscript();
        transcript.accept(1,Arrays.asList("p0","p1","p2","p3","p4"),true,0);
        VoiceTranscript.Update update=transcript.accept(2,Arrays.asList("c0","c1","c2","c3","c4"),false,1);
        require(update.hypotheses.equals(Arrays.asList("p0 c0","p0 c1","p1 c0","p0 c2","p1 c1")),
            "Stable interleaving keeps a historical alternative inside the first-three search budget");
        require(update.primaryContextHypotheses.equals(Arrays.asList("p0 c0","p0 c1","p0 c2","p0 c3","p0 c4")),
            "The reader retains current alternatives only under the primary historical wording");
        require(update.displayText.equals("p0 c0"),"Secondary histories do not rewrite visible text");
        VoiceTranscript.Update done=transcript.accept(2,Arrays.asList("c0","c1","c2","c3","c4"),true,2);
        require(done!=null&&done.isFinal&&!done.retrievalChanged,
            "An unchanged final preserves finality without creating another retrieval");
        requireImmutable(done.hypotheses);requireImmutable(done.primaryContextHypotheses);requireImmutable(done.utteranceHypotheses);
        List<String> snapshot=new ArrayList<>(done.hypotheses);transcript.reset();
        require(done.hypotheses.equals(snapshot),"Reset cannot mutate a published snapshot");
    }
    private static void alternativeContextLifecycle(){
        VoiceTranscript transcript=new VoiceTranscript();
        transcript.accept(1,Arrays.asList("original","alternative"),true,0);
        transcript.accept(2,Arrays.asList("discarded partial","discarded other"),false,1);
        transcript.discardPartial(2);
        VoiceTranscript.Update continuation=transcript.accept(3,Collections.singletonList("continuation"),true,2);
        require(continuation.hypotheses.equals(Arrays.asList("original continuation","alternative continuation")),
            "An unfinalized utterance contributes no historical alternatives");
        require(transcript.accept(4,Collections.singletonList(""),false,100)==null,
            "Empty callbacks publish no replacement text or historical beam");
        VoiceTranscript.Update fresh=transcript.accept(4,Arrays.asList("fresh","fresh alternative"),true,6003);
        require(fresh.hypotheses.equals(fresh.utteranceHypotheses)&&fresh.primaryContextHypotheses.equals(fresh.hypotheses),
            "A long pause expires every old alternative, even after an empty callback");
        require(transcript.accept(3,Collections.singletonList("stale earlier words"),true,6004)==null,
            "A stale final cannot restore an expired alternative context");
        long revision=fresh.revision;transcript.reset();
        VoiceTranscript.Update reset=transcript.accept(1,Collections.singletonList("new session"),true,6005);
        require(reset.hypotheses.equals(Collections.singletonList("new session"))&&reset.primaryContextHypotheses.equals(reset.hypotheses),
            "Reset clears both search and reader histories");
        require(reset.revision>revision,"Alternative history does not reset callback revision identity");
    }
    private static void longSessionBoundsAndLiteralOrigins(){
        VoiceTranscript transcript=new VoiceTranscript();Set<String> suppliedWords=new HashSet<>();
        boolean bounded=true,primaryUnchanged=true,wordsAttested=true;
        for(int utterance=1;utterance<=300;utterance++){
            List<String> choices=new ArrayList<>();
            for(int alternative=0;alternative<5;alternative++){
                String word="word"+utterance+"alternative"+alternative;choices.add(word);suppliedWords.add(word);
            }
            VoiceTranscript.Update update=transcript.accept(utterance,choices,true,utterance*1000);
            bounded&=update.hypotheses.size()<=5&&update.primaryContextHypotheses.size()<=5;
            primaryUnchanged&=update.hypotheses.get(0).equals(update.primaryContextHypotheses.get(0));
            for(String phrase:update.hypotheses){
                bounded&=phrase.split(" ").length<=25&&phrase.length()<=VoiceTranscript.SEARCH_CHARS+VoiceTranscript.NEGATION_CONTEXT_CHARS+1;
                for(String word:phrase.split(" "))wordsAttested&=suppliedWords.contains(word);
            }
        }
        require(bounded,"Five minutes of N-best endpoints never creates an unbounded history/product");
        require(primaryUnchanged,"Primary query identity remains the same throughout a long session");
        require(wordsAttested,"Every assembled search word came from a provider-supplied utterance");
    }
    private static void modeAwareDispatch(){
        VoiceTranscript transcript=new VoiceTranscript();
        transcript.accept(1,Arrays.asList("p0","p1"),true,0);
        VoiceTranscript.Update first=transcript.accept(2,Arrays.asList("c0","c1","c2"),false,1);
        VoiceDispatchQueue search=new VoiceDispatchQueue(3),follow=new VoiceDispatchQueue(3);
        require(search.offer(first,0)&&follow.offer(first,0,true),"Both consumers receive their initial evidence");
        VoiceDispatchQueue.Ticket searchTicket=search.poll(120),followTicket=follow.poll(120);
        require(searchTicket!=null&&followTicket!=null,"Settled initial requests dispatch");
        search.complete(searchTicket.id);follow.complete(followTicket.id);
        VoiceTranscript.Update revised=transcript.accept(2,Arrays.asList("c0","c1","corrected third"),false,2);
        require(first.hypotheses.subList(0,3).equals(revised.hypotheses.subList(0,3)),
            "This revision leaves search's consumed beam unchanged");
        require(!first.primaryContextHypotheses.subList(0,3).equals(revised.primaryContextHypotheses.subList(0,3)),
            "The same revision changes the reader's third current alternative");
        require(!search.offer(revised,200),"An unchanged top-three search beam does not cause redundant retrieval");
        require(follow.offer(revised,200,true),"Reader evidence cannot be deduplicated using the search beam");
        VoiceDispatchQueue.Ticket correction=follow.poll(320);
        require(correction!=null&&correction.update==revised,"Reader gets the exact newest transcript metadata");
    }
    private static void requireImmutable(List<String> values){
        boolean immutable=false;try{values.add("mutation");}catch(UnsupportedOperationException expected){immutable=true;}
        require(immutable,"Published transcript alternatives must be immutable");
    }
    private static void require(boolean value,String message){checks++;if(!value)throw new AssertionError(message);}
}
