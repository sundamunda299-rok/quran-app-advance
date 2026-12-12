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

    private static void expectMeaning(HadithHindi row, int position, String meaning) {
        var linked = row.paired(row.source.get(position - 1), true);
        require(row.meaning(linked).equals(meaning));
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
        for (int n = 0; n < supported.length; n++)
            require(HadithHindiPack.supports(HadithHindi.PREFIX + n) == supported[n]);
        for (int n = 5000; n <= 6000; n++) require(supported[n]);
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "05000"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "03000"));
        require(!HadithHindiPack.supports(HadithHindi.PREFIX + "02001"));
    }

    private static void checkVolume(File cache, HadithHindiPack.Volume volume, boolean download) throws Exception {
        byte[] bytes = Files.readAllBytes(Path.of(volume.path));
        HadithHindiPack pack = new HadithHindiPack(cache, volume);
        String first = HadithHindi.PREFIX + volume.first;
        require(pack.open(first, "") == null);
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
                    if (n == 5000) {
                        expect(row, 53, "लौकी के टुकड़े");
                        expect(row, 65, "लौकी");
                    }
                    if (n == 5002) {
                        var saw = row.paired(row.source.get(21), true);
                        require(saw.size() == 2 && row.meaning(saw).equals("मैंने देखा"));
                        for (var half : saw) {
                            require(row.hindiGroup(half).equals(saw));
                            require(row.paired(half, false).equals(java.util.List.of(row.source.get(21))));
                        }
                        expect(row, 31, "कंधे");
                        expect(row, 40, "छुरी");
                        expect(row, 42, "नहीं");
                    }
                    if (n == 5007) {
                        for (int pos : new int[]{26, 38, 50, 62}) expect(row, pos, "क़ुरआन");
                        for (int pos : new int[]{36, 60}) expect(row, pos, "नहीं");
                        for (int pos : new int[]{42, 67}) expect(row, pos, "ख़ुशबू");
                    }
                    if (n == 5027 || n == 5029) {
                        expect(row, n == 5027 ? 27 : 30, "ताज़ी पकी खजूरें");
                        expect(row, n == 5027 ? 28 : 31, "ककड़ी के साथ");
                    }
                    if (n == 5094) {
                        for (int pos : new int[]{114, 116}) {
                            expect(row, pos, "कहाँ हैं");
                            expect(row, pos + 1, "अशअरी लोग");
                            var where = row.paired(row.source.get(pos - 1), true).get(0);
                            var people = row.paired(row.source.get(pos), true).get(0);
                            require(people.end < where.start && row.hindiGroup(where).size() == 1);
                        }
                    }
                    if (n == 5100) expect(row, 27, "गधों का");
                    if (n >= 5000 && n <= 6000) {
                        require(!row.hindi.contains("। कि "));
                        require(!row.hindi.contains("  "));
                    }
                    if (n == 5102) {
                        expect(row, 30, "खा लिए गए हैं");
                        expect(row, 36, "खा लिए गए हैं");
                        expect(row, 42, "ख़त्म कर दिए गए हैं");
                    }
                    if (n == 5124) {
                        expect(row, 185, "मैंने बात पहुँचा दी");
                        expect(row, 188, "मैंने बात पहुँचा दी");
                    }
                    if (n == 5157) {
                        expect(row, 32, "जो नशा पैदा करे");
                        expect(row, 34, "हराम है");
                    }
                    if (n == 5192) {
                        for (int pos : new int[]{52, 63, 68}) {
                            var pair = row.paired(row.source.get(pos - 1), true);
                            require(pair.size() == 2 && row.meaning(pair).contains("अल्लाह का नाम लो"));
                            require(row.hindiGroup(pair.get(1)).equals(pair));
                            expect(row, pos + 1, "नाम");
                        }
                    }
                    if (n == 5200) {
                        expect(row, 23, "दो");
                        expect(row, 25, "तीन बार");
                        expect(row, 35, "तीन बार");
                    }
                    if (n == 5208) {
                        expect(row, 93, "एक हज़ार");
                        expect(row, 94, "चार");
                        expect(row, 95, "सौ");
                        expect(row, 113, "सौ");
                    }
                    if (n == 5227) {
                        expect(row, 39, "दो तिहाई की");
                        expect(row, 47, "आधे की");
                        expect(row, 54, "एक तिहाई की");
                    }
                    if (n == 5252) {
                        for (int pos : new int[]{31, 37, 43, 56}) {
                            var parts = row.paired(row.source.get(pos - 1), true);
                            require(parts.size() == 2 && row.meaning(parts).equals("उसे पिलाओ"));
                            require(row.hindiGroup(parts.get(1)).equals(parts));
                            expect(row, pos + 1, "शहद");
                            var honey = row.paired(row.source.get(pos), true).get(0);
                            require(parts.get(0).end < honey.start && honey.end < parts.get(1).start);
                        }
                    }
                    if (n == 5288) {
                        for (int pos : new int[]{60, 78, 111, 159}) expect(row, pos, "महामारी");
                        expect(row, 260, "भागने के लिए");
                    }
                    if (n == 5300) {
                        expect(row, 22, "दम करने");
                        expect(row, 32, "दम करने की");
                    }
                    if (n == 5345) {
                        expect(row, 95, "उक़्बा");
                        expect(row, 96, "उमर");
                    }
                    if (n == 5360) {
                        expect(row, 221, "तीन");
                        expect(row, 222, "रातें");
                        expect(row, 288, "हर");
                        expect(row, 289, "रात");
                        expect(row, 293, "तीन");
                    }
                    if (n == 5379) {
                        for (int pos : new int[]{63, 73, 83}) {
                            expect(row, pos, "मैंने पूछा");
                            expect(row, pos + 4, "चोरी की हो");
                        }
                    }
                    if (n == 5395) {
                        var digit = row.paired(row.source.get(301), true);
                        require(digit.size() == 1 && digit.get(0).read(row.hindi).equals("उनतीस"));
                        require(row.paired(digit.get(0), false).equals(row.source.subList(301, 303)));
                    }
                    if (n == 5400) expect(row, 26, "लाल");
                    if (n == 5407) {
                        expect(row, 31, "दाएँ से");
                        expect(row, 35, "बाएँ से");
                    }
                    if (n == 5422) {
                        for (int pos : new int[]{68, 78}) expect(row, pos, "लोहे");
                        expect(row, 95, "इन्होंने पहन ली");
                        expect(row, 102, "तुमने पहन ली");
                    }
                    if (n == 5460) {
                        for (int pos : new int[]{35, 37, 38, 42}) expect(row, pos, "मैं हाज़िर हूँ");
                    }
                    if (n == 5484) {
                        expect(row, 23, "बालों में दूसरे बाल जोड़ने वाली");
                        expect(row, 24, "जुड़वाने वाली");
                        expect(row, 25, "गोदना गोदने वाली");
                        expect(row, 26, "और गुदवाने वाली पर");
                    }
                    if (n == 5500) expect(row, 59, "नहीं");
                    if (n == 5514) {
                        for (int pos : new int[]{42, 48, 54}) expect(row, pos, "तुम्हारी माँ");
                        expect(row, 60, "तुम्हारे पिता");
                    }
                    if (n == 5517) {
                        for (int pos : new int[]{141, 149}) expect(row, pos, "आसमान");
                        expect(row, 175, "सौ");
                        expect(row, 176, "दीनार");
                    }
                    if (n == 5538) {
                        var active = row.paired(row.source.get(59), true);
                        var passive = row.paired(row.source.get(61), true);
                        require(row.meaning(active).equals("रहम करता"));
                        require(row.meaning(passive).equals("रहम किया जाता"));
                        require(active.size() == 2 && passive.size() == 2);
                        require(active.get(1).end <= passive.get(0).start);
                    }
                    if (n == 5557) {
                        for (int pos : new int[]{21, 24, 27}) expect(row, pos, "अल्लाह की क़सम");
                    }
                    if (n == 5591) {
                        for (int pos : new int[]{22, 86}) expect(row, pos, "दो रकअत");
                    }
                    if (n == 5600) expect(row, 44, "कमर");
                    if (n == 5605) expect(row, 42, "दिन से");
                    if (n == 5612) expect(row, 41, "रातों से");
                    if (n == 5651) {
                        for (int pos : new int[]{33, 38}) {
                            expect(row, pos, "मत");
                            var verb = row.paired(row.source.get(pos), true);
                            require(verb.size() == 2 && row.meaning(verb).equals("ग़ुस्सा करो"));
                        }
                    }
                    if (n == 5735) expect(row, 40, "तुम्हारी छोटी चिड़िया ने");
                    if (n == 5756) {
                        for (int pos : new int[]{43, 48}) expect(row, pos, "तुम पर रहम करे");
                        expect(row, 51, "तुम्हें सही राह दिखाए");
                    }
                    if (n == 5782) {
                        for (int pos : new int[]{120, 130, 172}) expect(row, pos, "बैठ जाओ");
                        expect(row, 144, "खड़े हो जाओ");
                    }
                    if (n == 5836) {
                        expect(row, 65, "और तेरे नबी पर");
                        expect(row, 79, "और तेरे रसूल पर");
                        expect(row, 84, "और तेरे नबी पर");
                    }
                    if (n == 5841) {
                        int last = -1;
                        for (int pos : new int[]{101, 104, 107, 110, 113, 115, 117, 119, 121, 124}) {
                            expect(row, pos, "नूर");
                            var part = row.paired(row.source.get(pos - 1), true).get(0);
                            require(part.start > last);
                            last = part.end;
                        }
                    }
                    if (n == 5843) {
                        for (int pos : new int[]{77, 80, 83, 99}) {
                            var pair = row.paired(row.source.get(pos - 1), true);
                            require(pair.size() == 1);
                            require(row.meaning(pair).contains(pos == 99 ? "चौंतीस" : "तैंतीस"));
                            require(row.paired(pair.get(0), false).equals(row.source.subList(pos - 1, pos + 1)));
                        }
                    }
                    if (n == 5900) {
                        expect(row, 55, "मेरा दिल");
                        expect(row, 60, "मेरे दिल को");
                    }
                    // The same Arabic spelling can be a name, a common noun or an adjective.
                    if (n == 5080) expectMeaning(row, 2, "सदक़ा ने");
                    if (n == 5255) {
                        expectMeaning(row, 80, "साम का मतलब मौत है");
                        expectMeaning(row, 83, "साम का मतलब मौत है");
                    }
                    if (n == 5633) expectMeaning(row, 20, "तरीक़ा");
                    if (n == 5914) expectMeaning(row, 34, "आख़िरी");
                    if (n == 5924) {
                        for (int pos : new int[]{48, 57, 61}) expect(row, pos, "सौ");
                    }
                    if (n == 5956) expect(row, 35, "पेट");
                    if (n == 5957) expect(row, 38, "आँख");
                    if (n == 5959) expect(row, 43, "उसका मुँह");
                    if (n == 5971) {
                        for (int pos : new int[]{259, 268, 275}) expect(row, pos, "जी भर जाता");
                        for (int pos : new int[]{323, 328}) expect(row, pos, "पियो");
                    }
                    if (n == 5994) {
                        expect(row, 38, "वह अच्छी बात");
                        expect(row, 40, "चुप रहे");
                        expect(row, 49, "अपने पड़ोसी को");
                        expect(row, 57, "अपने मेहमान की");
                    }
                    if (n == 5997) {
                        expect(row, 38, "ख़ुशी");
                        expect(row, 53, "नाराज़गी");
                    }
                    if (n == 6000) {
                        expect(row, 54, "नहीं");
                        expect(row, 61, "नहीं");
                        expect(row, 83, "हवा");
                        expect(row, 109, "तेरे डर ने");
                    }
                    if (n == 3000) {
                        expect(row, 48, "मूसा को");
                        expect(row, 58, "ईसा को");
                        expect(row, 95, "फ़रिश्ते");
                        expect(row, 96, "मदीने की");
                        var seen = row.paired(row.source.get(43), true);
                        require(seen.size() == 2 && row.hindiGroup(seen.get(1)).equals(seen));
                        require(seen.get(1).end < row.paired(row.source.get(56), true).get(0).start);
                    }
                    if (n == 3004) {
                        expect(row, 37, "तीस");
                        expect(row, 58, "साठ");
                    }
                    if (n == 3034) {
                        expect(row, 34, "किसने");
                        expect(row, 37, "किसने");
                        expect(row, 42, "किसने");
                    }
                    if (n == 4000) {
                        expect(row, 76, "पाँच");
                        expect(row, 77, "नमाज़ें");
                        expect(row, 93, "ज़कात");
                        int previous = -1;
                        for (int position : new int[]{65, 82, 100}) {
                            expect(row, position, "अगर");
                            var link = row.paired(row.source.get(position - 1), true).get(0);
                            require(link.start > previous && row.hindiGroup(link).size() == 1);
                            previous = link.end;
                        }
                    }
                    if (n == 2002) {
                        expect(row, 32, "मुलामसा");
                        expect(row, 33, "और मुनाबज़ा");
                        require(row.meaning(row.paired(row.source.get(31), true)).contains("छूते"));
                    }
                    if (n == 2032) {
                        for (var word : row.source) {
                            if (word.read(ar).equals("مِنْ")) require(row.meaning(row.paired(word, true)).equals("से"));
                        }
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
