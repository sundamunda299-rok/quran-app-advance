package com.aaris.quran.core;

import java.util.Arrays;
import java.util.Collections;

/** Deterministic burst/backpressure checks; no sleeps, UI, recognizer, or network required. */
public final class VoiceDispatchChecks {
    private static int checks;
    public static void main(String[] args){System.out.println("Voice dispatch checks passed: "+run());}
    public static int run(){checks=0;burstsAndFinal();duplicateFinal();orderedAlternatives();staleCompletionAndReset();failedWorkAllowsLaterSpeechRetry();negationCorrection();return checks;}

    private static void burstsAndFinal(){
        VoiceTranscript transcript=new VoiceTranscript();VoiceDispatchQueue queue=new VoiceDispatchQueue(3);
        for(int i=0;i<=17;i++){
            queue.offer(transcript.accept(1,Collections.singletonList("partial word"+i),false,i*20),i*20);
            require(queue.poll(i*20)==null,"Rapid changing partials settle instead of creating a search per callback");
        }
        require(queue.nextDelayMs(340)==10,"A sustained burst cannot postpone retrieval past the bounded max wait");
        VoiceDispatchQueue.Ticket first=queue.poll(350);
        require(first!=null&&first.update.hypotheses.get(0).equals("partial word17"),"The first due ticket contains the newest bounded partial");
        for(int i=18;i<=100;i++){
            queue.offer(transcript.accept(1,Collections.singletonList("partial word"+i),false,i*20),i*20);
            require(queue.poll(i*20)==null&&queue.isBusy(),"At most one retrieval remains active under continuous provider bursts");
        }
        VoiceTranscript.Update finalText=transcript.accept(1,Collections.singletonList("final corrected phrase"),true,2010);
        queue.offer(finalText,2010);
        require(queue.hasPending()&&queue.nextDelayMs(2010)==Long.MAX_VALUE,"A final becomes pending without cancelling active useful work");
        require(!queue.isLatest(first.id),"The UI can identify that newer recognized text exists");
        require(queue.complete(first.id),"The actual render/error/timeout releases exactly its ticket");
        require(queue.nextDelayMs(2011)==0,"A final is immediately eligible after the current retrieval completes");
        VoiceDispatchQueue.Ticket latest=queue.poll(2011);
        require(latest!=null&&latest.update==finalText&&latest.id!=first.id,"Only the newest final survives the pending slot");
        require(queue.isLatest(latest.id),"The newly issued final is current");
        require(!queue.complete(first.id)&&queue.isActive(latest.id),"A duplicate old completion cannot release the new active final");
    }

    private static void duplicateFinal(){
        VoiceTranscript transcript=new VoiceTranscript();VoiceDispatchQueue queue=new VoiceDispatchQueue();
        VoiceTranscript.Update partial=transcript.accept(1,Collections.singletonList("कुत्ता पानी"),false,0);
        queue.offer(partial,0);require(queue.poll(119)==null,"An unstable first partial has a short settle window");
        VoiceDispatchQueue.Ticket ticket=queue.poll(120);require(ticket!=null,"Stable partial can search before finality");
        VoiceTranscript.Update done=transcript.accept(1,Collections.singletonList("कुत्ता पानी"),true,130);
        require(done!=null&&done.isFinal&&!done.retrievalChanged,"Final publication is separate from text identity");
        require(!queue.offer(done,130)&&!queue.hasPending(),"Same-word final does not duplicate the in-flight retrieval");
        queue.complete(ticket.id);
        require(queue.nextDelayMs(500)==Long.MAX_VALUE&&queue.poll(500)==null,"There is no trailing duplicate search after finality");
    }

    private static void orderedAlternatives(){
        VoiceTranscript transcript=new VoiceTranscript();VoiceDispatchQueue queue=new VoiceDispatchQueue(3);
        queue.offer(transcript.accept(1,Arrays.asList("one","two","three","four","five"),false,0),0);
        VoiceDispatchQueue.Ticket first=queue.poll(120);require(first!=null,"Initial N-best ticket exists");
        VoiceTranscript.Update lowRank=transcript.accept(1,Arrays.asList("one","two","three","different fourth","different fifth"),false,150);
        require(lowRank.retrievalChanged&&!queue.offer(lowRank,150),"Changes outside the consumer's top-three budget do not churn retrieval");
        VoiceTranscript.Update reordered=transcript.accept(1,Arrays.asList("two","one","three","four","five"),false,200);
        require(queue.offer(reordered,200)&&queue.hasPending(),"A provider's changed primary/secondary order remains meaningful");
        queue.complete(first.id);VoiceDispatchQueue.Ticket second=queue.poll(320);
        require(second!=null&&second.update.hypotheses.get(0).equals("two"),"The queue preserves provider order, not a sorted alternative set");
    }

    private static void staleCompletionAndReset(){
        VoiceTranscript transcript=new VoiceTranscript();VoiceDispatchQueue queue=new VoiceDispatchQueue();
        VoiceTranscript.Update old=transcript.accept(1,Collections.singletonList("older text"),false,0);
        queue.offer(old,0);VoiceDispatchQueue.Ticket first=queue.poll(120);
        queue.reset();require(!queue.isBusy()&&!queue.hasPending(),"Stop/reset removes all pending and active ownership");
        transcript.reset();VoiceTranscript.Update fresh=transcript.accept(1,Collections.singletonList("newer text"),true,130);
        queue.offer(fresh,130);VoiceDispatchQueue.Ticket second=queue.poll(130);
        require(second!=null&&second.id!=first.id,"Reset never reuses an in-flight ticket identity");
        require(!queue.complete(first.id)&&queue.isActive(second.id),"Late completion from an old session is fenced");
        queue.offer(old,140);require(queue.isLatest(second.id)&&!queue.hasPending(),"An older published revision cannot overwrite newer text");
        require(queue.complete(second.id)&&!queue.complete(second.id),"Each ticket completes at most once");
    }

    private static void negationCorrection(){
        VoiceTranscript transcript=new VoiceTranscript();VoiceDispatchQueue queue=new VoiceDispatchQueue();
        queue.offer(transcript.accept(1,Collections.singletonList("يدخل الجنة"),false,0),0);
        VoiceDispatchQueue.Ticket first=queue.poll(120);
        VoiceTranscript.Update correction=transcript.accept(1,Collections.singletonList("لا يدخل الجنة"),true,150);
        queue.offer(correction,150);queue.complete(first.id);
        VoiceDispatchQueue.Ticket finalText=queue.poll(150);
        require(finalText!=null&&finalText.update.hypotheses.get(0).equals("لا يدخل الجنة"),"A final adding negation is never hidden by a similarity/length stability heuristic");
    }

    private static void failedWorkAllowsLaterSpeechRetry(){
        VoiceTranscript transcript=new VoiceTranscript();VoiceDispatchQueue queue=new VoiceDispatchQueue();
        queue.offer(transcript.accept(1,Collections.singletonList("same remembered phrase"),true,0),0);
        VoiceDispatchQueue.Ticket failed=queue.poll(0);
        require(queue.complete(failed.id,false),"Failure releases only its active ticket");
        require(!queue.hasPending()&&queue.nextDelayMs(100)==Long.MAX_VALUE&&queue.poll(100)==null,
            "Failure itself never creates an automatic retry loop");
        VoiceTranscript.Update spokenAgain=transcript.accept(2,Collections.singletonList("same remembered phrase"),true,6001);
        require(queue.offer(spokenAgain,6001),"A new speech revision can retry the same query after failed work");
        VoiceDispatchQueue.Ticket retry=queue.poll(6001);
        require(retry!=null&&retry.id!=failed.id,"Retry receives a new active ticket");
        require(!queue.complete(failed.id,false)&&queue.isActive(retry.id)&&queue.isLatest(retry.id),
            "A stale failed completion cannot clear the current query's active state or dedup identity");
        queue.complete(retry.id);
        require(!queue.offer(transcript.accept(3,Collections.singletonList("same remembered phrase"),true,12002),12002),
            "Successfully completed identical text remains deduplicated");

        queue.reset();transcript.reset();
        queue.offer(transcript.accept(1,Collections.singletonList("first phrase"),true,13000),13000);
        VoiceDispatchQueue.Ticket older=queue.poll(13000);
        VoiceTranscript.Update newest=transcript.accept(2,Collections.singletonList("newest phrase"),true,19001);
        queue.offer(newest,19001);
        require(queue.complete(older.id,false)&&queue.hasPending(),"Failure preserves the newest pending speech");
        VoiceDispatchQueue.Ticket next=queue.poll(19001);
        require(next!=null&&next.update==newest,"Pending work is dispatched instead of retrying the failed older query");
    }

    private static void require(boolean condition,String message){checks++;if(!condition)throw new AssertionError(message);}
}
