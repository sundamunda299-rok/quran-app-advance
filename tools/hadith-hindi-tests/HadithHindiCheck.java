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
                    if (n == 3113 || n == 3114) {
                        int firstPrayer = n == 3113 ? 819 : 423;
                        int secondPrayer = n == 3113 ? 835 : 447;
                        expect(row, firstPrayer, "क़बूल कर");
                        expect(row, secondPrayer, "क़बूल कर");
                        var firstLink = row.paired(row.source.get(firstPrayer - 1), true).get(0);
                        var secondLink = row.paired(row.source.get(secondPrayer - 1), true).get(0);
                        require(firstLink.end < secondLink.start);
                        require(!row.hindiGroup(firstLink).contains(secondLink));
                    }
                    if (n == 3165) {
                        expect(row, 41, "ज़रूर रोज़ा रखूँगा");
                        expect(row, 59, "ज़रूर रोज़ा रखूँगा");
                        expect(row, 43, "ज़रूर नमाज़ पढ़ूँगा");
                        expect(row, 61, "ज़रूर नमाज़ पढ़ूँगा");
                    }
                    if (n == 3200) {
                        for (int i : new int[]{55, 63, 77, 88})
                            expect(row, i, i == 55 ? "एक क़ीरात मिलेगा" : "एक क़ीरात");
                        expect(row, 102, "दो क़ीरात");
                        expect(row, 115, "दो क़ीरात");
                    }
                    if (n == 3242) {
                        expect(row, 41, "अशजा");
                        expect(row, 42, "और ग़िफ़ार");
                    }
                    if (n == 3250) {
                        expect(row, 33, "ग़िफ़ार");
                        expect(row, 34, "और अशजा");
                    }
                    if (n == 3311 || n == 3312) {
                        int tens = n == 3311 ? 79 : 19;
                        var firstDigit = row.paired(row.source.get(tens - 1), true);
                        require(firstDigit.size() == 1);
                        require(firstDigit.equals(row.paired(row.source.get(tens), true)));
                        require(firstDigit.get(0).read(row.hindi).equals(n == 3311 ? "पंद्रह" : "चौदह"));
                        expect(row, tens + 2, n == 3311 ? "सौ थे" : "सौ");
                    }
                    if (n == 3313) {
                        for (int i : new int[]{215, 226, 237, 248}) expect(row, i, "दस लोगों को");
                    }
                    if (n == 3376) {
                        int previous = -1;
                        for (int i : new int[]{51, 76, 103}) {
                            expect(row, i, "हाँ");
                            expect(row, i + 1, "जीत मिलेगी");
                            var answer = row.paired(row.source.get(i - 1), true).get(0);
                            var victory = row.paired(row.source.get(i), true).get(0);
                            require(previous < answer.start && answer.end < victory.start);
                            previous = victory.end;
                        }
                    }
                    if (n == 3424) {
                        require(row.source.size() == 886);
                        var debt = row.paired(row.source.get(407), true);
                        require(debt.size() == 1 && debt.get(0).read(row.hindi).equals("तो छियासी"));
                        require(row.paired(debt.get(0), false).equals(row.source.subList(407, 409)));
                        expect(row, 410, "हज़ार");
                        expect(row, 886, "और उनकी बैअत की");
                    }
                    if (n == 3429) {
                        int previous = -1;
                        for (int i : new int[]{85, 88, 91}) {
                            var numberParts = row.paired(row.source.get(i - 1), true);
                            require(numberParts.size() == 1);
                            String text = numberParts.get(0).read(row.hindi);
                            require(text.endsWith(i == 85 ? "चौंतीस बार" : "तैंतीस बार"));
                            require(row.paired(numberParts.get(0), false).equals(row.source.subList(i - 1, i + 1)));
                            require(numberParts.get(0).start > previous);
                            previous = numberParts.get(0).end;
                        }
                    }
                    if (n == 3420) expect(row, 232, "उन्हें अस्सी");
                    if (n == 3583) expect(row, 309, "चालीस");
                    if (n == 3598) {
                        for (int index : new int[]{140, 193, 246, 296, 346, 395, 466})
                            expect(row, index, "हाँ");
                        for (int index : new int[]{609, 618, 627, 635}) expect(row, index, "दस");
                        expect(row, 644, "पाँच");
                    }
                    if (n == 3616) {
                        expect(row, 1384, "कच्ची ईंटें");
                        expect(row, 1390, "ईंटें");
                        expect(row, 1437, "शेर");
                    }
                    if (n == 3681 || n == 3682) {
                        expect(row, n == 3681 ? 79 : 36, "सुन रहे हैं");
                        expect(row, n == 3681 ? 86 : 51, "पता चल गया है");
                    }
                    if (n == 3746) {
                        expect(row, 47, "नौ");
                        expect(row, 48, "बेटियाँ");
                        expect(row, 51, "नौ");
                        expect(row, 52, "बहनें");
                    }
                    if (n == 3747) {
                        expect(row, 35, "छह");
                        expect(row, 36, "बेटियाँ");
                    }
                    if (n == 3804) {
                        for (int index : new int[]{29, 38, 47}) expect(row, index, "मैं");
                    }
                    if (n == 3826) {
                        for (int index : new int[]{699, 1005, 1020}) expect(row, index, "आँसू");
                        expect(row, 1569, "अल्लाह की");
                    }
                    if (n == 3936) {
                        expect(row, 25, "सात");
                        expect(row, 32, "नौ");
                        expect(row, 65, "सात");
                        expect(row, 72, "नौ");
                    }
                    if (n == 3942) {
                        expect(row, 42, "अपनी हथेली");
                        expect(row, 45, "अपनी सवारी");
                    }
                    if (n == 3944) {
                        expect(row, 329, "कदा");
                        expect(row, 337, "कुदा");
                    }
                    if (n == 3963) {
                        expect(row, 40, "लोगों का");
                        expect(row, 42, "लोगों का");
                        expect(row, 144, "छह");
                        expect(row, 146, "सात");
                    }
                    if (n == 3978) {
                        expect(row, 103, "कौन");
                        expect(row, 119, "कौन");
                        expect(row, 187, "पहली");
                        expect(row, 370, "पहली");
                    }
                    if (n == 3001) {
                        expect(row, 48, "जहन्नम");
                        expect(row, 51, "जहन्नम");
                    }
                    if (n == 3217) {
                        expect(row, 22, "उन्होंने कहा");
                    }
                    if (n == 3233) {
                        expect(row, 7, "कुलैब ने");
                    }
                    if (n == 3328) {
                        expect(row, 231, "सादान");
                        expect(row, 236, "मुजाहिद ने");
                    }
                    if (n == 3992) {
                        expect(row, 61, "अपनी दाईं");
                        expect(row, 77, "अपनी बाईं");
                        expect(row, 72, "हम");
                        expect(row, 88, "हम");
                    }
                    if (n == 3997) {
                        expect(row, 48, "शहद का");
                        expect(row, 51, "जौ का");
                    }
                    if (n == 3998) {
                        expect(row, 44, "जौ");
                        expect(row, 48, "और शहद");
                    }
                    if (n == 3999) {
                        expect(row, 101, "उमर");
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
