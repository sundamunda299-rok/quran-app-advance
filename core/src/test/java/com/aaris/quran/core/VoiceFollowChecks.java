package com.aaris.quran.core;

import java.util.Arrays;
import java.util.Collections;

/** Source-offset, lock-stability and frame-rate regressions; no microphone hardware is simulated. */
public final class VoiceFollowChecks {
    private static int checks;
    private static void check(boolean value, String message) {
        checks++;
        if (!value) throw new AssertionError(message);
    }

    public static void main(String[] args) {
        System.out.println("Voice follow checks passed: " + run());
    }

    public static int run() {
        checks = 0;
        VoiceGlideMotion hysteresis = new VoiceGlideMotion(2);
        check(!hysteresis.shouldStart(55) && hysteresis.shouldStart(57), "28dp start dead zone scales with density");
        check(hysteresis.isSettled(4) && !hysteresis.isSettled(5), "Tighter stop zone avoids repeated short starts");
        check(!hysteresis.shouldStart(Double.NaN) && hysteresis.step(Double.NaN, .016) == 0, "Invalid geometry never scrolls");
        int at60 = simulate(60, 1, 600), at120 = simulate(120, 1, 600);
        check(Math.abs(at60 - at120) <= 3, "60 and 120Hz use the same physical speed: " + at60 + "/" + at120);
        check(at60 > 200 && at60 < 400, "Glide moves steadily without a page jump");
        VoiceGlideMotion frameDrop = new VoiceGlideMotion(2);
        for (int i = 0; i < 60; i++) frameDrop.step(2000, 1. / 60.);
        check(frameDrop.step(2000, 10) <= 18, "A ten-second blocked frame cannot cause a catch-up jump");
        check(frameDrop.step(-2000, 1. / 60.) <= 0, "New reverse target never inherits forward velocity");
        check(simulate(120, 10, 603) <= 603 && simulate(120, 10, 603) >= 599, "Subpixel carry settles without overshoot");
        float anchor = VoiceGlideMotion.opticalAnchor(1000, 16, 96, 100);
        check(Math.abs(anchor - 387.28f) < .01f, "Optical center uses the viewport above the mic");
        check(anchor == VoiceGlideMotion.opticalAnchor(1000, 16, 0, 100), "Mic occlusion and bottom padding are not counted twice");
        check(1000 - anchor > 600, "Final-line centering requires an adaptive spacer, not a fixed 96 pixels");
        VoiceFollowYield user = new VoiceFollowYield();
        user.touchDown(1000);
        check(user.isBlocked(601000) && user.remainingDelay(601000) == Long.MAX_VALUE, "Ten-minute held touch never loses priority to auto-follow");
        user.touchUp(601000);
        check(user.isBlocked(604999) && !user.isBlocked(605000), "Touch yield starts from release, not initial DOWN");
        user.touchDown(610000); user.touchUp(610100);
        check(user.externalScroll(611000), "Post-UP fling postpones the pending automatic target");
        check(user.isBlocked(614999) && !user.isBlocked(615000), "Four seconds are counted from the last fling movement");
        check(!user.externalScroll(620000), "Unrelated programmatic scrolling does not start a user lock");

        String original = "🔊 قَالَ إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ";
        VoiceFollowTracker.Match match = VoiceFollowTracker.sourceMatch(original, "انما الاعمال بالنيات");
        check(match != null && match.matched == 3 && match.exact == 3, "Normalization preserves exact source-word evidence");
        check("بِالنِّيَّاتِ".equals(match.activeText(original)), "Last active word keeps all source vowel marks");
        check(match.start == original.codePointCount(0, original.indexOf('إ')), "Source offsets count supplementary symbols once");
        check(original.equals("🔊 قَالَ إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ"), "Matching never rewrites source text");

        String interrupted = "إِنَّمَا الْأَعْمَالُ قَالَ وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى";
        VoiceFollowTracker.Match interruption = VoiceFollowTracker.sourceMatch(interrupted, "الاعمال وانما لكل امرئ ما نوى");
        check(interruption != null && interruption.matched == 6 && "نَوَى".equals(interruption.activeText(interrupted)), "Narration interruption can be skipped without shifting word offsets");
        check(VoiceFollowTracker.sourceMatch("تغضب كثيرا", "لا تغضب كثيرا") == null, "Missing negative evidence prevents an opposite-meaning lock");
        check(VoiceFollowTracker.sourceMatch("قُلْ هُوَ اللَّهُ أَحَدٌ", "qul huwa allahu ahad") == null, "Cross-script search results do not invent Arabic word alignment");
        check(VoiceFollowTracker.sourceMatch("ordinary source passage", "telescope crayon") == null, "Unrelated speech has no source word");
        VoiceFollowTracker.Match typo = VoiceFollowTracker.sourceMatch("distinctive silver morning", "distinctive silver mornign");
        check(typo != null && typo.matched == 3 && typo.exact == 2 && typo.activeText("distinctive silver morning").equals("morning"), "One anchored long-word transposition retains original offsets");
        check(VoiceFollowTracker.evidenceKey(Arrays.asList("silver morning", "Silver  morning")).equals(
                VoiceFollowTracker.evidenceKey(Collections.singletonList("silver morning"))), "Duplicate N-best hypotheses are one evidence update");
        check(VoiceFollowTracker.evidenceKey(Arrays.asList("silver morning", "golden evening")).equals(
                VoiceFollowTracker.evidenceKey(Arrays.asList("golden evening", "silver morning"))), "N-best ordering cannot fabricate confirmation");

        VoiceFollowTracker firstAyah = new VoiceFollowTracker();
        Ayah secondAyah = new Ayah(1, 2, "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ", "fixture", 1);
        VoiceFollowTracker.Candidate firstContinuation = firstAyah.observe(Collections.singletonList(secondAyah),
                Collections.singletonList("الحمد لله رب العالمين"), "Q:1:1", 0, 1000);
        check(firstContinuation != null && firstContinuation.id.equals(secondAyah.id),
                "Zero-based first-ayah ordinal allows immediate canonical-next continuation");
        VoiceFollowTracker unknownOrdinal = new VoiceFollowTracker();
        Ayah openingAyah = new Ayah(1, 1, "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ", "fixture", 0);
        check(unknownOrdinal.observe(Collections.singletonList(openingAyah),
                Collections.singletonList("بسم الله الرحمن الرحيم"), "Q:2:1", -1, 1000) == null,
                "Unknown ordinal cannot confer next-ayah continuity on ordinal zero");

        Ayah distant = new Ayah(2, 40, "distinctive silver morning beautiful", "fixture", 47);
        VoiceFollowTracker tracker = new VoiceFollowTracker();
        check(tracker.observe(Collections.singletonList(distant), Collections.singletonList("distinctive silver"), "Q:1:1", 1, 1000) == null,
                "A distant result waits for independent evidence");
        check(tracker.observe(Collections.singletonList(distant), Collections.singletonList("distinctive silver"), "Q:1:1", 1, 1100) == null,
                "Repeated partial/final callbacks do not confirm a distant jump");
        check(tracker.observe(Collections.singletonList(distant), Collections.singletonList("unmatched distinctive silver"), "Q:1:1", 1, 1200) == null,
                "Unmatched leading ASR noise adds no supported confirmation");
        VoiceFollowTracker.Candidate confirmed = tracker.observe(Collections.singletonList(distant), Collections.singletonList("distinctive silver morning"), "Q:1:1", 1, 1400);
        check(confirmed != null && confirmed.id.equals(distant.id) && confirmed.match.activeText(distant.arabic).equals("morning"),
                "Additional supported speech confirms a distant candidate with its new active word");

        Ayah repeatedNext = new Ayah(55, 13, "فَبِأَيِّ آلَاءِ رَبِّكُمَا تُكَذِّبَانِ", "fixture", 500);
        Ayah repeatedLater = new Ayah(55, 16, repeatedNext.arabic, "fixture", 503);
        VoiceFollowTracker repetitions = new VoiceFollowTracker();
        VoiceFollowTracker.Candidate next = repetitions.observe(Arrays.asList(repeatedLater, repeatedNext),
                Collections.singletonList("فباي الاء ربكما تكذبان"), "Q:55:12", 499, 1000);
        check(next != null && next.id.equals(repeatedNext.id), "Canonical next ayah resolves a true repeated-text tie");
        repetitions.reset();
        check(repetitions.observe(Arrays.asList(repeatedLater, repeatedNext), Collections.singletonList("فباي الاء ربكما تكذبان"),
                "Q:2:1", 8, 1000) == null, "Repeated phrases far from the reader remain ambiguous");
        check(repetitions.observe(Arrays.asList(repeatedLater, repeatedNext), Collections.singletonList("الاء ربكما تكذبان"),
                "Q:2:1", 8, 1400) == null, "Two ambiguous updates do not pick an arbitrary repeated verse");
        VoiceFollowTracker.Match hadithMatch = VoiceFollowTracker.sourceMatch("distinctive silver morning", "distinctive silver");
        VoiceFollowTracker generic = new VoiceFollowTracker();
        check(generic.update(Collections.singletonList(new VoiceFollowTracker.Candidate("H:muslim:2", 2, hadithMatch)),
                "distinctive silver", "H:bukhari:1", 1, 1000) == null,
                "Different Hadith books cannot acquire canonical-next bias from matching numbers");
        VoiceFollowTracker oneCommon = new VoiceFollowTracker();
        Ayah longNext = new Ayah(2, 2, "many different source words", "fixture", 9);
        check(oneCommon.observe(Collections.singletonList(longNext), Collections.singletonList("unmatched trailing words"),
                "Q:2:1", 8, 1000) == null, "One coincidental common word cannot advance a multiword next ayah");
        Ayah sameAyahRepeated = new Ayah(2, 3, "first silver morning then silver morning", "fixture", 10);
        VoiceFollowTracker insideAyah = new VoiceFollowTracker();
        VoiceFollowTracker.Candidate laterOccurrence = insideAyah.observe(Collections.singletonList(sameAyahRepeated),
                Collections.singletonList("then silver morning"), sameAyahRepeated.id, 10, 1000);
        VoiceFollowTracker.Candidate shorterPartial = insideAyah.observe(Collections.singletonList(sameAyahRepeated),
                Collections.singletonList("silver morning"), sameAyahRepeated.id, 10, 1200);
        check(laterOccurrence != null && shorterPartial != null && laterOccurrence.match.activeEnd == shorterPartial.match.activeEnd,
                "A revised shorter partial does not jump back to an earlier equal phrase inside a long ayah");
        return checks;
    }

    private static int simulate(int fps, int seconds, int target) {
        VoiceGlideMotion motion = new VoiceGlideMotion(2);
        int position = 0;
        for (int frame = 0; frame < fps * seconds; frame++) {
            int delta = motion.step(target - position, 1. / fps);
            if (delta < 0 || position + delta > target) throw new AssertionError("Glide overshoot");
            position += delta;
        }
        return position;
    }
}
