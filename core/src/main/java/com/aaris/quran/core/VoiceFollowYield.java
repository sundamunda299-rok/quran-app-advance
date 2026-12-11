package com.aaris.quran.core;

/** Monotonic-clock touch/fling arbitration, independent of the microphone's enabled state. */
public final class VoiceFollowYield {
    public static final long PAUSE_MS = 4000L;
    private boolean touching;
    private long untilMs;

    public void touchDown(long uptimeMs) { touching = true; untilMs = deadline(uptimeMs); }
    public void touchMove(long uptimeMs) { if (touching) untilMs = deadline(uptimeMs); }
    public void touchUp(long uptimeMs) { touching = false; untilMs = deadline(uptimeMs); }
    /** Accepted accessibility/keyboard scrolling is user input even without a touch event. */
    public void scrollCommand(long uptimeMs) { untilMs = deadline(uptimeMs); }
    public boolean isTouching() { return touching; }
    public boolean isBlocked(long uptimeMs) { return touching || uptimeMs < untilMs; }

    /** Scroll movement during the user's gesture/fling postpones re-entry from its last event. */
    public boolean externalScroll(long uptimeMs) {
        if (!isBlocked(uptimeMs)) return false;
        untilMs = deadline(uptimeMs);
        return true;
    }

    public long remainingDelay(long uptimeMs) {
        if (touching) return Long.MAX_VALUE;
        return uptimeMs >= untilMs ? 0L : untilMs - uptimeMs;
    }

    public void reset() { touching = false; untilMs = 0L; }

    private static long deadline(long now) {
        return now > Long.MAX_VALUE - PAUSE_MS ? Long.MAX_VALUE : now + PAUSE_MS;
    }
}
