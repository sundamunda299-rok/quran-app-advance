package com.aaris.quran;

import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/** The sole network path for Hindi Hadith. Called only by the explicit download button. */
final class HadithHindiDownload {
    static final String URL_BASE =
            "https://raw.githubusercontent.com/sundamunda299-rok/quran-app-advance/";

    static void download(HadithHindiPack pack) throws IOException {
        URL url = new URL(URL_BASE + HadithHindiPack.REVISION + "/" + HadithHindiPack.PATH);
        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(30000);
            connection.setUseCaches(false);
            connection.setRequestProperty("Accept-Encoding", "identity");
            if (connection.getResponseCode() != HttpURLConnection.HTTP_OK)
                throw new IOException("Hindi pack unavailable");
            try (InputStream input = connection.getInputStream()) {
                pack.install(input);
            }
        } finally {
            connection.disconnect();
        }
    }
}
