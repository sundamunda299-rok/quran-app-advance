package com.aaris.quran;

import org.json.JSONException;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.HashMap;
import java.util.Map;

/** Used only on the serialized Hindi worker. Opening a record is always local. */
final class HadithHindiPack {
    static final String REVISION = "f0dcc28a98db86f0e862361d30ebbf178995243b";
    static final String SHA256 = "7f2ed111d6730aec628530571a392676b48aeb33ea831ba32a0da33ecbae3f2d";
    static final int BYTES = 617735;
    static final int COUNT = 261;
    static final String PATH = "data/hadith/easy-hi/bukhari-v1.jsonl";
    private static final int[][] RANGES = {{1, 55}, {129, 180}, {327, 346}, {369, 369}, {480, 522}, {655, 692}, {830, 830}, {835, 883}, {942, 942}, {1000, 1000}};

    private final File file;
    private Map<Integer, String> rows;

    HadithHindiPack(File directory) {
        file = new File(directory, "bukhari-hi-" + SHA256 + ".jsonl");
    }

    static boolean supports(String id) {
        int n = HadithHindi.number(id);
        for (int[] range : RANGES) if (n >= range[0] && n <= range[1]) return true;
        return false;
    }

    private static byte[] readVerified(InputStream input) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream(BYTES);
        byte[] buffer = new byte[16384];
        for (int n; (n = input.read(buffer)) != -1;) {
            if (bytes.size() + n > BYTES) throw new IOException("Oversize Hindi pack");
            bytes.write(buffer, 0, n);
        }
        byte[] data = bytes.toByteArray();
        if (data.length != BYTES || !HadithHindi.digest(data).equals(SHA256))
            throw new IOException("Incomplete or corrupt Hindi pack");
        return data;
    }

    private static Map<Integer, String> index(byte[] data) throws IOException {
        Map<Integer, String> result = new HashMap<>();
        for (String row : new String(data, StandardCharsets.UTF_8).split("\n")) {
            int end = row.indexOf(',');
            if (!row.startsWith("[") || end < 2) throw new IOException("Invalid pack row");
            String ref = HadithHindi.PREFIX + row.substring(1, end);
            if (!supports(ref) || result.put(HadithHindi.number(ref), row) != null)
                throw new IOException("Unexpected or duplicate Hadith");
        }
        if (result.size() != COUNT) throw new IOException("Missing Hindi records");
        return result;
    }

    HadithHindi open(String id, String original) throws IOException, JSONException {
        if (!supports(id)) return null;
        if (rows == null) {
            if (!file.isFile()) return null;
            try (FileInputStream input = new FileInputStream(file)) {
                rows = index(readVerified(input));
            }
        }
        return new HadithHindi(id, original, rows.get(HadithHindi.number(id)));
    }

    void install(InputStream input) throws IOException {
        byte[] bytes = readVerified(input);
        Map<Integer, String> checked = index(bytes);
        File staging = File.createTempFile("bukhari-hi-", ".partial", file.getParentFile());
        try {
            try (FileOutputStream out = new FileOutputStream(staging)) {
                out.write(bytes);
                out.getFD().sync();
            }
            Files.move(staging.toPath(), file.toPath(), StandardCopyOption.ATOMIC_MOVE,
                    StandardCopyOption.REPLACE_EXISTING);
            rows = checked;
        } finally {
            Files.deleteIfExists(staging.toPath());
        }
    }
}
