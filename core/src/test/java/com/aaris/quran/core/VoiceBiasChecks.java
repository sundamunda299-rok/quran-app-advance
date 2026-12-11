package com.aaris.quran.core;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

/** Source-preserving vocabulary bounds, including negative particles at phrase boundaries. */
public final class VoiceBiasChecks {
    private static int checks;
    public static int run() {
        checks = 0;
        List<String> input = new ArrayList<>(Arrays.asList("  لا   تغضب  ", "لا تغضب", null, "", "a".repeat(81), "bad\u0000hint"));
        List<String> snapshot = VoiceBiasHints.sanitize(input); input.clear();
        require(snapshot.equals(Collections.singletonList("لا تغضب")), "Only bounded complete hints survive; no negative or Unicode clipping");
        try { snapshot.add("mutation"); throw new AssertionError("Immutable hints required"); }
        catch (UnsupportedOperationException expected) { checks++; }
        List<String> many = new ArrayList<>();
        for (int i = 0; i < 200; i++) many.add("क".repeat(60) + i);
        List<String> bounded = VoiceBiasHints.sanitize(many);
        require(bounded.size() <= VoiceBiasHints.MAX_HINTS, "Hint count stays bounded");
        require(bounded.stream().mapToInt(s -> s.getBytes(StandardCharsets.UTF_8).length).sum() <= VoiceBiasHints.MAX_UTF8_BYTES,
            "Byte budget accounts for multilingual UTF-8 rather than only Latin characters");
        String source = "one two three four five لا تغضب seven eight nine";
        List<String> phrases = VoiceBiasHints.passagePhrases(source, 4);
        require(String.join(" ", phrases).equals(source), "Contiguous phrase construction never rewrites source words");
        require(phrases.stream().anyMatch(s -> s.startsWith("لا تغضب")), "Arabic negation stays beside its predicate across a chunk boundary");
        String hindi = "एक दो तीन चार पाँच नहीं करो फिर अगला शब्द";
        require(VoiceBiasHints.passagePhrases(hindi, 4).stream().anyMatch(s -> s.startsWith("नहीं करो")),
            "Hindi negation remains with the next word");
        for(String negative:Arrays.asList("don't","نہیں","فَلَا","فَلَمْ","فَلَنْ")){
            require(VoiceBiasHints.passagePhrases("one two three four five "+negative+" predicate tail",4)
                .stream().anyMatch(s->s.startsWith(negative+" predicate")),"Normalized negative retains its source spelling: "+negative);
        }
        require(VoiceBiasHints.passagePhrases("not "+"a".repeat(80),4).isEmpty(),
            "An unfit negative/predicate pair is omitted whole, never turned into a positive hint");
        require(VoiceBiasHints.passagePhrases(source, 1).size() == 1, "Caller can bound source context without loading a corpus");
        String unicode = "𐐀".repeat(40);
        require(VoiceBiasHints.sanitize(Arrays.asList(unicode, "𐐀".repeat(81))).equals(Collections.singletonList(unicode)),
            "Supplementary code points are accepted whole or rejected whole");
        require(VoiceBiasHints.passagePhrases("", 20).isEmpty(), "Empty source creates no invented vocabulary");
        return checks;
    }
    private static void require(boolean value, String message) { checks++; if (!value) throw new AssertionError(message); }
}
