package com.aaris.quran;

import static org.junit.Assert.*;
import android.Manifest;
import android.os.Bundle;
import android.os.Looper;
import android.speech.RecognitionSupport;
import android.speech.SpeechRecognizer;
import android.widget.EditText;
import com.aaris.quran.core.VoiceDispatchQueue;
import com.aaris.quran.core.VoiceTranscript;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.time.Duration;
import java.util.Arrays;
import java.util.Collections;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.Shadows;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;
import org.robolectric.annotation.LooperMode;
import org.robolectric.shadows.ShadowSpeechRecognizer;

/** Actual Activity, source stores and search workers; only recognized-text callbacks are supplied. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk=35,application=QuranApp.class,qualifiers="w412dp-h892dp-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public final class VoiceDispatchTest {
    private QuranApp app;
    @Before public void ready() throws Exception {
        app=(QuranApp)RuntimeEnvironment.getApplication();AtomicBoolean ready=new AtomicBoolean();app.ready(()->ready.set(true));
        await(ready::get,90);assertNull(app.loadError);
        Shadows.shadowOf(app).grantPermissions(Manifest.permission.RECORD_AUDIO);
        ShadowSpeechRecognizer.setIsOnDeviceRecognitionAvailable(true);
        app.getSharedPreferences("voice_session",0).edit().clear().putString("language","ar")
            .putInt("provider_policy",1).putBoolean("auto_language",false).commit();
    }

    @Test public void speechBurstKeepsOneSearchAndDeliversNewestFinalWithoutCancelChurn() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            invoke(activity,"searchScreen");invoke(activity,"voiceSearch");readyProvider();
            PersistentVoiceController voice=(PersistentVoiceController)field(activity,"voiceController");
            PersistentVoiceController.Listener listener=(PersistentVoiceController.Listener)field(voice,"listener");
            VoiceDispatchQueue queue=(VoiceDispatchQueue)field(activity,"voiceDispatchQueue");
            CountDownLatch workersEntered=new CountDownLatch(2),release=new CountDownLatch(1);
            Runnable block=()->{workersEntered.countDown();try{release.await(30,TimeUnit.SECONDS);}catch(InterruptedException e){Thread.currentThread().interrupt();}};
            Future<?> first=app.searchWorker.submit(block),second=app.quranSearchWorker.submit(block);
            try{
                assertTrue(workersEntered.await(20,TimeUnit.SECONDS));
                VoiceTranscript words=new VoiceTranscript();
                listener.onTranscript(words.accept(1,Collections.singletonList("إنما"),false,0));pump(150);
                assertTrue(queue.isBusy());int generation=((AtomicInteger)field(activity,"searchGeneration")).get();
                Future<?> retrieval=(Future<?>)field(activity,"searchTask");assertNotNull(retrieval);
                String[] expanding={"إنما الأعمال","إنما الأعمال بالنيات","إنما الأعمال بالنيات وإنما", "إنما الأعمال بالنيات وإنما لكل", "إنما الأعمال بالنيات وإنما لكل امرئ"};
                for(int i=0;i<expanding.length;i++){
                    listener.onTranscript(words.accept(1,Collections.singletonList(expanding[i]),false,200+i*100));pump(100);
                }
                String latest=expanding[expanding.length-1];
                listener.onTranscript(words.accept(1,Collections.singletonList(latest),true,900));pump(0);
                assertTrue(queue.hasPending());assertFalse("An in-progress corpus search survives speech revisions",retrieval.isCancelled());
                assertEquals("Heard words remain live while source retrieval is busy",latest,((EditText)field(activity,"searchField")).getText().toString());
                assertEquals("Burst revisions do not start/cancel a search per word",generation,((AtomicInteger)field(activity,"searchGeneration")).get());
                release.countDown();first.get(20,TimeUnit.SECONDS);second.get(20,TimeUnit.SECONDS);
                await(()->!queue.isBusy()&&!queue.hasPending(),60);
                assertEquals(latest,((EditText)field(activity,"searchField")).getText().toString());
                assertEquals("One original plus one latest retrieval",generation+1,((AtomicInteger)field(activity,"searchGeneration")).get());
            }finally{release.countDown();}
        }
    }

    @Test public void searchOpenedByVoiceKeepsItsTicketAndStopDiscardsPendingWork() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            invoke(activity,"voiceSearch");readyProvider();
            // The user can open a passage while the persistent microphone remains in search mode.
            set(activity,"voiceFollowMode",false);
            PersistentVoiceController.Listener listener=(PersistentVoiceController.Listener)field(field(activity,"voiceController"),"listener");
            VoiceDispatchQueue queue=(VoiceDispatchQueue)field(activity,"voiceDispatchQueue");
            VoiceTranscript words=new VoiceTranscript();
            listener.onTranscript(words.accept(1,Collections.singletonList("2:255"),true,0));pump(0);
            assertTrue((Boolean)field(activity,"searching"));
            assertTrue("Search-screen construction must not reset its own active speech ticket",queue.isBusy());
            long oldTicket=(Long)field(activity,"voiceSearchTicket");assertTrue(oldTicket>0);
            listener.onTranscript(words.accept(2,Arrays.asList("2:256","2:255"),false,100));pump(50);
            assertTrue(queue.hasPending());
            String heardBeforeStop=((EditText)field(activity,"searchField")).getText().toString();
            invoke(activity,"stopVoice");pump(0);
            assertFalse(queue.isBusy());assertFalse(queue.hasPending());
            invoke(activity,"completeVoiceDispatch",new Class<?>[]{long.class},oldTicket);pump(500);
            assertFalse("An obsolete result cannot resurrect a stopped microphone",((PersistentVoiceController)field(activity,"voiceController")).isEnabled());
            listener.onTranscript(words.accept(2,Collections.singletonList("2:257"),true,1000));pump(0);
            assertEquals("Stop preserves text already heard but rejects later voice updates",heardBeforeStop,((EditText)field(activity,"searchField")).getText().toString());
        }
    }

    @Test public void manualBackClearsPendingSpeechWithoutTurningTheMicrophoneOff() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            invoke(activity,"searchScreen");invoke(activity,"voiceSearch");readyProvider();
            PersistentVoiceController voice=(PersistentVoiceController)field(activity,"voiceController");
            PersistentVoiceController.Listener listener=(PersistentVoiceController.Listener)field(voice,"listener");
            VoiceDispatchQueue queue=(VoiceDispatchQueue)field(activity,"voiceDispatchQueue");
            VoiceTranscript words=new VoiceTranscript();
            listener.onTranscript(words.accept(1,Collections.singletonList("إنما الأعمال"),false,0));
            assertTrue(queue.hasPending());
            activity.onBackPressed();pump(500);
            assertTrue("Manual navigation preserves the user's on switch",voice.isEnabled());
            assertFalse("Previously queued words cannot reopen search after Back",(Boolean)field(activity,"searching"));
            assertFalse(queue.hasPending());assertFalse(queue.isBusy());
        }
    }

    @Test public void repeatingTheSameWordsCanRetryAnActualSearchTimeout() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            invoke(activity,"searchScreen");invoke(activity,"voiceSearch");readyProvider();
            PersistentVoiceController.Listener listener=(PersistentVoiceController.Listener)field(field(activity,"voiceController"),"listener");
            VoiceDispatchQueue queue=(VoiceDispatchQueue)field(activity,"voiceDispatchQueue");
            CountDownLatch entered=new CountDownLatch(2),release=new CountDownLatch(1);
            Runnable blocked=()->{entered.countDown();try{release.await(30,TimeUnit.SECONDS);}catch(InterruptedException e){Thread.currentThread().interrupt();}};
            app.searchWorker.submit(blocked);app.quranSearchWorker.submit(blocked);
            try{
                assertTrue(entered.await(20,TimeUnit.SECONDS));VoiceTranscript words=new VoiceTranscript();
                listener.onTranscript(words.accept(1,Collections.singletonList("2:255"),true,0));pump(0);
                int before=((AtomicInteger)field(activity,"searchGeneration")).get();
                Runnable timeout=(Runnable)field(activity,"searchTimeout");assertNotNull(timeout);timeout.run();pump(0);
                assertFalse(queue.isBusy());assertFalse(queue.hasPending());
                listener.onTranscript(words.accept(2,Collections.singletonList("2:255"),true,6001));pump(0);
                assertTrue("Repeated speech is eligible after a failed retrieval",queue.isBusy());
                assertEquals(before+1,((AtomicInteger)field(activity,"searchGeneration")).get());
            }finally{release.countDown();invoke(activity,"stopVoice");}
        }
    }

    private static void readyProvider(){
        pump(0);SpeechRecognizer recognizer=ShadowSpeechRecognizer.getLatestSpeechRecognizer();assertNotNull(recognizer);
        Shadows.shadowOf(recognizer).triggerSupportResult(new RecognitionSupport.Builder().setInstalledOnDeviceLanguages(Collections.singletonList("ar")).build());pump(0);
        Shadows.shadowOf(recognizer).triggerOnReadyForSpeech(new Bundle());pump(0);
    }
    private interface Condition { boolean ready() throws Exception; }
    private static void await(Condition condition,int seconds)throws Exception{
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(seconds);
        while(!condition.ready()&&System.nanoTime()<deadline){pump(20);Thread.sleep(10);}
        assertTrue("Asynchronous work finished within the test deadline",condition.ready());
    }
    private static void pump(long millis){Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(millis));}
    private static Object field(Object owner,String name)throws Exception{Field f=owner.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(owner);}
    private static void set(Object owner,String name,Object value)throws Exception{Field f=owner.getClass().getDeclaredField(name);f.setAccessible(true);f.set(owner,value);}
    private static void invoke(Object owner,String name)throws Exception{invoke(owner,name,new Class<?>[0]);}
    private static void invoke(Object owner,String name,Class<?>[] types,Object...args)throws Exception{Method m=owner.getClass().getDeclaredMethod(name,types);m.setAccessible(true);m.invoke(owner,args);}
}
