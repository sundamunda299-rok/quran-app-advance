# Easy Hindi for Sahih al-Bukhari

This optional reading aid is a draft. It needs bilingual review before it can be described
as checked for religious meaning. The Arabic remains the source for reading, search,
voice following and evidence export.

## Reading and coverage

Open the individual Hadith in the Bukhari collection and tap **आसान हिंदी डाउनलोड करें**.
One download covers all available records. A tap in either script marks the corresponding
words. The strip above navigation shows both sides. Tap the strip to scroll to the other
language, or the selected word again to clear it. Long press still selects text for copying.

The draft currently has 261 of the first 1,000 records. It covers 1–55, 129–180, 327–346,
369, 480–522, 655–692, 830, 835–883, 942 and 1000. Other records keep their existing
Arabic reader. Numbering is specific to this edition.

## Source and format

The original Hindi drafts were written with AI assistance from the vocalized narration column
in the repository's [Open-Hadith-Data](https://github.com/mhashim6/Open-Hadith-Data)
snapshot at revision `1515f6cba21efed20d8916bf55acef1dffa0d2d5`. Repeated transmission
formulas and names use shared Hindi wording. No third-party translation or commentary is
imported. See the [source license](../source-vault/hadith/open-hadith-data/LICENSE).

Each line in [the editable pack](../data/hadith/easy-hi/bukhari-v1.jsonl) is a JSON array.
The first two fields are the record number and the SHA-256 of the displayed Arabic UTF-8
string. Remaining fields are arrays containing one Hindi text fragment followed by one or
more one-based Arabic positions. Count whitespace tokens containing an Arabic letter.
Standalone braces stay in the source and take no position. Concatenate fragments exactly,
including their authored spaces and punctuation. A word can own several nonadjacent
fragments. A fragment can be shared. Never infer correspondence by matching equal words.

The Android client checks the exact edition, number, source hash and link coverage. It
reads a commit-pinned file over HTTPS only after a button press, checks size and SHA-256
before atomic replacement and uses app-private storage excluded from backup. A fresh
process verifies local bytes before use. An invalid file needs an explicit retry.
Keep the pack outside app assets and the SQLite evidence database. After editing the pack,
commit it first and use that data commit, byte count, digest, count and exact ranges in
`HadithHindiPack.java`. Keep the pinned commit reachable.

## Verification

Build the Android debug variant. Use the same local JAR directory as the host search tests.

```sh
python3 tools/check_offline_contract.py
python3 tools/check_hadith_hindi.py --dependencies "$DEPS" --apk app/build/outputs/apk/debug/app-debug.apk
```

The host test opens all 1,000 target numbers and checks availability, each shipped link
in both directions, repeated words, changed Arabic, truncated and corrupt files and reopening
from disk. Add `--download` to test the pinned GitHub file explicitly. CI uses local files.

Run the tap test in a new temporary directory using the existing native Quran reader harness.

```sh
python3 docs/easy-hindi-reviews/native-reader/prepare.py --repo . --workdir "$TEST_DIR"
cp app/src/main/java/com/aaris/quran/{HadithHindi*,VoiceArabicText,LinkedHadithHindi}.java \
   tools/hadith-hindi-tests/HadithHindiTapTest.java "$TEST_DIR/src/test/java/com/aaris/quran/"
mvn -f "$TEST_DIR/pom.xml" -Dtest=HadithHindiTapTest test
```

Automated coverage checks cannot decide whether each Hindi phrase conveys the intended meaning.
