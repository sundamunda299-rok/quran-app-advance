package com.aaris.quran;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.DriverManager;
import java.util.Arrays;

/** Host-side check against the generated Android database. No emulator or network required. */
public final class HadithHindiCheck {
    private static void require(boolean test) {
        if (!test) throw new AssertionError();
    }

    private static void expect(HadithHindi row, int position, String hindi) {
        var source = row.source.get(position - 1);
        var linked = row.paired(source, true);
        require(linked.size() == 1 && linked.get(0).read(row.hindi).equals(hindi));
        require(row.paired(linked.get(0), false).equals(java.util.List.of(source)));
    }

    private static void expectMeaning(HadithHindi row, int position, String text) {
        var linked = row.paired(row.source.get(position - 1), true);
        require(row.meaning(linked).contains(text));
        for (var piece : linked) {
            require(row.hindiGroup(piece).equals(linked));
            require(row.paired(piece, false).equals(java.util.List.of(row.source.get(position - 1))));
        }
    }

    private static void reject(HadithHindiPack pack, byte[] bytes) throws Exception {
        try {
            pack.install(new ByteArrayInputStream(bytes));
            throw new AssertionError("Accepted corrupt bytes");
        } catch (IOException expected) {
            // The previous verified installation must survive this failure.
        }
    }

    public static void main(String[] args) throws Exception {
        File cache = new File(args[0]);
        boolean download = args.length == 2 && "--download".equals(args[1]);
        for (var volume : HadithHindiPack.VOLUMES) checkVolume(cache, volume, download);
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "04000"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "5001"));
        require(HadithHindiPack.supports(HadithHindi.PREFIX + "1001"));
        require(HadithHindiPack.volumeFor(3999) == null);
        require(new HadithHindiPack(cache, HadithHindiPack.ORIGINAL).open(HadithHindi.PREFIX + "4000", "") == null);
        require(new HadithHindiPack(cache, HadithHindiPack.PART_4000).open(HadithHindi.PREFIX + "1", "") == null);
    }

    private static void checkVolume(File cache, HadithHindiPack.Volume volume, boolean download) throws Exception {
        byte[] bytes = Files.readAllBytes(Path.of(volume.path));
        HadithHindiPack pack = new HadithHindiPack(cache, volume);
        String first = HadithHindi.PREFIX + volume.first;
        require(pack.open(first, "") == null);
        require(!HadithHindiPack.supports("H:muslim:open-hadith-data-1515f6cba21e:0:1"));
        require(!HadithHindiPack.supports("H:bukhari:other:0:1"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "0"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "01001"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "2001"));
        if (download) {
            HadithHindiDownload.download(pack);
        } else {
            pack.install(new ByteArrayInputStream(bytes));
        }
        reject(pack, Arrays.copyOf(bytes, bytes.length - 1));
        reject(pack, Arrays.copyOf(bytes, bytes.length + 1));
        bytes[10] ^= 1;
        reject(pack, bytes);
        pack = new HadithHindiPack(cache, volume);
        try {
            pack.open(first, "different source");
            throw new AssertionError("Accepted changed source");
        } catch (IOException expected) { /* Correct edition but different wording. */ }

        int count = 0, words = 0, pieces = 0, glosses = 0;
        try (var db = DriverManager.getConnection("jdbc:sqlite:file:app/src/main/assets/hadith.sqlite?mode=ro");
             var query = db.prepareStatement("SELECT arabic FROM hadith WHERE id=?")) {
            for (int n = volume.first; n < volume.first + volume.count; n++) {
                String id = HadithHindi.PREFIX + n;
                query.setString(1, id);
                try (var result = query.executeQuery()) {
                    require(result.next());
                    String ar = result.getString(1);
                    HadithHindi row = pack.open(id, ar);
                    require(HadithHindiPack.supports(id) && HadithHindiPack.volumeFor(n) == volume);
                    require(row != null && row.arabic.equals(ar));
                    count++;
                    for (var word : row.source) {
                        var matches = row.paired(word, true);
                        require(!matches.isEmpty() && !row.meaning(matches).isBlank());
                        for (var part : matches) require(row.paired(part, false).contains(word));
                        words++;
                    }
                    for (var piece : row.translation) {
                        require(row.paired(piece, false).size() == piece.words.length);
                        var group = row.hindiGroup(piece);
                        require(group.contains(piece) && !row.meaning(group).isBlank());
                        for (var sibling : group) require(Arrays.equals(sibling.words, piece.words));
                        if (!piece.gloss.isEmpty()) glosses++;
                        pieces++;
                    }
                    if (n == 4000) {
                        for (int i : new int[]{69, 86, 104}) expect(row, i, "इस बात में");
                        require(row.meaning(row.paired(row.source.get(109), true)).contains("ज़ुल्म"));
                    }
                    if (n == 4001) {
                        expect(row, 34, "इब्राहीम को");
                        expect(row, 76, "इब्राहीम को");
                        var firstVerb = row.paired(row.source.get(31), true);
                        var secondVerb = row.paired(row.source.get(73), true);
                        require(firstVerb.size() == 2 && secondVerb.size() == 2);
                        require(row.hindiGroup(firstVerb.get(1)).equals(firstVerb));
                        require(firstVerb.get(1).end < secondVerb.get(0).start);
                    }
                    if (n == 4020) {
                        expect(row, 23, "नबीज़");
                        require(row.meaning(row.paired(row.source.get(22), true)).contains("भिगो"));
                    }
                    if (n == 4851) expect(row, 16, "तलाक़ दी");
                    if (n == 4899) {
                        for (int i : new int[]{39, 49, 59}) expect(row, i, "कोई तौबा करने वाला है");
                    }
                    if (n == 4953) {
                        expect(row, 92, "बेटी हैं");
                        expect(row, 93, "मेरे भाई की");
                    }
                    if (n == 4963) {
                        expect(row, 66, "या");
                        expect(row, 67, "तोहफ़ा है");
                    }
                    if (n == 5000) {
                        expect(row, 40, "सरीद था");
                        expectMeaning(row, 40, "शोरबे");
                        expect(row, 53, "कद्दू के टुकड़े");
                        expect(row, 65, "कद्दू");
                    }
                    if (n == 1) {
                        var messenger = row.paired(row.source.get(39), true);
                        require(messenger.size() == 2 && messenger.get(1).read(row.hindi).equals("को"));
                        var blessing = row.paired(row.source.get(44), true);
                        require(blessing.size() == 1 && blessing.get(0).read(row.hindi).equals("और सलामती दे"));
                        require(row.paired(row.source.get(47), true).get(0).read(row.hindi).contains("कामों"));
                        require(row.paired(row.source.get(48), true).get(0).read(row.hindi).contains("नीयतों"));
                        require(row.meaning(row.paired(row.source.get(48), true)).contains("इरादा"));
                        var firstHeard = row.paired(row.source.get(28), true);
                        var nextHeard = row.paired(row.source.get(38), true);
                        require(firstHeard.size() == 2 && nextHeard.size() == 2);
                        require(row.hindiGroup(firstHeard.get(1)).equals(firstHeard));
                        require(firstHeard.get(1).end < nextHeard.get(0).start);
                        require(row.paired(firstHeard.get(1), false).get(0).words[0] == 29);
                    }
                    if (n == 76) {
                        var heard = row.paired(row.source.get(66), true);
                        require(heard.size() == 2 && heard.get(1).read(row.hindi).equals("सुना है"));
                        require(!row.hindi.contains("रास्ता रास्ता"));
                    }
                    if (n == 358) {
                        expect(row, 168, "सिवा");
                        expect(row, 169, "आपके");
                    }
                    if (n == 462) expect(row, 272, "रात के");
                    if (n == 542) expect(row, 46, "के बीच");
                    if (n == 702) {
                        expect(row, 33, "बीच");
                        expect(row, 35, "और");
                    }
                    if (n == 837) {
                        expect(row, 82, "आपने");
                        expect(row, 87, "कही थी");
                    }
                    if (n == 947) expect(row, 31, "लेकिन");
                    if (n == 1000) {
                        expect(row, 42, "नहीं");
                        var eclipse = row.paired(row.source.get(42), true);
                        require(eclipse.size() == 3 && eclipse.get(1).read(row.hindi).equals("ग्रहण"));
                        require(row.hindiGroup(eclipse.get(2)).equals(eclipse));
                        require(row.paired(row.source.get(36), true).get(0).read(row.hindi).contains("चाँद"));
                    }
                    if (n == 1001) {
                        expect(row, 23, "ग्रहण लगा");
                        expect(row, 24, "सूरज को");
                    }
                    if (n == 1002) {
                        expect(row, 51, "नहीं");
                        var eclipse = row.paired(row.source.get(51), true);
                        require(eclipse.size() == 2 && eclipse.get(0).read(row.hindi).equals("ग्रहण")
                                && eclipse.get(1).read(row.hindi).equals("लगता"));
                        require(row.hindiGroup(eclipse.get(1)).equals(eclipse));
                    }
                    // In all three narrations ما يجد negates finding room to prostrate.
                    if (n == 1013 || n == 1014 || n == 1017) {
                        int position = n == 1013 ? 33 : n == 1014 ? 35 : 37;
                        expect(row, position, "नहीं");
                        expect(row, position + 1, "मिलती");
                        require(row.hindi.contains("नहीं मिलती"));
                    }
                    // The same spelling can refer to a narrator or to a religious practice.
                    if (n == 1017 || n == 1086 || n == 1343 || n == 1965) {
                        expectMeaning(row, 2, "सुनाने वाले का नाम");
                    }
                    if (n == 1018) {
                        // Each occurrence of nineteen links to its own two Arabic words.
                        for (int index : new int[]{26, 32}) {
                            var phrase = row.paired(row.source.get(index), true);
                            require(phrase.size() == 1 && phrase.get(0).read(row.hindi).equals("उन्नीस दिन"));
                            require(row.paired(phrase.get(0), false).equals(row.source.subList(index, index + 2)));
                        }
                    }
                    if (n == 1043) expect(row, 43, "और इशा को");
                    if (n == 1102) expect(row, 45, "और इशा");
                    if (n == 1336) {
                        expect(row, 33, "बिना");
                        expect(row, 34, "बर्बादी किए");
                    }
                    if (n == 1353) expectMeaning(row, 26, "मदद करना");
                    if (n == 1362) {
                        expect(row, 153, "चालीस");
                        expect(row, 189, "चालीस से");
                        expect(row, 227, "चालीस");
                    }
                    if (n == 1368) expectMeaning(row, 130, "मैंने सुन लिया है");
                    if (n == 1410) {
                        for (int position : new int[]{36, 40, 44, 48, 52}) expect(row, position, "एक सा");
                    }
                    if (n == 1443) expectMeaning(row, 65, "मिना");
                    if (n == 1465) expectMeaning(row, 7, "अबू जमरा हदीस सुनाने वाले");
                    if (n == 1473) expect(row, 60, "सईद को");
                    if (n == 1483) {
                        expectMeaning(row, 63, "ज़ुबैर को");
                        expect(row, 73, "ज़ुबैर के पास");
                    }
                    if (n == 1524) expect(row, 37, "ज़ुबैर को");
                    if (n == 1534) {
                        require(row.meaning(row.paired(row.source.get(139), true)).contains("सफ़ा और मरवा"));
                        require(row.meaning(row.paired(row.source.get(187), true)).contains("काबा"));
                    }
                    if (n == 1565) expectMeaning(row, 28, "मुज़दलिफ़ा");
                    if (n == 1575) expectMeaning(row, 11, "अबू जमरा हदीस सुनाने वाले");
                    if (n == 1607) {
                        for (int position : new int[]{33, 41, 49}) {
                            expect(row, position, "नहीं");
                            expect(row, position + 1, "कोई हरज");
                        }
                    }
                    if (n == 1749) {
                        expect(row, 49, "मना होगा");
                        require(row.meaning(row.paired(row.source.get(48), true)).contains("दाख़िल होना मना"));
                    }
                    if (n == 1770) expect(row, 36, "नहीं");
                    if (n == 1871) {
                        expect(row, 12, "अब्द");
                        expect(row, 13, "क़ारी");
                    }
                    if (n == 2000) {
                        expect(row, 35, "मुनाबज़ा के सौदे");
                        expect(row, 51, "मुलामसा के सौदे");
                        expect(row, 52, "मुलामसा का मतलब है");
                        expect(row, 55, "न");
                    }
                }
            }
        }
        require(count == volume.count);
        System.out.printf("PASS %d readings, %d Arabic words, %d Hindi fragments, %d glosses%n", count, words, pieces, glosses);
    }
}
