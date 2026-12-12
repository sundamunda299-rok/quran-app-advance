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
    static final String REVISION = "ef63c94e4ec147c7883e6c5bf9aa6558d587df79";
    static final String SHA256 = "98ea7a3a6792d76123a762ebd6d61a0ded83c368649f374ef385007c49792348";
    static final int BYTES = 5507934;
    static final int COUNT = 2000;
    static final String PATH = "data/hadith/easy-hi/bukhari-v1.jsonl";

    // Independent downloads preserve an existing installation and its pinned revision.
    static final class Volume {
        final int first, count, bytes;
        final String revision, sha256, path;

        Volume(int first, int count, int bytes, String revision, String sha256, String path) {
            this.first = first;
            this.count = count;
            this.bytes = bytes;
            this.revision = revision;
            this.sha256 = sha256;
            this.path = path;
        }

        boolean contains(int n) {
            return n >= first && n < first + count;
        }
    }

    static final Volume ORIGINAL = new Volume(1, COUNT, BYTES, REVISION, SHA256, PATH);

    static final Volume[] VOLUMES = {
            ORIGINAL,
            new Volume(2001, 1000, 3098475,
                    "3998d97ab6bb2a07b8772fefeda832fa95c67898",
                    "88f4e96edf8610acb3566c15a5d7aba0daa971b5dc2b455887d96cbd875a3859",
                    "data/hadith/easy-hi/bukhari-v1-2001.jsonl"),
            new Volume(4000, 1, 4903,
                    "d587f19d0abe444b84f711d279b191d2238060d3",
                    "21ac392d1be8e3f47325d5a9d77cc535f3c684123b41b333df5a3ce03f8665a2",
                    "data/hadith/easy-hi/bukhari-v1-4000.jsonl"),
            new Volume(4001, 999, 3209234,
                    "d587f19d0abe444b84f711d279b191d2238060d3",
                    "863a19b304377a9ac57851d004eae0783cb8bb399d3ec5fa0e64ff509101c356",
                    "data/hadith/easy-hi/bukhari-v1-4001.jsonl"),
            new Volume(5000, 1, 2917,
                    "d5844b4c43cbdaba3c8e9b0a652b08d152397eb9",
                    "5b7bd6389bcd28265695ae01977c2f736fb6ab512a8f27d56d4e7066ad1e5039",
                    "data/hadith/easy-hi/bukhari-v1-5000.jsonl"),
            new Volume(5001, 999, 2683275,
                    "d5844b4c43cbdaba3c8e9b0a652b08d152397eb9",
                    "57a4c80bb2e42f18411c854e09675e06fe2fad22d4d1a8945da5711b870839e6",
                    "data/hadith/easy-hi/bukhari-v1-5001.jsonl"),
            new Volume(6000, 1, 6414,
                    "d5844b4c43cbdaba3c8e9b0a652b08d152397eb9",
                    "9592dcb84e567f601ed122c1b5b3fd1d5950ca0f83caa1b4a159d311446c1bc4",
                    "data/hadith/easy-hi/bukhari-v1-6000.jsonl"),
            new Volume(6001, 1000, 3131295,
                    "3d51ae0ec7d7fe6e6448fb4ba3d8dac89e65aa98",
                    "efbe1f7016ab7694b9a97edcab0a4cf59b4b9261e9b8573d1942091461e968fb",
                    "data/hadith/easy-hi/bukhari-v1-6001.jsonl"),
            new Volume(7001, 8, 21297,
                    "3d51ae0ec7d7fe6e6448fb4ba3d8dac89e65aa98",
                    "79f2e24370472d66fdbb4c4919fc765eddb34d992f7dba1bef877793cdbc56c9",
                    "data/hadith/easy-hi/bukhari-v1-7001.jsonl"),
    };

    static Volume volumeFor(int number) {
        for (Volume volume : VOLUMES) if (volume.contains(number)) return volume;
        return null;
    }

    final Volume volume;
    private final File file;
    private Map<Integer, String> rows;

    HadithHindiPack(File directory, Volume volume) {
        this.volume = volume;
        file = new File(directory, "bukhari-hi-" + volume.sha256 + ".jsonl");
    }

    static boolean supports(String id) {
        return HadithHindi.number(id) != 0;
    }

    private byte[] readVerified(InputStream input) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream(volume.bytes);
        byte[] buffer = new byte[16384];
        for (int n; (n = input.read(buffer)) != -1;) {
            if (bytes.size() + n > volume.bytes) throw new IOException("Oversize Hindi pack");
            bytes.write(buffer, 0, n);
        }
        byte[] data = bytes.toByteArray();
        if (data.length != volume.bytes || !HadithHindi.digest(data).equals(volume.sha256))
            throw new IOException("Incomplete or corrupt Hindi pack");
        return data;
    }

    private Map<Integer, String> index(byte[] data) throws IOException {
        Map<Integer, String> result = new HashMap<>();
        for (String row : new String(data, StandardCharsets.UTF_8).split("\n")) {
            int end = row.indexOf(',');
            if (!row.startsWith("[") || end < 2) throw new IOException("Invalid pack row");
            String ref = HadithHindi.PREFIX + row.substring(1, end);
            int number = HadithHindi.number(ref);
            if (!volume.contains(number) || result.put(number, row) != null)
                throw new IOException("Unexpected or duplicate Hadith");
        }
        if (result.size() != volume.count) throw new IOException("Missing Hindi records");
        return result;
    }

    HadithHindi open(String id, String original) throws IOException, JSONException {
        int number = HadithHindi.number(id);
        if (!volume.contains(number)) return null;
        if (rows == null) {
            if (!file.isFile()) return null;
            try (FileInputStream input = new FileInputStream(file)) {
                rows = index(readVerified(input));
            }
        }
        return new HadithHindi(id, original, rows.get(number));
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
