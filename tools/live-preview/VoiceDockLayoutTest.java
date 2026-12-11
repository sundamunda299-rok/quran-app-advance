package com.aaris.quran;

import static org.junit.Assert.*;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.os.Looper;
import android.view.Choreographer;
import android.view.View;
import android.widget.TextView;
import java.io.FileOutputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.After;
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
import org.robolectric.shadows.ShadowChoreographer;
import org.robolectric.shadows.ShadowView;

/** Actual-app cold layout and accessible microphone geometry; no speech provider is simulated. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk=35,application=QuranApp.class,qualifiers="w412dp-h892dp-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public final class VoiceDockLayoutTest {
    private final Choreographer.FrameCallback pulse=new Choreographer.FrameCallback(){
        public void doFrame(long nanos){Choreographer.getInstance().postFrameCallback(this);}
    };
    @Before public void nativeFrames(){
        ShadowView.setUseRealViewAnimations(true);ShadowView.setUseRealDrawTraversals(true);
        ShadowChoreographer.setPaused(true);ShadowChoreographer.setFrameDelay(Duration.ofMillis(15));
        Choreographer.getInstance().postFrameCallback(pulse);
    }
    @After public void stopFrames(){Choreographer.getInstance().removeFrameCallback(pulse);}

    @Test public void coldReaderSearchAndReaderRebuildKeepDockClear() throws Exception {
        readyApplication();
        try(ActivityController<MainActivity> controller=Robolectric.buildActivity(MainActivity.class)){
            controller.create();pump(0);
            MainActivity activity=controller.get();
            assertEquals("Inactive banner is initialized before attachment",View.GONE,view(activity,"operationBanner").getVisibility());
            controller.start().resume().visible();pump(600);
            assertReaderDock(activity,"cold reader");snapshot(activity,"cold-reader-layout.png");
            invoke(activity,"searchScreen");pump(450);
            assertEquals("Search does not leave an empty operation panel",View.GONE,view(activity,"operationBanner").getVisibility());
            assertRightCorner(activity);
            int[] root=rect(view(activity,"root")),dock=rect(view(activity,"voiceDock"));
            assertTrue("Search dock clears the viewport edge",dock[3]<=root[3]-12);
            invoke(activity,"open",new Class<?>[]{int.class,int.class},2,255);pump(600);
            assertReaderDock(activity,"search to reader");
            set(activity,"quietReader",true);invoke(activity,"show");pump(450);
            assertEquals(View.GONE,view(activity,"bottom").getVisibility());assertRightCorner(activity);
            set(activity,"quietReader",false);invoke(activity,"show");pump(450);
            assertReaderDock(activity,"navigation restored");snapshot(activity,"reader-rebuilt-layout.png");
        }
    }

    @Test @Config(qualifiers="ldrtl-w320dp-h800dp-mdpi")
    public void largeTextAndRtlKeepStatusAndStopButtonReachable() throws Exception {
        RuntimeEnvironment.setFontScale(2f);readyApplication();
        try(ActivityController<MainActivity> controller=Robolectric.buildActivity(MainActivity.class)){
            controller.create();pump(0);controller.start().resume().visible();pump(600);
            MainActivity activity=controller.get();
            VoiceDock dock=(VoiceDock)view(activity,"voiceDock");
            String detail="Listening for Arabic, Hindi and English search. Tap Stop when finished.";
            // Feed the real view a state to test geometry. No fake microphone or recognition result.
            dock.update(true,false,PersistentVoiceController.State.LISTENING,detail);pump(450);
            TextView status=(TextView)dock.getChildAt(0);View button=dock.getChildAt(1);
            assertEquals("The dock remains on the physical right in RTL",View.LAYOUT_DIRECTION_LTR,dock.getLayoutDirection());
            assertReaderDock(activity,"large text RTL");
            assertTrue("Status remains within the viewport",rect(status)[0]>=8);
            assertTrue("Large-font status has usable text width",status.getWidth()-status.getPaddingLeft()-status.getPaddingRight()>=100);
            assertNotNull(status.getLayout());
            for(int line=0;line<status.getLayout().getLineCount();line++)assertEquals("Concise listening state stays readable at 200%",0,status.getLayout().getEllipsisCount(line));
            assertTrue("Full provider detail is available to accessibility",status.getContentDescription().toString().contains(detail));
            assertTrue("Stop touch target stays at least48dp",button.getWidth()>=48&&button.getHeight()>=48);
            assertEquals("Stop is exposed as a button","android.widget.Button",button.getAccessibilityClassName().toString());
            snapshot(activity,"font2-rtl-voice-status-test-state.png");
        }
    }

    private static void readyApplication()throws Exception{
        QuranApp app=(QuranApp)RuntimeEnvironment.getApplication();AtomicBoolean ready=new AtomicBoolean();app.ready(()->ready.set(true));
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(90);
        while(!ready.get()&&System.nanoTime()<deadline){pump(30);Thread.sleep(10);}
        assertTrue("Actual app content loaded",ready.get());assertNull(app.loadError);
    }
    private static void pump(long millis){
        if(millis==0){Shadows.shadowOf(Looper.getMainLooper()).idle();return;}
        // Vsync is triggered by clock advancement. One long idleFor jump is only one frame.
        for(long elapsed=0;elapsed<millis;elapsed+=15)Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(Math.min(15,millis-elapsed)));
    }
    private static void assertReaderDock(MainActivity activity,String context)throws Exception{
        assertEquals(context+": inactive operation banner",View.GONE,view(activity,"operationBanner").getVisibility());
        View dock=view(activity,"voiceDock"),nav=view(activity,"bottom");int[] d=rect(dock),n=rect(nav);
        assertEquals(context+": navigation visible",View.VISIBLE,nav.getVisibility());
        assertTrue(context+": mic bottom "+d[3]+" must clear navigation top "+n[1],d[3]<=n[1]-12);
        assertRightCorner(activity);
    }
    private static void assertRightCorner(MainActivity activity)throws Exception{
        int[] d=rect(view(activity,"voiceDock")),r=rect(view(activity,"root"));
        assertTrue("Dock keeps a right gutter",d[2]<=r[2]-12&&d[2]>=r[2]-24);
        assertTrue("Dock remains inside viewport",d[0]>=r[0]&&d[1]>=r[1]&&d[3]<=r[3]);
    }
    private static int[] rect(View view){int[] at=new int[2];view.getLocationInWindow(at);return new int[]{at[0],at[1],at[0]+view.getWidth(),at[1]+view.getHeight()};}
    private static View view(MainActivity activity,String name)throws Exception{Field f=MainActivity.class.getDeclaredField(name);f.setAccessible(true);return (View)f.get(activity);}
    private static void set(MainActivity activity,String name,Object value)throws Exception{Field f=MainActivity.class.getDeclaredField(name);f.setAccessible(true);f.set(activity,value);}
    private static void invoke(MainActivity activity,String name)throws Exception{invoke(activity,name,new Class<?>[0]);}
    private static void invoke(MainActivity activity,String name,Class<?>[] types,Object...args)throws Exception{Method m=MainActivity.class.getDeclaredMethod(name,types);m.setAccessible(true);m.invoke(activity,args);}
    private static void snapshot(MainActivity activity,String filename)throws Exception{
        View view=activity.getWindow().getDecorView();Bitmap image=Bitmap.createBitmap(view.getWidth(),view.getHeight(),Bitmap.Config.ARGB_8888);view.draw(new Canvas(image));
        Path output=Path.of(System.getProperty("aaris.simulator.output"));Files.createDirectories(output);
        try(FileOutputStream stream=new FileOutputStream(output.resolve(filename).toFile())){assertTrue(image.compress(Bitmap.CompressFormat.PNG,100,stream));}
    }
}
