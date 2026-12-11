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
    /** One attested adjacent negative may extend a rolling window by at most one token/33 chars. */
    public static final int NEGATION_CONTEXT_CHARS = 32;
    private static final long CONTEXT_GAP_MS = 5000;
    private static final int MAX_INPUT_CHARS = 8192;

    public static final class Update {
        /** Bounded rolling text, with one small adjacent-negation allowance. A long gap starts a fresh phrase. */
        public final String displayText;
        /** Up to five distinct, bounded rolling hypotheses for retrieval. */
        public final List<String> hypotheses;
        /** Current utterance alternatives, useful when context has changed. */
        public final List<String> utteranceHypotheses;
        public final boolean isFinal;
        public final long utteranceId;
        /** Monotonic on this transcript owner, including across reset; not a confidence value. */
        public final long revision;
        /** Final state may change without new ordered retrieval text. The final still reaches the UI. */
        public final boolean retrievalChanged;

        private Update(String displayText, List<String> hypotheses, List<String> utteranceHypotheses,
                boolean isFinal, long utteranceId, long revision, boolean retrievalChanged) {
            this.displayText = displayText;
            this.hypotheses = Collections.unmodifiableList(hypotheses);
            this.utteranceHypotheses = Collections.unmodifiableList(utteranceHypotheses);
            this.isFinal = isFinal;
            this.utteranceId = utteranceId;
            this.revision = revision;
            this.retrievalChanged = retrievalChanged;
        }
    }

    private List<String> committed = new ArrayList<>(), prefix = new ArrayList<>();
    private long currentId = -1, lastFinalAt = Long.MIN_VALUE;
    private long observedId = -1, discardedThroughId = -1, revision;
    private boolean finalized;
    private String lastSignature = "";
    private List<String> lastQueries = Collections.emptyList();

    public void reset() {
        committed.clear(); prefix.clear(); currentId = -1;
        observedId = discardedThroughId = -1; lastQueries = Collections.emptyList();
        lastFinalAt = Long.MIN_VALUE; finalized = false; lastSignature = "";
    }

    /** Null means an empty, duplicate, finalized, or stale callback caused no change. */
    public Update accept(long utteranceId, List<String> alternatives, boolean isFinal, long now) {
        if (utteranceId < 0 || utteranceId < observedId || utteranceId <= discardedThroughId) return null;
        observedId = utteranceId;
        if (alternatives == null || utteranceId == currentId && finalized) return null;
        LinkedHashSet<String> clean = new LinkedHashSet<>();
        int inspected = 0;
        for (String alternative : alternatives) {
            if (++inspected > 32) break;
            List<String> words = tokens(alternative);
            if (!words.isEmpty()) clean.add(join(boundedTail(words, DISPLAY_TOKENS, DISPLAY_CHARS)));
            if (clean.size() == MAX_ALTERNATIVES) break;
        }
        if (clean.isEmpty()) return null;
        // Empty provider callbacks fence stale ids, but never capture a context prefix.
        // Only actual speech determines whether a long pause starts a fresh query.
        if (utteranceId != currentId) {
            if (lastFinalAt != Long.MIN_VALUE && (now < lastFinalAt || now - lastFinalAt > CONTEXT_GAP_MS)) committed.clear();
            prefix = new ArrayList<>(committed);
            currentId = utteranceId;
            finalized = false;
            lastSignature = "";
        }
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
        List<String> retrieval = new ArrayList<>(queries);
        boolean changed = !retrieval.equals(lastQueries);
        lastQueries = new ArrayList<>(retrieval);
        return new Update(display, retrieval, utterances, isFinal, utteranceId, ++revision, changed);
    }

    /** No final result means provisional words must not leak into the next utterance. */
    public void discardPartial(long utteranceId) {
        if (utteranceId < 0 || utteranceId < observedId) return;
        observedId = utteranceId; discardedThroughId = Math.max(discardedThroughId, utteranceId);
        if (utteranceId == currentId && !finalized) {
            finalized = true;
            lastSignature = "";
        }
    }

    /** A source-preserving tail for follow/search callers; never clips an adjacent negative away. */
    public static String trailingQuery(String text, int maxWords) {
        int limit = Math.max(1, Math.min(SEARCH_TOKENS, maxWords));
        return join(boundedTail(tokens(text), limit, SEARCH_CHARS));
    }

    private static List<String> stitch(List<String> before, List<String> current) {
        // Independent final utterances may genuinely repeat words. Without explicit
        // provider overlap metadata, collapsing a shared tail would invent an omission.
        ArrayList<String> result = new ArrayList<>(before);
        result.addAll(current);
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

    private static List<String> boundedTail(List<String> words, int tokenLimit, int charLimit) {
        int first = Math.max(0, words.size() - tokenLimit);
        List<String> result = new ArrayList<>(words.subList(first, words.size()));
        int length = Math.max(0, result.size() - 1);
        for (String word : result) length += word.length();
        while (result.size() > 1 && length > charLimit) { length -= result.remove(0).length() + 1; first++; }
        if (result.size() == 1 && length > charLimit) {
            String value = result.get(0);
            int from = value.length() - charLimit;
            if (Character.isLowSurrogate(value.charAt(from))) from++;
            result.set(0, value.substring(from));
        }
        if (first > 0) {
            String preceding = words.get(first - 1);
            if (preceding.length() <= NEGATION_CONTEXT_CHARS && negative(preceding)) result.add(0, preceding);
        }
        return result;
    }

    private static boolean negative(String original) {
        if (TextMatch.negative(Arabic.safe(original))) return true;
        List<String> normalized = TextMatch.tokens(original);
        if (normalized.size() != 1) return false;
        String key = normalized.get(0);
        if (TextMatch.negative(key) || key.equals("ما") || key.equals("ना")
                || key.equals("wala") || key.equals("walam") || key.equals("walan")) return true;
        return key.length() > 1 && (key.charAt(0) == 'و' || key.charAt(0) == 'ف') && TextMatch.negative(key.substring(1));
    }

    private static String join(List<String> words) { return String.join(" ", words); }
}
