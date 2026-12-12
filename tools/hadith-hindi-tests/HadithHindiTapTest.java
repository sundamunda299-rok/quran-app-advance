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
        assertTrue("Expected " + expected + " for Arabic position " + index
                + ", got " + footer.getText(), footer.getText().toString().contains(expected));
        tap(reader.hindi, row.paired(word, true).get(0));
        assertTrue(footer.getText().toString().contains(word.read(row.arabic)));
        assertTrue("Expected " + expected + " for Arabic position " + index
                + ", got " + footer.getText(), footer.getText().toString().contains(expected));
    }

    @Test public void installedCorpusHitTargets() throws Exception {
        String fixture = System.getProperty("aaris.hadithFixture");
        Assume.assumeNotNull(fixture);
        Context context = RuntimeEnvironment.getApplication();
        int readings = 0, ar = 0, hi = 0;
        int[] widths = {260, 340, 480};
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
                for (int width : widths) {
                    measure(source, width);
                    measure(reader.hindi, width);
                    ar += checkWords(n, reader, source, row.source);
                    hi += checkWords(n, reader, reader.hindi, row.translation);
                    checkExamples(n, row, source, reader, footer);
                }
            }
        }
        int total = 0;
        for (HadithHindiPack.Volume volume : HadithHindiPack.VOLUMES) total += volume.count;
        assertEquals(total, readings);
        System.out.printf("Checked %d Arabic and %d Hindi word centers in %d readings at %d widths%n",
                ar, hi, readings, widths.length);
    }

    private static void checkExamples(int n, HadithHindi row, VoiceArabicText source,
                                      LinkedHadithHindi reader, TextView footer) {
        switch (n) {
            case 1 -> checkTap(row, source, reader, footer, 49, "इरादा");
            case 358 -> checkTap(row, source, reader, footer, 168, "सिवा");
            case 1000 -> checkTap(row, source, reader, footer, 42, "नहीं");
            case 6001 -> {
                checkTap(row, source, reader, footer, 40, "मैंने देखी है");
                checkTap(row, source, reader, footer, 41, "फ़ौज");
                checkTap(row, source, reader, footer, 58, "फ़ौज ने");
            }
            case 6010 -> checkTap(row, source, reader, footer, 77, "मगर न");
            case 6030 -> {
                checkTap(row, source, reader, footer, 2, "हदीस बताने वाले का नाम");
                checkTap(row, source, reader, footer, 25, "हिसाब");
                checkTap(row, source, reader, footer, 40, "तुम्हारी मौत");
            }
            case 6133 -> checkTap(row, source, reader, footer, 48, "तीन");
            case 6158 -> checkTap(row, source, reader, footer, 104, "पाँच");
            case 6188 -> checkTap(row, source, reader, footer, 28, "हल्की हैं");
            case 6328 -> {
                checkTap(row, source, reader, footer, 79, "उमर की");
                checkTap(row, source, reader, footer, 812, "बढ़ाइए");
                checkTap(row, source, reader, footer, 896, "दोनों की जान चली जाए");
            }
            case 6400 -> {
                checkTap(row, source, reader, footer, 57, "क्यों");
                checkTap(row, source, reader, footer, 65, "क्यों");
                checkTap(row, source, reader, footer, 66, "नहीं");
            }
            case 6525 -> {
                checkTap(row, source, reader, footer, 119, "चलिए");
                checkTap(row, source, reader, footer, 120, "चलिए");
                checkTap(row, source, reader, footer, 385, "चलिए");
                checkTap(row, source, reader, footer, 386, "चलिए");
            }
            case 6613 -> {
                checkTap(row, source, reader, footer, 54, "कफ़्फ़ारा दो");
                checkTap(row, source, reader, footer, 57, "और करो");
            }
            case 6614 -> {
                checkTap(row, source, reader, footer, 55, "करो");
                checkTap(row, source, reader, footer, 59, "कफ़्फ़ारा दो");
            }
            case 6620 -> checkTap(row, source, reader, footer, 69, "दान");
            case 6725 -> checkTap(row, source, reader, footer, 12, "तौबा यहाँ हदीस बताने वाले का नाम");
            case 6766 -> {
                checkTap(row, source, reader, footer, 91, "दो भी");
                checkTap(row, source, reader, footer, 97, "दो भी");
                checkTap(row, source, reader, footer, 98, "दो भी");
                checkTap(row, source, reader, footer, 99, "दो भी");
            }
            case 6861 -> {
                checkTap(row, source, reader, footer, 301, "जौ का एक दाना");
                checkTap(row, source, reader, footer, 319, "गेहूँ का एक दाना");
                checkTap(row, source, reader, footer, 337, "एक कण");
            }
            case 6885 -> {
                checkTap(row, source, reader, footer, 510, "इतना ही और");
                checkTap(row, source, reader, footer, 546, "दस");
            }
            case 6886 -> {
                checkTap(row, source, reader, footer, 347, "एक दीनार के");
                checkTap(row, source, reader, footer, 379, "आधे");
                checkTap(row, source, reader, footer, 394, "एक कण के");
                checkTap(row, source, reader, footer, 729, "उन्हें निकालूँगा");
                checkTap(row, source, reader, footer, 788, "उन्हें निकालूँगा");
                checkTap(row, source, reader, footer, 848, "उन्हें निकालूँगा");
            }
            case 6895 -> checkTap(row, source, reader, footer, 80, "दूसरी रिवायतों");
            case 6902 -> checkTap(row, source, reader, footer, 68, "तुम्हें दिया गया");
            case 6908 -> checkTap(row, source, reader, footer, 90, "उन्हें दिया गया");
            case 6942 -> {
                checkTap(row, source, reader, footer, 5, "तुम ख़र्च करो");
                checkTap(row, source, reader, footer, 6, "मैं ख़र्च करूँगा");
            }
            case 6954 -> {
                checkTap(row, source, reader, footer, 81, "अल-इस्कंदरिया");
            }
            case 6956 -> {
                checkTap(row, source, reader, footer, 189, "जौ के एक दाने");
                checkTap(row, source, reader, footer, 229, "एक कण");
                checkTap(row, source, reader, footer, 231, "राई के एक दाने");
                checkTap(row, source, reader, footer, 385, "चौथी बार");
            }
            case 6963 -> {
                checkTap(row, source, reader, footer, 413, "पचास");
                checkTap(row, source, reader, footer, 437, "पचास");
                checkTap(row, source, reader, footer, 490, "दस");
                checkTap(row, source, reader, footer, 506, "पाँच");
                checkTap(row, source, reader, footer, 596, "पचास हैं");
                checkTap(row, source, reader, footer, 601, "पाँच हैं");
            }
            case 6986 -> {
                checkTap(row, source, reader, footer, 74, "आ");
                checkTap(row, source, reader, footer, 75, "आ");
                checkTap(row, source, reader, footer, 76, "आ");
            }
            case 7000 -> {
                checkTap(row, source, reader, footer, 102, "पाँच");
            }
            case 7008 -> {
                checkTap(row, source, reader, footer, 40, "अल्लाह");
                checkTap(row, source, reader, footer, 43, "अल्लाह");
            }
        }
    }
}
