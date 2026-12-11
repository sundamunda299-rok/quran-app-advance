package com.aaris.quran;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;
import org.robolectric.annotation.LooperMode;
import org.robolectric.simulator.Simulator;

/** Launches the untouched application/activity, real compiled resources and complete assets. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35, application = QuranApp.class, qualifiers = "w412dp-h892dp-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public final class LiveAppSimulatorTest {
    @Test public void interactive() {
        // Construct before AWT caches its headless setting. Simulator owns the live event loop.
        Simulator simulator = new Simulator(MainActivity.class);
        PreviewKeyboardBridge.install();
        simulator.start();
    }
}
