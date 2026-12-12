# Easy Hindi for Sahih al-Bukhari

This optional reading aid is a draft. It needs bilingual review before it can be described
as checked for religious meaning. The Arabic remains the source for reading, search,
voice following and evidence export.

## Reading and coverage

Open the individual Hadith in the Bukhari collection and tap **आसान हिंदी डाउनलोड करें**.
The button shows the size of the volume for the current record. A tap in either script
marks the corresponding words. For a split meaning like “मैंने … सुना”, tapping either part selects both
parts of that occurrence. The strip above navigation shows the Arabic and a short Hindi
meaning. Some terms, including वुज़ू and इक़ामत, have an extra explanation there. Tap the strip to scroll to the other
language. Tap the selected word again to hide or show the strip without moving the highlight.
Long press still selects text for copying.

The draft covers records 1–3,000 using the numbering of this edition. Other editions
may use different numbers. The reader keeps later records in Arabic.

| Record numbers | Source file | Arabic words | Hindi fragments |
| --- | --- | ---: | ---: |
| 1–2,000 | [First volume](../data/hadith/easy-hi/bukhari-v1.jsonl) | 135,253 | 143,869 |
| 2,001–3,000 | [Second volume](../data/hadith/easy-hi/bukhari-v1-2001.jsonl) | 77,422 | 80,960 |

Open a record in each range to install both volumes. Each has its own file, pinned
revision and SHA-256. Installing the second volume preserves an existing first volume.
If the app updates a volume's digest, tap the download button in that range to install
the revised text. Both volumes work offline after installation.

## Source and format

The original Hindi drafts were written with AI assistance from the vocalized narration column
in the repository's [Open-Hadith-Data](https://github.com/mhashim6/Open-Hadith-Data)
snapshot at revision `1515f6cba21efed20d8916bf55acef1dffa0d2d5`. Repeated transmission
formulas and names use shared Hindi wording. No third-party translation or commentary is
imported. See the [source license](../source-vault/hadith/open-hadith-data/LICENSE).

Each line in either editable file is a JSON array.
The first two fields are the record number and the SHA-256 of the displayed Arabic UTF-8
string. Remaining fields are arrays containing one Hindi text fragment followed by one or
more one-based Arabic positions. An optional final string is a short tap gloss for that
link. For example, `[" नीयतों से",49,"नीयत यानी वह इरादा जिससे कोई काम किया जाए"]`
shows only the first string in the reading. Keep the gloss on one fragment per set of IDs.
Count whitespace tokens containing an Arabic letter.
Standalone braces stay in the source and take no position. Concatenate fragments exactly,
including their authored spaces and punctuation. A word can own several nonadjacent
fragments. A fragment can be shared. Never infer correspondence by matching equal words.

The Android client checks the exact edition, number, source hash and link coverage. It
reads a commit-pinned file over HTTPS only after a button press, checks size and SHA-256
before atomic replacement and uses app-private storage excluded from backup. A fresh
process verifies local bytes before use. An invalid file needs an explicit retry.
Keep both volumes outside app assets and the SQLite evidence database. After editing a volume,
commit it first and use that data commit, byte count, digest and record count for
the corresponding volume in `HadithHindiPack.java`. Keep both pinned commits reachable.

## Notes for bilingual review

Use the source text for each number when comparing similar reports. In particular,
check the reading of **عملت** in 2,101 and **حرقه** in 2,722 against the edition.
The endings of 2,170 and 2,725 preserve the transmission text available here.
Review the historical insult in 2,529 and the indirect speech in 2,708–2,709 in context.
In 2,825 the tap note records an alternative interrogative reading of **هجر**.
In 2,932 the source explicitly has **أهجر** and the Hindi uses a question.

## Verification

Build the Android debug variant. Use the same local JAR directory as the host search tests.

```sh
python3 tools/check_offline_contract.py
python3 tools/check_hadith_hindi.py --dependencies "$DEPS" --apk app/build/outputs/apk/debug/app-debug.apk
```

The host test opens all 3,000 target numbers and checks availability, each shipped link
in both directions, repeated words, changed Arabic, truncated and corrupt files and reopening
from disk. Add `--download` to test both pinned GitHub files explicitly. CI uses local files.

Run the tap test in a new temporary directory using the existing native Quran reader harness.

```sh
python3 docs/easy-hindi-reviews/native-reader/prepare.py --repo . --workdir "$TEST_DIR"
cp app/src/main/java/com/aaris/quran/{HadithHindi*,VoiceArabicText,LinkedHadithHindi}.java \
   tools/hadith-hindi-tests/HadithHindiTapTest.java "$TEST_DIR/src/test/java/com/aaris/quran/"
python3 tools/check_hadith_hindi.py --dependencies "$DEPS" --tap-fixture "$TEST_DIR/rows.tsv"
mvn -f "$TEST_DIR/pom.xml" -Dtest=HadithHindiTapTest -Daaris.hadithFixture="$TEST_DIR/rows.tsv" test
```

The fixture test shapes every reading in Android API 35 with widths of 260, 340 and
480 pixels assigned in rotation. It checks the center of each word against the reader's
hit test, including wrapped continuations. Full touch events are exercised on a repeated
word example and on records 1, 358, 1,000, 1,001, 1,002, 1,013, 1,014, 1,017,
1,018, 1,102, 1,483, 1,607, 2,000, 2,002, 2,127, 2,150, 2,178, 2,467, 2,529, 2,562,
2,605, 2,844, 2,968, 2,982, 2,999 and 3,000.
These taps check the selected ranges in both scripts. Selected cases also check the meaning strip.
Without the fixture only the example runs.

For a full sweep, add `-Daaris.hadithAllTaps=true` to the Maven command with the fixture.
The test sends touch events at every checked word center and compares the resulting
Arabic and Hindi highlights with the positions in the pack. This also exercises split
meanings and separate occurrences of the same name.

The host checks also cover specific correspondences such as **إلا → सिवा** in 358,
**بين → बीच** in 702 and **لا → नहीं** in 1,000. The latter must stay separate from
the two parts of **ग्रहण … लगता**. In 1,013, 1,014 and 1,017, **ما يجد** must read
**नहीं मिलती** with a separate link for the negation. In 1,018 each **उन्नीस दिन** corresponds to
its own pair of Arabic words. In 1,102 the second reference to Isha must include **और इशा**.
The tests distinguish the narrator **सदक़ा** in 1,017 from charity in 1,353 and check
both mentions of **ज़ुबैर** in 1,483. In 1,607 each of the three **لا حرج** responses must
select its own **कोई हरज नहीं**. In 2,000 the mention of **मुलामसा** and its definition
have separate links even though they share a gloss.

In 2,178 the negations in the two clauses have separate links. In 2,605 **सदक़ा**
is the narrator's name and in 2,661 it means charity. The tests check all seven
repeated replies **जिब्रील** in 2,968, the five mentions of **मैंने नमाज़ पढ़ी** in
2,982, both **मुझे चादर ओढ़ा दो** requests in 2,999 and both references to
**दज्जाल** in 3,000, including the last Arabic word.

These checks establish coverage and catch regressions in selected readings.
They cannot certify the religious meaning of the translations.
