package com.aaris.quran.core;

/** A common, deterministic evidence order. Scores are not probabilities of correctness. */
public final class FederatedRank {
    private FederatedRank() {}

    public static int compare(boolean referenceA, TextMatch a, boolean quranA, int hypothesisA,
                              String idA, boolean referenceB, TextMatch b, boolean quranB,
                              int hypothesisB, String idB) {
        int c = Boolean.compare(referenceB, referenceA);
        if (c != 0) return c;
        c = TextMatch.compareRank(a, b);
        if (c != 0) return c;
        // Alternatives are competing transcriptions, not independent votes. For otherwise
        // equivalent evidence, prefer the recognizer's earlier hypothesis before the corpus.
        // An unrelated exact Quran hit to hypothesis #3 must not displace the exact Hadith
        // wording actually shown in the query box from hypothesis #1.
        c = Integer.compare(hypothesisA, hypothesisB);
        if (c != 0) return c;
        // When the same query's exact wording occurs in both sources, keep the Quran
        // coordinate first. This never promotes weaker Quran evidence over a stronger Hadith.
        if (a.phrase && b.phrase) {
            c = Boolean.compare(quranB, quranA);
            if (c != 0) return c;
        }
        return idA.compareTo(idB);
    }
}
