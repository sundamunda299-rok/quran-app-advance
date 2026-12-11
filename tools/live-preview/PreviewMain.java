package com.aaris.quran;

import org.junit.runner.JUnitCore;
import org.junit.runner.Request;
import org.junit.runner.Result;
import org.junit.runner.notification.Failure;

/** A direct owned JVM avoids an extra Maven/Surefire parent in the live process lifecycle. */
public final class PreviewMain {
    public static void main(String[] args) {
        Result result = new JUnitCore().run(Request.method(LiveAppSimulatorTest.class, "interactive"));
        for (Failure failure : result.getFailures()) System.err.println(failure.getTrace());
        System.exit(result.wasSuccessful() ? 0 : 1);
    }
}
