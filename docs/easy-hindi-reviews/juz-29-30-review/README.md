# Juz 29 and 30

The app's Tanzil table places Juz 29 at 67:1–77:50 and Juz 30 at 78:1–114:6. The starting point for each source row matches the individually reviewed Arabic–Hindi record from [the edition review at da88d67](https://github.com/sundamunda299-rok/quran-app-advance/tree/da88d67152788b38f6dc00064bbcd44bfa6d33e5/docs/easy-hindi-reviews/juz-23-30-focused-audit-2026-12-06). The per-ayah SHA-256 checks matched for all 995 imported rows. A follow-up Arabic/Hindi reading refined the wording of 68:27, 90:20, 110:3 and 113:5, their touch targets and notes, and removed trailing blanks in three displayed paragraphs. Counts below compare against main at f49386a.

| Juz | Ayahs | Body words | Opening words | Edited ayahs | Changed Hindi paragraphs |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 | 431 | 2,661 | 44 | 429 | 87 |
| 30 | 564 | 2,308 | 148 | 564 | 82 |

The three fixture files record 2,913 exact Arabic-to-Hindi selections, 3,053 independently anchored reverse selections and 2,247 popup meanings. The reader suite also traverses every ayah and tests all four opening words in 48 surahs at 360 and 510 px. Run it through the repository's existing API 35 native-reader verification job. The Hindi tests check the exported and packaged records independently of touch geometry.

Examples include the speaker and subject of forgiveness at 71:4, the separate action and manner of distancing oneself at 73:10, the upright religious way at 98:5 and the explanation of divine self-sufficiency at 112:2.

## Para 30 follow-up, edition 1.3.58

Two independent readings covered 78:1–114:6, all 564 ayahs and 2,308 Arabic body words.
The 37 Bismillah openings add 148 Arabic words. The review compared the packaged
Hindi and its tap owners against Tanzil Arabic and consulted the archived Al-Omari
and Saheeh editions and the Quranic Arabic Corpus for disputed terms or syntax.

- At 78:34, the cup is full to the brim. At 83:21, the angels witness the record.
- At 90:8–9, the verb for giving applies to the eyes, tongue and lips. The Hindi
  now carries one question across both ayahs, with each noun retaining its own tap.
- At 106:1–2, the first ayah supplies the reason. The second identifies the winter
  and summer journeys, giving the Hindi case markers their local Arabic owners.
- Conditional, relative and exception clauses keep their connections across ayahs,
  including 80:24–25, 92:5–10, 96:9–10 and 110:1–3.

The reader tests use Android API 35, including taps in both directions at 360 and
510 px with collapsed and expanded Hindi clauses. The updated fixtures check
individual owners such as `की`, `का`, `लिए`, `कि` and `में`.

[Quranic Arabic Corpus on 90:8–9](https://corpus.quran.com/treebank.jsp?chapter=90&verse=9)
· [Al-Qurtubi on 78:34](https://quran.com/ar/an-naba/34/tafsirs/ar-tafseer-al-qurtubi)
· [Al-Tabari on the record in 83:20–21](https://quran.com/ar/al-mutaffifin/20/tafsirs/ar-tafsir-al-tabari)
