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
        if (linked.size() != 1 || !linked.get(0).read(row.hindi).equals(hindi)) {
            throw new AssertionError("Arabic position " + position + " (" + source.read(row.arabic)
                    + ") expected " + hindi + ", found " + row.meaning(linked));
        }
        require(row.paired(linked.get(0), false).equals(java.util.List.of(source)));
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
        boolean[] supported = new boolean[7009];
        for (var volume : HadithHindiPack.VOLUMES) {
            checkVolume(cache, volume, download);
            for (int n = volume.first; n < volume.first + volume.count; n++) {
                require(n > 0 && !supported[n]);
                supported[n] = true;
            }
        }
        for (int n = 6001; n <= 7008; n++) require(supported[n]);
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "7009"));
        for (int n = 0; n < supported.length; n++)
            require(HadithHindiPack.supports(HadithHindi.PREFIX + n) == supported[n]);
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "06001"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "07008"));
    }

    private static void checkVolume(File cache, HadithHindiPack.Volume volume, boolean download) throws Exception {
        byte[] bytes = Files.readAllBytes(Path.of(volume.path));
        HadithHindiPack pack = new HadithHindiPack(cache, volume);
        String first = HadithHindi.PREFIX + volume.first;
        require(pack.open(first, "") == null);
        for (var other : HadithHindiPack.VOLUMES) {
            if (other != volume) require(pack.open(HadithHindi.PREFIX + other.first, "") == null);
        }
        require(!HadithHindiPack.supports("H:muslim:open-hadith-data-1515f6cba21e:0:1"));
        require(!HadithHindiPack.supports("H:bukhari:other:0:1"));
        require(!HadithHindiPack.supports(first + "0000"));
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
                    if (n == 6001) {
                        expect(row, 41, "फ़ौज");
                        expect(row, 42, "अपनी दोनों आँखों से");
                        expect(row, 58, "फ़ौज ने");
                        var saw = row.paired(row.source.get(39), true);
                        require(saw.size() == 2 && row.hindiGroup(saw.get(1)).equals(saw));
                        require(row.meaning(saw).equals("मैंने देखी है"));
                    }
                    if (n == 6004 || n == 6005) {
                        int position = n == 6004 ? 36 : 28;
                        expect(row, position, "कम");
                        expect(row, position + 2, "ज़्यादा");
                    }
                    if (n == 6010) {
                        expect(row, 65, "दस");
                        expect(row, 68, "सात");
                        expect(row, 69, "सौ");
                        var negative = row.paired(row.source.get(76), true);
                        require(negative.size() == 2 && row.meaning(negative).equals("मगर न"));
                        require(row.hindiGroup(negative.get(1)).equals(negative));
                        expect(row, 94, "सिर्फ़ एक");
                    }
                    if (n == 6030 || n == 6394 || n == 6404 || n == 6725 || n == 6620) {
                        int pos = switch (n) {
                            case 6404 -> 20;
                            case 6725 -> 12;
                            case 6620 -> 69;
                            default -> 2;
                        };
                        expect(row, pos, n == 6725 ? "तौबा" : "सदक़ा");
                        String gloss = row.meaning(row.paired(row.source.get(pos - 1), true));
                        require(gloss.contains(n == 6620 ? "दान" : "नाम"));
                    }
                    if (n == 6030) {
                        expect(row, 25, "क़यामत");
                        expect(row, 40, "तुम्हारी क़यामत");
                        require(row.meaning(row.paired(row.source.get(24), true)).contains("हिसाब"));
                        require(row.meaning(row.paired(row.source.get(39), true)).contains("मौत"));
                    }
                    if (n == 6133) expect(row, 48, "तीन");
                    if (n == 6158) expect(row, 104, "पाँच");
                    if (n == 6188) {
                        expect(row, 28, "हल्की हैं");
                        expect(row, 31, "भारी हैं");
                    }
                    if (n == 6195) {
                        expect(row, 42, "कामों का फ़ैसला");
                        expect(row, 43, "नीयत के हिसाब से");
                    }
                    if (n == 6328) {
                        expect(row, 79, "उमर की");
                        expect(row, 812, "बढ़ाइए");
                        expect(row, 896, "दोनों की जान चली जाए");
                    }
                    if (n == 6400) {
                        expect(row, 57, "क्यों");
                        expect(row, 65, "क्यों");
                        expect(row, 66, "नहीं");
                    }
                    if (n == 6525) {
                        expect(row, 119, "चलिए");
                        expect(row, 120, "चलिए");
                        expect(row, 385, "चलिए");
                        expect(row, 386, "चलिए");
                    }
                    if (n == 6613) {
                        expect(row, 54, "कफ़्फ़ारा दो");
                        expect(row, 57, "और करो");
                    }
                    if (n == 6614) {
                        expect(row, 55, "करो");
                        expect(row, 59, "कफ़्फ़ारा दो");
                    }
                    if (n == 6766) {
                        expect(row, 91, "दो भी");
                        expect(row, 97, "दो भी");
                        expect(row, 98, "दो भी");
                        expect(row, 99, "दो भी");
                    }
                    if (n == 6861) {
                        expect(row, 301, "जौ का एक दाना");
                        expect(row, 319, "गेहूँ का एक दाना");
                        expect(row, 337, "एक कण");
                    }
                    if (n == 6885) {
                        expect(row, 510, "इतना ही और");
                        expect(row, 546, "दस");
                    }
                    if (n == 6886) {
                        expect(row, 347, "एक दीनार के");
                        expect(row, 379, "आधे");
                        expect(row, 394, "एक कण के");
                        expect(row, 729, "उन्हें निकालूँगा");
                        expect(row, 788, "उन्हें निकालूँगा");
                        expect(row, 848, "उन्हें निकालूँगा");
                    }
                    if (n == 6895) {
                        expect(row, 80, "जहन्नम के लिए");
                        require(row.meaning(row.paired(row.source.get(79), true)).contains("दूसरी रिवायतों"));
                    }
                    if (n == 6902 || n == 6908) {
                        int verb = n == 6902 ? 68 : 90;
                        var word = row.source.get(verb - 1);
                        var phrase = row.paired(word, true);
                        require(phrase.size() == 3);
                        require(row.meaning(phrase).equals(n == 6902 ? "तुम्हें दिया गया" : "उन्हें दिया गया"));
                        for (var part : phrase) require(row.hindiGroup(part).equals(phrase));
                    }
                    if (n == 6942) {
                        expect(row, 5, "तुम ख़र्च करो");
                        expect(row, 6, "मैं ख़र्च करूँगा");
                    }
                    if (n == 6954) {
                        expect(row, 81, "अल-इस्कंदरिया");
                        require(row.meaning(row.paired(row.source.get(80), true)).contains("शरह"));
                    }
                    if (n == 6956) {
                        expect(row, 189, "जौ के एक दाने");
                        expect(row, 229, "एक कण");
                        expect(row, 231, "राई के एक दाने");
                        expect(row, 385, "चौथी बार");
                    }
                    if (n == 6963) {
                        expect(row, 413, "पचास");
                        expect(row, 437, "पचास");
                        expect(row, 490, "दस");
                        expect(row, 506, "पाँच");
                        expect(row, 596, "पचास हैं");
                        expect(row, 601, "पाँच हैं");
                    }
                    if (n == 6986) {
                        expect(row, 74, "आ");
                        expect(row, 75, "आ");
                        expect(row, 76, "आ");
                    }
                    if (n == 7000) {
                        expect(row, 102, "पाँच");
                    }
                    if (n == 7008) {
                        int previous = -1;
                        for (int position : new int[]{40, 43}) {
                            expect(row, position, "अल्लाह");
                            var link = row.paired(row.source.get(position - 1), true).get(0);
                            require(link.start > previous && row.hindiGroup(link).size() == 1);
                            previous = link.end;
                        }
                        expect(row, 33, "हल्की हैं");
                        expect(row, 36, "भारी हैं");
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
                }
            }
        }
        require(count == volume.count);
        System.out.printf("PASS %d readings, %d Arabic words, %d Hindi fragments, %d glosses%n", count, words, pieces, glosses);
    }
}
