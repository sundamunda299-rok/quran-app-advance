package com.aaris.quran;

import static org.junit.Assert.*;
import android.Manifest;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.Looper;
import android.speech.RecognitionSupport;
import android.speech.SpeechRecognizer;
import com.aaris.quran.core.Ayah;
import com.aaris.quran.core.VoiceFollowTracker;
import com.aaris.quran.core.VoiceSessionPolicy;
import com.aaris.quran.core.VoiceTranscript;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.time.Duration;
import java.util.Collections;
import java.util.concurrent.ExecutorService;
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
import org.robolectric.shadows.ShadowAlertDialog;
import org.robolectric.shadows.ShadowSpeechRecognizer;
import org.robolectric.shadows.ShadowToast;

/** Actual Activity lifecycle/mode regressions. The speech-provider shadow supplies no real audio. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk=35,application=QuranApp.class,qualifiers="w412dp-h892dp-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public final class VoiceLifecycleTest {
    private QuranApp app;

    @Before public void readyApplicationAndPreviouslyChosenVoiceSettings() throws Exception {
        app=(QuranApp)RuntimeEnvironment.getApplication();
        AtomicBoolean ready=new AtomicBoolean();app.ready(()->ready.set(true));
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(90);
        while(!ready.get()&&System.nanoTime()<deadline){pump(30);Thread.sleep(10);}
        assertTrue("Actual source content loaded",ready.get());assertNull(app.loadError);
        Shadows.shadowOf(app).grantPermissions(Manifest.permission.RECORD_AUDIO);
        ShadowSpeechRecognizer.setIsOnDeviceRecognitionAvailable(true);
        app.getSharedPreferences("voice_session",0).edit().clear()
            .putString("language","ar").putInt("provider_policy",1).putBoolean("auto_language",false).commit();
    }

    @Test public void configurationRecreationResumesOnlyTheLiveForegroundIntent() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);
            MainActivity before=host.get();invoke(before,"open",new Class<?>[]{int.class,int.class},2,255);pump(30);
            startMicrophone(before);
            PersistentVoiceController oldVoice=voice(before);
            VoiceSessionPolicy oldPolicy=(VoiceSessionPolicy)field(oldVoice,"policy");
            SpeechRecognizer oldRecognizer=ShadowSpeechRecognizer.getLatestSpeechRecognizer();
            assertNotNull(before.onRetainNonConfigurationInstance());

            host.recreate();pump(60);
            MainActivity after=host.get();PersistentVoiceController resumedVoice=voice(after);
            assertNotSame("A new Activity owns the replacement capture",before,after);
            assertNotSame(oldVoice,resumedVoice);
            assertTrue("Old policy cannot accept any later provider callback",oldPolicy.isClosed());
            assertTrue("Old recognizer is released",Shadows.shadowOf(oldRecognizer).isDestroyed());
            assertTrue("Configuration changes preserve the user's on switch",resumedVoice.isEnabled());
            assertTrue("Follow mode is retained",(Boolean)field(after,"voiceFollowMode"));
            assertEquals("New alignment starts from the restored reader","",field(after,"voiceAnchorId"));
            assertEquals(2,field(after,"readerSurah"));
            VoiceSessionPolicy freshPolicy=(VoiceSessionPolicy)field(resumedVoice,"policy");
            assertTrue(freshPolicy.isForeground());assertNotEquals(0L,freshPolicy.activeRequest());
            assertNotSame(oldRecognizer,ShadowSpeechRecognizer.getLatestSpeechRecognizer());
            readyProvider();

            host.pause();pump(0);
            assertTrue("Background suspension preserves desired-on",resumedVoice.isEnabled());
            assertFalse(freshPolicy.isForeground());assertEquals(0L,freshPolicy.activeRequest());
            host.resume();pump(0);
            assertTrue("Return resumes the same live intent",resumedVoice.isEnabled());
            assertNotEquals(0L,freshPolicy.activeRequest());
            invoke(after,"stopVoice");
            host.recreate();pump(30);
            assertFalse("An explicit Stop survives subsequent rotation",voice(host.get()).isEnabled());
            assertNull(host.get().onRetainNonConfigurationInstance());
        }
    }

    @Test public void recreationRechecksPermissionAndSettingsWithoutPersistingConsentInABundle() throws Exception {
        Bundle saved=new Bundle();
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);startMicrophone(host.get());
            host.saveInstanceState(saved);
            Shadows.shadowOf(app).denyPermissions(Manifest.permission.RECORD_AUDIO);
            host.recreate();pump(30);
            assertFalse("Revoked permission prevents configuration restart",voice(host.get()).isEnabled());
            assertNull("Restoration never asks for permission automatically",Shadows.shadowOf(host.get()).getLastRequestedPermission());
            Shadows.shadowOf(app).grantPermissions(Manifest.permission.RECORD_AUDIO);
            host.recreate();pump(30);
            assertFalse("Granting permission later does not resurrect consumed intent",voice(host.get()).isEnabled());

            startMicrophone(host.get());
            app.getSharedPreferences("voice_session",0).edit().remove("provider_policy").commit();
            host.recreate();pump(30);
            assertFalse("Missing provider choice cannot silently permit capture",voice(host.get()).isEnabled());
        }
        app.getSharedPreferences("voice_session",0).edit().putInt("provider_policy",1).commit();
        // Simulate process-style saved-state restoration with no retained live object.
        try(ActivityController<MainActivity> restored=Robolectric.buildActivity(MainActivity.class)){
            restored.create(saved).start().resume().visible();pump(30);
            assertFalse("A saved Activity Bundle is never microphone consent",voice(restored.get()).isEnabled());
            assertNull(restored.get().onRetainNonConfigurationInstance());
        }
    }

    @Test public void restoringSearchModeKeepsThePassageTheUserOpened() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);startMicrophone(host.get());
            invoke(host.get(),"searchScreen");
            invoke(host.get(),"open",new Class<?>[]{int.class,int.class},103,3);pump(30);
            assertFalse((Boolean)field(host.get(),"voiceFollowMode"));
            host.recreate();pump(30);
            assertTrue("Search-mode microphone intent remains armed",voice(host.get()).isEnabled());
            assertFalse("Recreation preserves search mode",(Boolean)field(host.get(),"voiceFollowMode"));
            assertFalse("Rotation must not navigate away from the restored passage",(Boolean)field(host.get(),"searching"));
            assertEquals(103,field(host.get(),"readerSurah"));
        }
    }

    @Test public void searchToFollowReanchorsToTheVisiblePassageWithoutRestartingCapture() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);
            MainActivity activity=host.get();invoke(activity,"open",new Class<?>[]{int.class,int.class},2,255);pump(30);
            startMicrophone(activity);
            Ayah previous=app.content.ayah("Q:2:255");
            VoiceFollowTracker tracker=(VoiceFollowTracker)field(activity,"voiceTracker");
            VoiceFollowTracker.Match match=VoiceFollowTracker.sourceMatch(previous.arabic,"الله لا اله الا هو");
            assertNotNull(match);
            assertNotNull(tracker.update(Collections.singletonList(new VoiceFollowTracker.Candidate(previous,match)),
                "previous passage",previous.id,previous.ordinal,0));
            set(activity,"voiceAnchorId",previous.id);set(activity,"voiceCheckpointId",previous.id);
            invoke(activity,"searchScreen");invoke(activity,"open",new Class<?>[]{int.class,int.class},103,3);pump(30);
            assertFalse((Boolean)field(activity,"voiceFollowMode"));
            PersistentVoiceController sameVoice=voice(activity);
            SpeechRecognizer sameRecognizer=ShadowSpeechRecognizer.getLatestSpeechRecognizer();
            int generation=((AtomicInteger)field(activity,"voiceGeneration")).get();

            invoke(activity,"voiceOptions");
            AlertDialog options=ShadowAlertDialog.getLatestAlertDialog();
            assertNotNull(options);assertTrue(options.getListView().performItemClick(null,1,1));pump(0);
            awaitVoiceWorker(activity);
            assertTrue((Boolean)field(activity,"voiceFollowMode"));
            assertTrue(sameVoice.isEnabled());assertSame(sameVoice,voice(activity));
            assertSame("A mode change must not interrupt audio capture",sameRecognizer,ShadowSpeechRecognizer.getLatestSpeechRecognizer());
            assertTrue(((AtomicInteger)field(activity,"voiceGeneration")).get()>generation);
            assertEquals("",""+field(activity,"voiceAnchorId"));
            assertEquals("",""+field(activity,"voiceCheckpointId"));
            assertEquals("Old source offsets cannot influence new alignment",-1,tracker.preferredCodePointFor(previous.id));

            Ayah visible=app.content.ayah("Q:103:3");
            VoiceTranscript.Update update=new VoiceTranscript().accept(1,Collections.singletonList(visible.arabic),true,1000);
            invoke(activity,"followRecognizedSpeech",new Class<?>[]{VoiceTranscript.Update.class},update);
            awaitVoiceWorker(activity);pump(0);
            assertEquals("Visible passage needs no distant-jump confirmation",visible.id,field(activity,"voiceAnchorId"));
        }
    }

    @Test public void latePermissionGrantAfterStopCannotRestartOrClaimDenial() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            Shadows.shadowOf(app).denyPermissions(Manifest.permission.RECORD_AUDIO);
            invoke(activity,"voiceSearch");assertTrue((Boolean)field(activity,"pendingVoiceStart"));
            invoke(activity,"stopVoice");assertFalse((Boolean)field(activity,"pendingVoiceStart"));
            ShadowToast.reset();Shadows.shadowOf(app).grantPermissions(Manifest.permission.RECORD_AUDIO);
            permissionResult(activity,android.content.pm.PackageManager.PERMISSION_GRANTED);pump(30);
            assertFalse("Stop owns the intent even if a permission sheet replies later",voice(activity).isEnabled());
            assertNull("A stale grant is not a permission denial",ShadowToast.getTextOfLatestToast());
        }
    }

    @Test public void pendingPermissionResultStillStartsOrExplainsARealDenial() throws Exception {
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            Shadows.shadowOf(app).denyPermissions(Manifest.permission.RECORD_AUDIO);
            invoke(activity,"voiceSearch");assertTrue((Boolean)field(activity,"pendingVoiceStart"));
            ShadowToast.reset();
            permissionResult(activity,android.content.pm.PackageManager.PERMISSION_DENIED);pump(0);
            assertFalse(voice(activity).isEnabled());assertFalse((Boolean)field(activity,"pendingVoiceStart"));
            assertTrue(ShadowToast.getTextOfLatestToast().contains("permission was not granted"));
            invoke(activity,"voiceSearch");assertTrue((Boolean)field(activity,"pendingVoiceStart"));Shadows.shadowOf(app).grantPermissions(Manifest.permission.RECORD_AUDIO);
            assertEquals("The permission provider reports the new grant",android.content.pm.PackageManager.PERMISSION_GRANTED,activity.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
            permissionResult(activity,android.content.pm.PackageManager.PERMISSION_GRANTED);pump(0);
            assertTrue("A current granted request still enables the microphone",voice(activity).isEnabled());
            assertFalse((Boolean)field(activity,"pendingVoiceStart"));readyProvider();
        }
    }

    private static void permissionResult(MainActivity activity,int result)throws Exception{
        // The Android dispatcher clears the in-flight permission request before calling the
        // Activity override. Calling only the override would make a second request look busy.
        android.content.Intent data=new android.content.Intent()
            .putExtra(android.content.pm.PackageManager.EXTRA_REQUEST_PERMISSIONS_NAMES,new String[]{Manifest.permission.RECORD_AUDIO})
            .putExtra(android.content.pm.PackageManager.EXTRA_REQUEST_PERMISSIONS_RESULTS,new int[]{result});
        Method dispatch=android.app.Activity.class.getDeclaredMethod("dispatchRequestPermissionsResult",int.class,android.content.Intent.class);
        dispatch.setAccessible(true);dispatch.invoke(activity,(Integer)field(activity,"VOICE_PERMISSION"),data);
    }

    private static void startMicrophone(MainActivity activity)throws Exception{
        invoke(activity,"voiceSearch");pump(0);assertTrue(voice(activity).isEnabled());readyProvider();awaitVoiceWorker(activity);
    }
    private static void readyProvider(){
        SpeechRecognizer recognizer=ShadowSpeechRecognizer.getLatestSpeechRecognizer();assertNotNull(recognizer);
        Shadows.shadowOf(recognizer).triggerSupportResult(new RecognitionSupport.Builder()
            .setInstalledOnDeviceLanguages(Collections.singletonList("ar")).build());pump(0);
        Shadows.shadowOf(recognizer).triggerOnReadyForSpeech(new Bundle());pump(0);
    }
    private static PersistentVoiceController voice(MainActivity activity)throws Exception{return (PersistentVoiceController)field(activity,"voiceController");}
    private static void awaitVoiceWorker(MainActivity activity)throws Exception{
        ((ExecutorService)field(activity,"voiceWorker")).submit(()->{}).get(20,TimeUnit.SECONDS);pump(0);
    }
    private static void pump(long millis){Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(millis));}
    private static Object field(Object owner,String name)throws Exception{Field f=owner.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(owner);}
    private static void set(Object owner,String name,Object value)throws Exception{Field f=owner.getClass().getDeclaredField(name);f.setAccessible(true);f.set(owner,value);}
    private static void invoke(Object owner,String name)throws Exception{invoke(owner,name,new Class<?>[0]);}
    private static void invoke(Object owner,String name,Class<?>[] types,Object...args)throws Exception{Method m=owner.getClass().getDeclaredMethod(name,types);m.setAccessible(true);m.invoke(owner,args);}
}
