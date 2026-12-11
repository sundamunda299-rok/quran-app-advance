package com.aaris.quran.core;

import java.util.List;

/**
 * Main-thread-owned, clock-driven backpressure for recognized text. This class creates no
 * thread/timer and never changes a transcript. One active retrieval and one newest pending
 * update keep provider bursts from creating an unbounded queue or cancelling every search.
 */
public final class VoiceDispatchQueue {
    public static final long PARTIAL_SETTLE_MS = 120;
    public static final long MAX_PARTIAL_WAIT_MS = 350;
    public static final long MIN_PARTIAL_INTERVAL_MS = 200;

    public static final class Ticket {
        /** Unique for this queue owner, including after reset. */
        public final long id;
        public final VoiceTranscript.Update update;
        private final String key;
        private Ticket(long id, VoiceTranscript.Update update, String key) {
            this.id = id; this.update = update; this.key = key;
        }
    }

    private final int maxHypotheses;
    private VoiceTranscript.Update pending;
    private Ticket active;
    private String pendingKey = "", latestKey = "", lastIssuedKey = "";
    private long sequence, newestRevision = -1, firstPendingAt, lastChangedAt;
    private long lastIssuedAt = Long.MIN_VALUE;

    public VoiceDispatchQueue() { this(3); }
    public VoiceDispatchQueue(int maxHypotheses) {
        if (maxHypotheses < 1 || maxHypotheses > VoiceTranscript.MAX_ALTERNATIVES)
            throw new IllegalArgumentException("Bounded hypothesis count required");
        this.maxHypotheses = maxHypotheses;
    }

    /**
     * Offer every published update, including finals. False means no pending retrieval is
     * needed; the caller can still display finality or revised text immediately.
     */
    public boolean offer(VoiceTranscript.Update update, long now) {
        return offer(update, now, false);
    }

    /** Key the evidence the consumer actually uses; reader mode excludes historical alternatives. */
    public boolean offer(VoiceTranscript.Update update, long now, boolean primaryContextOnly) {
        if (update == null || update.revision <= newestRevision) return pending != null;
        List<String> selected = primaryContextOnly ? update.primaryContextHypotheses : update.hypotheses;
        if (selected.isEmpty()) return pending != null;
        newestRevision = update.revision;
        String key = (primaryContextOnly ? "F" : "S") + key(selected);
        latestKey = key;
        if (active != null && active.key.equals(key) || active == null && lastIssuedKey.equals(key)) {
            clearPending();
            return false;
        }
        if (pending == null) firstPendingAt = now;
        if (!key.equals(pendingKey)) lastChangedAt = now;
        pending = update; pendingKey = key;
        return true;
    }

    /** Start at most one due job. Final text is eligible immediately once the active job ends. */
    public Ticket poll(long now) {
        if (nextDelayMs(now) != 0) return null;
        active = new Ticket(++sequence, pending, pendingKey);
        lastIssuedKey = pendingKey; lastIssuedAt = now;
        clearPending();
        return active;
    }

    /** A stale/duplicate completion cannot release a newer request or change its pending text. */
    public boolean complete(long ticketId) {
        return complete(ticketId, true);
    }

    /** Failed work may be requested by later speech again; it never schedules its own retry. */
    public boolean complete(long ticketId, boolean successful) {
        if (!isActive(ticketId)) return false;
        if (!successful && active.key.equals(lastIssuedKey)) lastIssuedKey = "";
        active = null;
        return true;
    }

    public boolean isActive(long ticketId) { return active != null && active.id == ticketId; }
    /** Useful for UI provenance; completion must still be reported even when newer text exists. */
    public boolean isLatest(long ticketId) { return isActive(ticketId) && active.key.equals(latestKey); }
    public boolean hasPending() { return pending != null; }
    public boolean isBusy() { return active != null; }

    /** Long.MAX_VALUE means no timer is needed: wait for new input or the current completion. */
    public long nextDelayMs(long now) {
        if (active != null || pending == null) return Long.MAX_VALUE;
        if (pending.isFinal) return 0;
        long due = Math.min(deadline(lastChangedAt, PARTIAL_SETTLE_MS), deadline(firstPendingAt, MAX_PARTIAL_WAIT_MS));
        if (lastIssuedAt != Long.MIN_VALUE) due = Math.max(due, deadline(lastIssuedAt, MIN_PARTIAL_INTERVAL_MS));
        return due <= now ? 0 : due - now;
    }

    /** Stop, background, mode/manual navigation or owner replacement discards all queued work. */
    public void reset() {
        active = null; clearPending(); latestKey = lastIssuedKey = "";
        newestRevision = -1; lastIssuedAt = Long.MIN_VALUE;
        // Never reset sequence: a late completion from before reset must not match a new ticket.
    }

    private String key(List<String> hypotheses) {
        StringBuilder key = new StringBuilder();
        for (int index = 0; index < Math.min(maxHypotheses, hypotheses.size()); index++) {
            String text = hypotheses.get(index);
            // Length framing preserves exact ordered alternatives without delimiter collisions.
            // No diacritic, punctuation, word-order or negation normalization occurs here.
            key.append(text.length()).append(':').append(text);
        }
        return key.toString();
    }
    private void clearPending() { pending = null; pendingKey = ""; firstPendingAt = lastChangedAt = 0; }
    private static long deadline(long now, long delay) { return now > Long.MAX_VALUE - delay ? Long.MAX_VALUE : now + delay; }
}
