package com.aaris.quran;

import org.json.JSONArray;
import org.json.JSONException;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Links are occurrences in the unmodified Arabic record, never a text search or a guessed offset. */
final class HadithHindi {
    static final String PREFIX = "H:bukhari:open-hadith-data-1515f6cba21e:0:";
    private static final Pattern TOKEN = Pattern.compile("\\S+");
    private static final Pattern LETTER = Pattern.compile("[ء-ي]");

    static final class Span {
        final int start, end;
        final int[] words;
        final String gloss;

        Span(int start, int end, String gloss, int... words) {
            this.gloss = gloss;
            this.start = start;
            this.end = end;
            this.words = words;
        }

        boolean matches(Span other) {
            for (int own : words) for (int id : other.words) if (id == own) return true;
            return false;
        }

        String read(String text) { return text.substring(start, end); }
    }

    final String arabic, hindi;
    final List<Span> source = new ArrayList<>(), translation = new ArrayList<>();

    static int number(String id) {
        if (!id.startsWith(PREFIX)) return 0;
        try {
            int n = Integer.parseInt(id.substring(PREFIX.length()));
            return HadithHindiPack.volumeFor(n) != null && id.equals(PREFIX + n) ? n : 0;
        } catch (NumberFormatException e) { return 0; }
    }

    static String digest(byte[] bytes) {
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder hex = new StringBuilder();
            for (byte b : hash) hex.append(Integer.toHexString(256 + (b & 255)).substring(1));
            return hex.toString();
        } catch (NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }

    // Each UTF-8 line is [number, Arabic SHA-256, [Hindi fragment, word id, ..., optional tap gloss], ...].
    HadithHindi(String id, String original, String line) throws IOException, JSONException {
        arabic = original;
        JSONArray row = new JSONArray(line);
        if (number(id) == 0 || row.getInt(0) != number(id)
                || !digest(original.getBytes(StandardCharsets.UTF_8)).equals(row.getString(1))) {
            throw new IOException("Hadith edition or wording changed");
        }
        Matcher token = TOKEN.matcher(original);
        while (token.find()) {
            if (LETTER.matcher(token.group()).find())
                source.add(new Span(token.start(), token.end(), "", source.size() + 1));
        }
        boolean[] linked = new boolean[source.size()];
        StringBuilder text = new StringBuilder();
        for (int i = 2; i < row.length(); i++) {
            JSONArray part = row.getJSONArray(i);
            if (part.length() < 2) throw new IOException("Missing word link");
            int start = text.length();
            text.append(part.getString(0));
            int end = text.length();
            while (start < end && !meaningful(text.charAt(start))) start++;
            while (start < end && !meaningful(text.charAt(end - 1))) end--;
            if (start == end) throw new IOException("Empty Hindi fragment");
            int limit = part.length();
            String gloss = "";
            if (part.get(limit - 1) instanceof String) {
                gloss = part.getString(--limit).trim();
                if (gloss.isEmpty() || limit < 2) throw new IOException("Invalid Hindi gloss");
            }
            int[] ids = new int[limit - 1];
            for (int k = 0; k < ids.length; k++) {
                int word = part.getInt(k + 1);
                if (word < 1 || word > linked.length) throw new IOException("Unknown Arabic word");
                ids[k] = word;
                linked[word - 1] = true;
            }
            Arrays.sort(ids);
            for (int k = 1; k < ids.length; k++) {
                if (ids[k] == ids[k - 1]) throw new IOException("Duplicate word link");
            }
            translation.add(new Span(start, end, gloss, ids));
        }
        if (linked.length == 0) throw new IOException("Empty source");
        for (boolean present : linked) if (!present) throw new IOException("Unlinked Arabic word");
        hindi = text.toString();
    }

    private static boolean meaningful(char c) {
        return Character.isLetterOrDigit(c) || Character.getType(c) == Character.NON_SPACING_MARK
                || Character.getType(c) == Character.COMBINING_SPACING_MARK || c == '॰';
    }

    // Keep both halves of a split Hindi meaning selected on a reverse tap, without
    // expanding through a shared fragment to the other words in a different link.
    List<Span> hindiGroup(Span tapped) {
        List<Span> group = new ArrayList<>();
        for (Span part : translation) if (Arrays.equals(part.words, tapped.words)) group.add(part);
        return group;
    }

    String meaning(List<Span> parts) {
        // A gloss on a shared phrase must not replace a more specific single-word gloss.
        Span best = null;
        for (Span part : parts) {
            if (!part.gloss.isEmpty() && (best == null || part.words.length < best.words.length))
                best = part;
        }
        if (best != null) return best.gloss;
        StringBuilder text = new StringBuilder();
        for (Span part : parts) {
            if (text.length() > 0) text.append(' ');
            text.append(part.read(hindi));
        }
        return text.toString();
    }

    List<Span> paired(Span selected, boolean fromArabic) {
        List<Span> result = new ArrayList<>();
        for (Span span : fromArabic ? translation : source) if (span.matches(selected)) result.add(span);
        return result;
    }
}
