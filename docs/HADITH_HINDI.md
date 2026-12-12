# Easy Hindi for Sahih al-Bukhari

This optional reading aid is a draft. It needs bilingual review before it can be described
as checked for religious meaning. The Arabic remains the source for reading, search,
voice following and evidence export.

## Reading and coverage

Open a Bukhari record and tap **आसान हिंदी डाउनलोड करें**. The caption above
the button shows which volume will download. You can keep using each installed
volume offline. Numbering follows this edition and can differ from other editions.

| Records | Download |
| --- | --- |
| 1–1,000 | [Original volume](../data/hadith/easy-hi/bukhari-v1.jsonl) |
| 6,001–7,000 | [1,000 readings](../data/hadith/easy-hi/bukhari-v1-6001.jsonl) |
| 7,001–7,008 | [Final 8 readings](../data/hadith/easy-hi/bukhari-v1-7001.jsonl) |

The Arabic reader works for every record. A tap in either script marks the corresponding
words. For a split meaning like “मैंने … सुना”, tapping either part selects both parts
of that occurrence. The strip above navigation shows the Arabic and a short Hindi
meaning. Some words, including वुज़ू and इक़ामत, have an extra explanation there.
Tap the strip to scroll to the other language. Tap the selected word again to hide
or show the strip without moving the highlight. Long press still selects text for copying.

## Notes for bilingual reviewers

The last two volumes cover 1,008 records. All 74,420 Arabic word positions have links.
The source text, including the following readings that warrant particular review, stays
unchanged. The Hindi notes draw on the accompanying Arabic commentary in the
[repository snapshot](../source-vault/hadith/open-hadith-data/vocalized/bukhari.csv.gz).

| Record | Arabic position | What to check |
| --- | --- | --- |
| 6,030 | 25 and 40 | The first question mentions the Hour. For **ساعتكم**, the gloss follows Hisham's explanation at the end of this report, “तुम्हारी मौत”. |
| 6,895 | 80 | This narration reads **للنار**. The Hindi keeps “जहन्नम के लिए” and the tap note flags the parallel reading about Paradise discussed in the commentary. |
| 6,954 | 81 | The snapshot has **الإسكندرية**. The Hindi marks this as a textual issue. Compare **فاسحكوني** in the commentary and **فاسهكوني** in 6,000, both describing grinding. |
| 6,963 | 352–407 | Check the sequence of prophets and the wording of the approach near Sidrat al-Muntaha against this specific narration. |

## Source and format

The original Hindi drafts were written with AI assistance from the vocalized narration column
in the repository's [Open-Hadith-Data](https://github.com/mhashim6/Open-Hadith-Data)
snapshot at revision `1515f6cba21efed20d8916bf55acef1dffa0d2d5`. Repeated transmission
formulas and names use shared Hindi wording. No third-party Hindi translation is imported. See the [source license](../source-vault/hadith/open-hadith-data/LICENSE).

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

With the fixture, Robolectric lays out every record at each of 260, 340 and 480 pixels
on Android API 35. For each script the test checks the center of every word, including
wrapped continuations, against the reader’s hit test. It also sends touch events in both
directions on selected records. Without the fixture only the synthetic example runs.

The tests include cases where the same word appears more than once or the meaning
depends on context.

- In 6,001 the two occurrences of **الجيش** have separate links. In 6,010 **فلم**
  maps to both parts of **मगर … न**.
- **सदक़ा** is a narrator’s name in 6,030 and a donation in 6,620. The last question
  in 6,400 links **لِمَ** and **لَمْ** to **क्यों** and **नहीं** separately.
- In 6,902 and 6,908 the passive verbs link to “तुम्हें दिया गया” and “उन्हें दिया गया”
  respectively. In 6,942 **أَنْفِقْ** and **أُنْفِقْ** have different speakers.
- In 6,963 the checks distinguish fifty, ten and five prayers. In 6,986 each **आ**
  has its own link. The two mentions of **अल्लाह** at the end of 7,008 select
  distinct occurrences.

These tests verify the data and the reader. A bilingual reviewer still needs to check
the religious meaning of each translation.
