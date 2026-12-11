package com.aaris.quran.core;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashSet;
import java.util.List;

/**
 * Bounded recognized text. Partials replace an utterance; a final commits it once.
 * Text is never rewritten as scripture, translated, or corrected against search results.
 */
public final class VoiceTranscript {
    public static final int MAX_ALTERNATIVES = 5;
    public static final int SEARCH_TOKENS = 24;
    public static final int DISPLAY_TOKENS = 48;
    public static final int SEARCH_CHARS = 1024;
    public static final int DISPLAY_CHARS = 2048;
    private static final long CONTEXT_GAP_MS = 5000;
    private static final int MAX_INPUT_CHARS = 8192;

    public static final class Update {
        /** At most 48 tokens/2048 UTF-16 units; a gap over five seconds starts a fresh phrase. */
        public final String displayText;
        /** Up to five distinct, bounded rolling hypotheses for retrieval. */
        public final List<String> hypotheses;
        /** Current utterance alternatives, useful when context has changed. */
        public final List<String> utteranceHypotheses;
        public final boolean isFinal;
        public final long utteranceId;

        private Update(String displayText, List<String> hypotheses, List<String> utteranceHypotheses,
                boolean isFinal, long utteranceId) {
            this.displayText = displayText;
            this.hypotheses = Collections.unmodifiableList(hypotheses);
            this.utteranceHypotheses = Collections.unmodifiableList(utteranceHypotheses);
            this.isFinal = isFinal;
            this.utteranceId = utteranceId;
        }
    }

    private List<String> committed = new ArrayList<>(), prefix = new ArrayList<>();
    private long currentId = -1, lastFinalAt = Long.MIN_VALUE;
    private boolean finalized;
    private String lastSignature = "";

    public void reset() {
        committed.clear(); prefix.clear(); currentId = -1;
        lastFinalAt = Long.MIN_VALUE; finalized = false; lastSignature = "";
    }

    /** Null means an empty, duplicate, finalized, or stale callback caused no change. */
    public Update accept(long utteranceId, List<String> alternatives, boolean isFinal, long now) {
        if (utteranceId < currentId || alternatives == null) return null;
        if (utteranceId != currentId) {
            if (lastFinalAt != Long.MIN_VALUE && now - lastFinalAt > CONTEXT_GAP_MS) committed.clear();
            prefix = new ArrayList<>(committed);
            currentId = utteranceId;
            finalized = false;
            lastSignature = "";
        }
        if (finalized) return null;
        LinkedHashSet<String> clean = new LinkedHashSet<>();
        int inspected = 0;
        for (String alternative : alternatives) {
            if (++inspected > 32) break;
            List<String> words = tokens(alternative);
            if (!words.isEmpty()) clean.add(join(boundedTail(words, DISPLAY_TOKENS, DISPLAY_CHARS)));
            if (clean.size() == MAX_ALTERNATIVES) break;
        }
        if (clean.isEmpty()) return null;
        String signature = (isFinal ? "F\n" : "P\n") + String.join("\n", clean);
        if (signature.equals(lastSignature)) return null;
        lastSignature = signature;
        ArrayList<String> utterances = new ArrayList<>(clean);
        LinkedHashSet<String> queries = new LinkedHashSet<>();
        List<String> best = null;
        for (String text : utterances) {
            List<String> combined = stitch(prefix, tokens(text));
            if (best == null) best = combined;
            queries.add(join(boundedTail(combined, SEARCH_TOKENS, SEARCH_CHARS)));
        }
        if (best == null) return null;
        String display = join(boundedTail(best, DISPLAY_TOKENS, DISPLAY_CHARS));
        if (isFinal) {
            committed = boundedTail(best, DISPLAY_TOKENS, DISPLAY_CHARS);
            lastFinalAt = now;
            finalized = true;
        }
        return new Update(display, new ArrayList<>(queries), utterances, isFinal, utteranceId);
    }

    /** No final result means provisional words must not leak into the next utterance. */
    public void discardPartial(long utteranceId) {
        if (utteranceId == currentId && !finalized) {
            finalized = true;
            lastSignature = "";
        }
    }

    private static List<String> stitch(List<String> before, List<String> current) {
        // Providers sometimes repeat their preceding segment's tail. Only collapse a
        // multi-word overlap with new text after it; preserve deliberately repeated
        // whole phrases and single words (especially repeated Quran refrains).
        int overlap = 0;
        for (int n = Math.min(Math.min(before.size(), current.size() - 1), 10); n >= 2; n--) {
            boolean equal = true;
            for (int i = 0; i < n; i++) {
                if (!before.get(before.size() - n + i).equals(current.get(i))) { equal = false; break; }
            }
            if (equal) { overlap = n; break; }
        }
        ArrayList<String> result = new ArrayList<>(before);
        result.addAll(current.subList(overlap, current.size()));
        return boundedTail(result, DISPLAY_TOKENS, DISPLAY_CHARS);
    }

    private static List<String> tokens(String value) {
        if (value == null || value.trim().isEmpty()) return Collections.emptyList();
        String bounded = value.length() > MAX_INPUT_CHARS ? value.substring(value.length() - MAX_INPUT_CHARS) : value;
        // A clipped low surrogate must not enter displayed text.
        if (!bounded.isEmpty() && Character.isLowSurrogate(bounded.charAt(0))) bounded = bounded.substring(1);
        ArrayList<String> result = new ArrayList<>();
        for (String token : bounded.trim().split("[\\s\\p{Z}]+")) if (!token.isEmpty()) result.add(token);
        return result;
    }

    private static List<String> tail(List<String> words, int limit) {
        return new ArrayList<>(words.subList(Math.max(0, words.size() - limit), words.size()));
    }

    private static List<String> boundedTail(List<String> words, int tokenLimit, int charLimit) {
        List<String> result = tail(words, tokenLimit);
        int length = Math.max(0, result.size() - 1);
        for (String word : result) length += word.length();
        while (result.size() > 1 && length > charLimit) length -= result.remove(0).length() + 1;
        if (result.size() == 1 && length > charLimit) {
            String value = result.get(0);
            int from = value.length() - charLimit;
            if (Character.isLowSurrogate(value.charAt(from))) from++;
            result.set(0, value.substring(from));
        }
        return result;
    }

    private static String join(List<String> words) { return String.join(" ", words); }
}
