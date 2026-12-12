package com.aaris.quran;

import android.content.Context;
import android.graphics.RectF;
import android.os.SystemClock;
import android.text.Layout;
import android.view.MotionEvent;
import android.view.View;
import android.widget.ScrollView;
import android.widget.TextView;
import org.json.JSONArray;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.Assume;
import static org.junit.Assert.*;

@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35, manifest = Config.NONE)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
public class HadithHindiTapTest {
    private static void measure(TextView view, int width) {
        view.setLayoutParams(new android.widget.LinearLayout.LayoutParams(width, -2));
        view.measure(View.MeasureSpec.makeMeasureSpec(width, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED));
        view.layout(0, 0, width, view.getMeasuredHeight());
    }

    private static void tap(TextView view, HadithHindi.Span part) {
        Layout layout = view.getLayout();
        int line = layout.getLineForOffset(part.start);
        RectF bounds = new RectF();
        assertTrue(new RoundedTextHighlight(view.getContext()).boundsForLine(layout, part.start,
                Math.min(part.end, layout.getLineVisibleEnd(line)), line, bounds));
        long time = SystemClock.uptimeMillis();
        for (int action : new int[]{MotionEvent.ACTION_DOWN, MotionEvent.ACTION_UP}) {
            MotionEvent event = MotionEvent.obtain(time, time + action * 20L, action,
                    bounds.centerX() + view.getTotalPaddingLeft(),
                    bounds.centerY() + view.getTotalPaddingTop(), 0);
            view.dispatchTouchEvent(event);
            event.recycle();
        }
    }

    @Test public void wrappedRtlRepeatedWordSplitHindiAndReverse() throws Exception {
        Context context = RuntimeEnvironment.getApplication();
        String ar = "سَمِعْتُ عُمَرَ سَمِعْتُ";
        String hash = HadithHindi.digest(ar.getBytes(StandardCharsets.UTF_8));
        String row = new JSONArray().put(1).put(hash)
                .put(new JSONArray().put("मैंने").put(1))
                .put(new JSONArray().put(" उमर को").put(2))
                .put(new JSONArray().put(" सुना।").put(1))
                .put(new JSONArray().put(" फिर सुना।").put(3)).toString();
        HadithHindi data = new HadithHindi(HadithHindi.PREFIX + "1", ar, row);
        for (int width : new int[]{145, 530}) {
            VoiceArabicText source = new VoiceArabicText(context, ar);
            source.setTextSize(28);
            source.setTextIsSelectable(true);
            TextView footer = new TextView(context);
            LinkedHadithHindi linked = new LinkedHadithHindi(data, source, footer,
                    new ScrollView(context), new Appearance(), false);
            measure(source, width);
            measure(linked.hindi, width);
            tap(source, data.source.get(0));
            assertTrue(footer.getText().toString(), footer.getText().toString().contains("मैंने सुना"));
            tap(source, data.source.get(2));
            assertTrue(footer.getText().toString(), footer.getText().toString().contains("फिर सुना"));
            tap(linked.hindi, data.translation.get(2));
            assertTrue(footer.getText().toString().contains("मैंने सुना"));
            assertFalse(footer.getText().toString().contains("फिर"));
            tap(linked.hindi, data.translation.get(1));
            assertTrue(footer.getText().toString(), footer.getText().toString().contains("عُمَرَ"));
            assertEquals(ar, source.getText().toString());
            tap(linked.hindi, data.translation.get(1));
            assertEquals(View.GONE, footer.getVisibility());
            tap(linked.hindi, data.translation.get(1));
            assertEquals(View.VISIBLE, footer.getVisibility());
            assertTrue(footer.getText().toString().contains("عُمَرَ"));
        }
    }

    private static int checkWords(int number, LinkedHadithHindi reader, TextView view,
                                  List<HadithHindi.Span> parts) {
        Layout layout = view.getLayout();
        RoundedTextHighlight marker = new RoundedTextHighlight(view.getContext());
        RectF rect = new RectF();
        String text = view.getText().toString();
        int checked = 0;
        for (HadithHindi.Span part : parts) {
            // Use the middle of each actual word, including every wrapped Hindi continuation.
            for (int start = part.start; start < part.end;) {
                if (Character.isWhitespace(text.charAt(start))) { start++; continue; }
                int line = layout.getLineForOffset(start);
                int end = start + 1;
                while (end < part.end && end < layout.getLineEnd(line)
                        && !Character.isWhitespace(text.charAt(end))) end++;
                String where = number + " at " + start + " " + text.substring(start, end);
                assertTrue(where, marker.boundsForLine(layout, start, end, line, rect));
                assertSame(where, part, reader.hit(view, parts, rect.centerX() + view.getTotalPaddingLeft(),
                        rect.centerY() + view.getTotalPaddingTop()));
                checked++;
                start = end;
            }
        }
        assertNull(reader.hit(view, parts, -1, 1));
        assertNull(reader.hit(view, parts, 1, -1));
        return checked;
    }

    private static void checkTap(HadithHindi row, VoiceArabicText source,
                                 LinkedHadithHindi reader, TextView footer, int index, String expected) {
        HadithHindi.Span word = row.source.get(index - 1);
        tap(source, word);
        assertTrue(footer.getText().toString().contains(expected));
        tap(reader.hindi, row.paired(word, true).get(0));
        assertTrue(footer.getText().toString().contains(word.read(row.arabic)));
        assertTrue(footer.getText().toString().contains(expected));
    }

    @Test public void installedCorpusHitTargets() throws Exception {
        String fixture = System.getProperty("aaris.hadithFixture");
        Assume.assumeNotNull(fixture);
        Context context = RuntimeEnvironment.getApplication();
        int readings = 0, ar = 0, hi = 0;
        try (var input = Files.newBufferedReader(Path.of(fixture))) {
            for (String line; (line = input.readLine()) != null;) {
                readings++;
                int tab = line.indexOf('\t');
                int n = new JSONArray(line.substring(tab + 1)).getInt(0);
                HadithHindi row = new HadithHindi(HadithHindi.PREFIX + n,
                        line.substring(0, tab), line.substring(tab + 1));
                VoiceArabicText source = new VoiceArabicText(context, row.arabic);
                source.setTextSize(28);
                source.setTextIsSelectable(true);
                TextView footer = new TextView(context);
                LinkedHadithHindi reader = new LinkedHadithHindi(row, source, footer,
                        new ScrollView(context), new Appearance(), false);
                int width = new int[]{260, 340, 480}[n % 3];
                measure(source, width);
                measure(reader.hindi, width);
                ar += checkWords(n, reader, source, row.source);
                hi += checkWords(n, reader, reader.hindi, row.translation);
                switch (n) {
                    case 1 -> checkTap(row, source, reader, footer, 49, "इरादा");
                    case 358 -> checkTap(row, source, reader, footer, 168, "सिवा");
                    case 1000 -> checkTap(row, source, reader, footer, 42, "नहीं");
                    case 2002 -> checkTap(row, source, reader, footer, 32, "छूते");
                    case 3000 -> checkTap(row, source, reader, footer, 44, "मैंने देखा");
                    case 3004 -> {
                        checkTap(row, source, reader, footer, 37, "तीस");
                        checkTap(row, source, reader, footer, 58, "साठ");
                    }
                    case 3034 -> {
                        for (int index : new int[]{34, 37, 42})
                            checkTap(row, source, reader, footer, index, "किसने");
                    }
                    case 3113, 3114 -> {
                        checkTap(row, source, reader, footer, n == 3113 ? 819 : 423, "क़बूल कर");
                        checkTap(row, source, reader, footer, n == 3113 ? 835 : 447, "क़बूल कर");
                    }
                    case 3165 -> {
                        for (int index : new int[]{41, 59})
                            checkTap(row, source, reader, footer, index, "ज़रूर रोज़ा रखूँगा");
                    }
                    case 3200 -> {
                        checkTap(row, source, reader, footer, 88, "एक क़ीरात");
                        checkTap(row, source, reader, footer, 102, "दो क़ीरात");
                        checkTap(row, source, reader, footer, 115, "दो क़ीरात");
                    }
                    case 3311 -> checkTap(row, source, reader, footer, 79, "पंद्रह");
                    case 3312 -> checkTap(row, source, reader, footer, 19, "चौदह");
                    case 3313 -> {
                        for (int index : new int[]{215, 226, 237, 248})
                            checkTap(row, source, reader, footer, index, "दस लोगों को");
                    }
                    case 3376 -> {
                        for (int index : new int[]{51, 76, 103}) {
                            checkTap(row, source, reader, footer, index, "हाँ");
                            checkTap(row, source, reader, footer, index + 1, "जीत मिलेगी");
                        }
                    }
                    case 3424 -> {
                        checkTap(row, source, reader, footer, 408, "छियासी");
                        checkTap(row, source, reader, footer, 409, "छियासी");
                        checkTap(row, source, reader, footer, 410, "हज़ार");
                        checkTap(row, source, reader, footer, 886, "ख़लीफ़ा");
                    }
                    case 3429 -> {
                        checkTap(row, source, reader, footer, 85, "चौंतीस");
                        checkTap(row, source, reader, footer, 88, "तैंतीस");
                        checkTap(row, source, reader, footer, 91, "तैंतीस");
                    }
                    case 3420 -> checkTap(row, source, reader, footer, 232, "अस्सी");
                    case 3583 -> checkTap(row, source, reader, footer, 309, "चालीस");
                    case 3598 -> {
                        for (int index : new int[]{140, 193, 246, 296, 346, 395, 466})
                            checkTap(row, source, reader, footer, index, "हाँ");
                        for (int index : new int[]{609, 618, 627, 635})
                            checkTap(row, source, reader, footer, index, "दस");
                        checkTap(row, source, reader, footer, 644, "पाँच");
                    }
                    case 3616 -> {
                        for (int index : new int[]{1384, 1390})
                            checkTap(row, source, reader, footer, index, "ईंटें");
                        checkTap(row, source, reader, footer, 1437, "शेर");
                    }
                    case 3681, 3682 -> {
                        checkTap(row, source, reader, footer, n == 3681 ? 79 : 36, "सुन रहे हैं");
                        checkTap(row, source, reader, footer, n == 3681 ? 86 : 51, "पता चल गया है");
                    }
                    case 3746 -> {
                        for (int index : new int[]{47, 51})
                            checkTap(row, source, reader, footer, index, "नौ");
                        checkTap(row, source, reader, footer, 52, "बहनें");
                    }
                    case 3747 -> {
                        checkTap(row, source, reader, footer, 35, "छह");
                        checkTap(row, source, reader, footer, 36, "बेटियाँ");
                    }
                    case 3804 -> {
                        for (int index : new int[]{29, 38, 47})
                            checkTap(row, source, reader, footer, index, "मैं");
                    }
                    case 3826 -> {
                        for (int index : new int[]{699, 1005, 1020})
                            checkTap(row, source, reader, footer, index, "आँसू");
                        checkTap(row, source, reader, footer, 1569, "अल्लाह की");
                    }
                    case 3936 -> {
                        checkTap(row, source, reader, footer, 25, "सात");
                        checkTap(row, source, reader, footer, 32, "नौ");
                        checkTap(row, source, reader, footer, 65, "सात");
                        checkTap(row, source, reader, footer, 72, "नौ");
                    }
                    case 3942 -> {
                        checkTap(row, source, reader, footer, 42, "अपनी हथेली");
                        checkTap(row, source, reader, footer, 45, "अपनी सवारी");
                    }
                    case 3944 -> {
                        checkTap(row, source, reader, footer, 329, "कदा");
                        checkTap(row, source, reader, footer, 337, "कुदा");
                    }
                    case 3963 -> {
                        checkTap(row, source, reader, footer, 40, "लोगों का");
                        checkTap(row, source, reader, footer, 42, "लोगों का");
                        checkTap(row, source, reader, footer, 144, "छह");
                        checkTap(row, source, reader, footer, 146, "सात");
                    }
                    case 3978 -> {
                        checkTap(row, source, reader, footer, 103, "कौन");
                        checkTap(row, source, reader, footer, 119, "कौन");
                        checkTap(row, source, reader, footer, 187, "पहली");
                        checkTap(row, source, reader, footer, 370, "पहली");
                    }
                    case 3001 -> {
                        checkTap(row, source, reader, footer, 48, "जहन्नम");
                        checkTap(row, source, reader, footer, 51, "जहन्नम");
                    }
                    case 3217 -> {
                        checkTap(row, source, reader, footer, 22, "उन्होंने कहा");
                    }
                    case 3233 -> {
                        checkTap(row, source, reader, footer, 7, "कुलैब ने");
                    }
                    case 3328 -> {
                        checkTap(row, source, reader, footer, 231, "सादान");
                        checkTap(row, source, reader, footer, 236, "मुजाहिद ने");
                    }
                    case 3992 -> {
                        checkTap(row, source, reader, footer, 61, "अपनी दाईं");
                        checkTap(row, source, reader, footer, 77, "अपनी बाईं");
                        checkTap(row, source, reader, footer, 72, "हम");
                        checkTap(row, source, reader, footer, 88, "हम");
                    }
                    case 3997 -> {
                        checkTap(row, source, reader, footer, 48, "शहद का");
                        checkTap(row, source, reader, footer, 51, "जौ का");
                    }
                    case 3998 -> {
                        checkTap(row, source, reader, footer, 44, "जौ");
                        checkTap(row, source, reader, footer, 48, "और शहद");
                    }
                    case 3999 -> {
                        checkTap(row, source, reader, footer, 101, "उमर");
                    }
                    case 4000 -> {
                        for (int index : new int[]{65, 82, 100})
                            checkTap(row, source, reader, footer, index, "अगर");
                        checkTap(row, source, reader, footer, 93, "हक़दार");
                    }
                }
            }
        }
        int total = 0;
        for (HadithHindiPack.Volume volume : HadithHindiPack.VOLUMES) total += volume.count;
        assertEquals(total, readings);
        System.out.printf("Checked %d Arabic and %d Hindi word centers in %d readings%n", ar, hi, readings);
    }
}
