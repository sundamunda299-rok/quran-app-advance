# Easy Hindi for Sahih al-Bukhari

This optional reading aid is a draft. It needs bilingual review before it can be described
as checked for religious meaning. The Arabic remains the source for reading, search,
voice following and evidence export.

## Reading and coverage

Open the individual Hadith in the Bukhari collection and tap **आसान हिंदी डाउनलोड करें**.
Each download covers the range shown on the button. The original download stays usable. A tap in either script marks the corresponding
words. For a split meaning like “मैंने … सुना”, tapping either part selects both
parts of that occurrence. The strip above navigation shows the Arabic and a short Hindi
meaning. Some terms, including वुज़ू and इक़ामत, have an extra explanation there. Tap the strip to scroll to the other
language. Tap the selected word again to hide or show the strip without moving the highlight.
Long press still selects text for copying.

The draft covers records 1–1,000, 6,001–6,900 and 7,001–7,008 in this edition. Numbering can vary
across editions. Other records keep their existing Arabic reader.

## Source and format

The original Hindi drafts were written with AI assistance from the vocalized narration column
in the repository's [Open-Hadith-Data](https://github.com/mhashim6/Open-Hadith-Data)
snapshot at revision `1515f6cba21efed20d8916bf55acef1dffa0d2d5`. Repeated transmission
formulas and names use shared Hindi wording. No third-party translation or commentary is
imported. See the [source license](../source-vault/hadith/open-hadith-data/LICENSE).

Each line in an [editable volume](../data/hadith/easy-hi/) is a JSON array.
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
Keep the pack outside app assets and the SQLite evidence database. After editing the pack,
commit it first and use that data commit, byte count, digest, and record count in
`HadithHindiPack.java`. Keep the pinned commit reachable.

## Verification

Build the Android debug variant. Use the same local JAR directory as the host search tests.

```sh
python3 tools/check_offline_contract.py
python3 tools/check_hadith_hindi.py --dependencies "$DEPS" --apk app/build/outputs/apk/debug/app-debug.apk
```

The host test opens every supported number and checks availability, each shipped link
in both directions, repeated words, changed Arabic, truncated and corrupt files and reopening
from disk. Add `--download` to test the pinned GitHub file explicitly. CI uses local files.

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
word example and on records 1, 358, 1,000, 6,001, 6,010, 6,133, 6,158, 6,188, 6,328, 6,400, 6,525, 6,613, 6,614, 6,766, 6,861, 6,885, 6,886 and 7,008. Without the fixture only the example runs.

The host checks also cover specific correspondences such as **إلا → सिवा** in 358,
**بين → बीच** in 702 and **لا → नहीं** in 1,000. The latter must stay separate from
the two parts of **ग्रहण … लगता**. These checks establish coverage and catch regressions
in selected readings. In 6,001 the two occurrences of **الجيش** have separate links. In
6,010 **فلم** maps to both parts of **मगर … न**. The two mentions of **अल्लाह** at
the end of 7,008 select distinct occurrences. The last question in 6,400 links **لِمَ**
and **لَمْ** to **क्यों** and **नहीं** separately. Passing these checks cannot certify the
religious meaning of the translations.
