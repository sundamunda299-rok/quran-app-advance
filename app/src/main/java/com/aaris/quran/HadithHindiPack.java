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
    static final String REVISION = "98c534da845d0f52b79c607db8cd838a6a1ecaf2";
    static final String SHA256 = "bcc475c291cb0b1f32bf9b976059d2b26896f7e7ccb4a258a7138be9f2fc49d7";
    static final int BYTES = 2776543;
    static final int COUNT = 1000;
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
    static final Volume EXTENSION = new Volume(2001, 100, 257288,
            "9ebc0289fd61e4a095eb2f20a8ac793b48e8ba66",
            "3c5d75cb97308aa3ebc1e80706218215b7861a2b563a8462dc8405d3c7f6b646",
            "data/hadith/easy-hi/bukhari-v1-2001.jsonl");

    // Keep the boundary reading separate from the adjacent translation project.
    static final Volume[] VOLUMES = {
            ORIGINAL, EXTENSION,
            new Volume(3000, 1, 4534,
                    "a4fa17761936d083b66aad1ea1973b473ea46166",
                    "f87bc45bbca9247fb39e094f949ad3c3b94a8e5148279fafd3ac9f3d0b54c71d",
                    "data/hadith/easy-hi/bukhari-v1-3000.jsonl"),
            new Volume(3001, 50, 125694,
                    "a4fa17761936d083b66aad1ea1973b473ea46166",
                    "b2877211cf0e0717aaeed6de383b21a19853d5c59e0530a27c48bb757185de28",
                    "data/hadith/easy-hi/bukhari-v1-3001.jsonl"),
            new Volume(4000, 1, 5324,
                    "a4fa17761936d083b66aad1ea1973b473ea46166",
                    "066da00a4dec544b50c0eee9c608928353617032067decd57e539260ed5b691a",
                    "data/hadith/easy-hi/bukhari-v1-4000.jsonl"),
            new Volume(5000, 1, 2917,
                    "3d404fea7e84b875d2c405604ff7ad9fd570e02d",
                    "5b7bd6389bcd28265695ae01977c2f736fb6ab512a8f27d56d4e7066ad1e5039",
                    "data/hadith/easy-hi/bukhari-v1-5000.jsonl"),
            new Volume(5001, 900, 2405764,
                    "3d404fea7e84b875d2c405604ff7ad9fd570e02d",
                    "958cfd4ed1700ef18abc3627b53d8473bef64db18bdd1f40abf11e6a43013975",
                    "data/hadith/easy-hi/bukhari-v1-5001.jsonl"),
            new Volume(6000, 1, 6414,
                    "3d404fea7e84b875d2c405604ff7ad9fd570e02d",
                    "9592dcb84e567f601ed122c1b5b3fd1d5950ca0f83caa1b4a159d311446c1bc4",
                    "data/hadith/easy-hi/bukhari-v1-6000.jsonl"),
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
