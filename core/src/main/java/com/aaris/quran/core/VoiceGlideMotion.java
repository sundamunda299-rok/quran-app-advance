package com.aaris.quran.core;

/** Frame-rate independent motion for a reading anchor, expressed in display pixels. */
public final class VoiceGlideMotion {
    public static final float OPTICAL_CENTER = .42f;
    public static final float LONG_PASSAGE_TOP = .22f;
    private static final double TIME_CONSTANT_SECONDS = .20;
    private static final double MAX_SPEED_DP_PER_SECOND = 180.;
    private static final double MAX_ACCELERATION_DP_PER_SECOND_SQUARED = 900.;
    private final double density;
    private double velocity, carry;

    public VoiceGlideMotion(float density) {
        this.density = Float.isFinite(density) && density > 0 ? density : 1.;
    }

    /** Insets are already in viewport coordinates; overlapping bottom insets are not summed. */
    public static float readableHeight(int height, int topPadding, int bottomPadding, int bottomOcclusion) {
        return Math.max(1, height - Math.max(0, topPadding) - Math.max(Math.max(0, bottomPadding), Math.max(0, bottomOcclusion)));
    }

    public static float opticalAnchor(int height, int topPadding, int bottomPadding, int bottomOcclusion) {
        return Math.max(0, topPadding) + readableHeight(height, topPadding, bottomPadding, bottomOcclusion) * OPTICAL_CENTER;
    }

    /** Start/stop hysteresis prevents neighboring short ayahs from constantly nudging the page. */
    public boolean shouldStart(double distancePx) {
        return Double.isFinite(distancePx) && Math.abs(distancePx) > 28. * density;
    }

    public boolean isSettled(double distancePx) {
        return !Double.isFinite(distancePx) || Math.abs(distancePx) <= 2. * density;
    }

    public void reset() { velocity = carry = 0.; }

    /**
     * A lost frame never becomes a large catch-up jump. Fractional pixels are retained so
     * slow motion does not stall; speed and acceleration use time, not refresh-rate counts.
     */
    public int step(double distancePx, double elapsedSeconds) {
        if (isSettled(distancePx)) { reset(); return 0; }
        if (!Double.isFinite(elapsedSeconds) || elapsedSeconds <= 0) return 0;
        double dt = Math.min(.05, elapsedSeconds);
        double sign = Math.signum(distancePx);
        if (Math.signum(velocity) != sign) reset();
        double desiredStep = distancePx * -Math.expm1(-dt / TIME_CONSTANT_SECONDS);
        double desiredVelocity = sign * Math.min(Math.abs(desiredStep / dt), MAX_SPEED_DP_PER_SECOND * density);
        double acceleration = MAX_ACCELERATION_DP_PER_SECOND_SQUARED * density * dt;
        double nextVelocity = velocity + Math.max(-acceleration, Math.min(acceleration, desiredVelocity - velocity));
        double move = (velocity + nextVelocity) * .5 * dt;
        velocity = nextVelocity;
        if (Math.abs(move) >= Math.abs(distancePx)) { move = distancePx; velocity = 0.; }
        double accumulated = move + carry;
        int pixels = (int) accumulated;
        if (Math.abs(pixels) > Math.abs(distancePx)) pixels = (int) distancePx;
        carry = accumulated - pixels;
        return pixels;
    }
}
