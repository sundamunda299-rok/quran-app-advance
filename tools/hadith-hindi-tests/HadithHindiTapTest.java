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
import org.robolectric.util.ReflectionHelpers;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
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
        touchCenter(view, bounds);
    }

    private static void touchCenter(TextView view, RectF bounds) {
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

    // Derive the expected selection directly from the pack IDs, independently of paired()
    // and hindiGroup(). Shared phrases select all their IDs, split phrases all their pieces.
    private static void checkSelection(String where, HadithHindi row, VoiceArabicText source,
                                       LinkedHadithHindi reader, HadithHindi.Span part, boolean arabic) {
        assertSame(where, part, ReflectionHelpers.getField(reader, "selected"));
        int[] bounds = new int[part.words.length * 2];
        for (int i = 0; i < part.words.length; i++) {
            HadithHindi.Span word = row.source.get(part.words[i] - 1);
            bounds[2 * i] = word.start;
            bounds[2 * i + 1] = word.end;
        }
        assertArrayEquals(where, bounds, ReflectionHelpers.getField(source, "translationRanges"));
        List<HadithHindi.Span> expected = new ArrayList<>();
        for (HadithHindi.Span piece : row.translation) {
            if (arabic ? Arrays.binarySearch(piece.words, part.words[0]) >= 0
                    : Arrays.equals(piece.words, part.words)) expected.add(piece);
        }
        assertEquals(where, expected, ReflectionHelpers.getField(reader, "active"));
    }

    private static int checkWords(int number, HadithHindi row, VoiceArabicText source,
                                  LinkedHadithHindi reader, TextView view, boolean allTaps) {
        List<HadithHindi.Span> parts = view == source ? row.source : row.translation;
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
                if (allTaps) {
                    touchCenter(view, rect);
                    checkSelection(where, row, source, reader, part, view == source);
                }
                checked++;
                start = end;
            }
        }
        assertNull(reader.hit(view, parts, -1, 1));
        assertNull(reader.hit(view, parts, 1, -1));
        return checked;
    }

    private static void checkTap(HadithHindi row, VoiceArabicText source, LinkedHadithHindi reader,
                                 TextView footer, int position, String expected) {
        HadithHindi.Span word = row.source.get(position - 1);
        tap(source, word);
        assertArrayEquals(new int[]{word.start, word.end}, ReflectionHelpers.getField(source, "translationRanges"));
        assertTrue(footer.getText().toString(), footer.getText().toString().contains(expected));
        assertEquals(row.paired(word, true), ReflectionHelpers.getField(reader, "active"));
        for (HadithHindi.Span piece : row.paired(word, true)) {
            // Reverse taps must redraw the exact occurrence, even with identical words elsewhere.
            tap(source, row.source.get(0));
            tap(reader.hindi, piece);
            int[] offsets = new int[piece.words.length * 2];
            for (int i = 0; i < piece.words.length; i++) {
                HadithHindi.Span part = row.source.get(piece.words[i] - 1);
                offsets[2 * i] = part.start;
                offsets[2 * i + 1] = part.end;
            }
            assertEquals(row.hindiGroup(piece), ReflectionHelpers.getField(reader, "active"));
            assertArrayEquals(offsets, ReflectionHelpers.getField(source, "translationRanges"));
            assertTrue(footer.getText().toString().contains(word.read(row.arabic)));
            assertTrue(footer.getText().toString(), footer.getText().toString().contains(expected));
        }
    }

    @Test public void installedCorpusHitTargets() throws Exception {
        String fixture = System.getProperty("aaris.hadithFixture");
        Assume.assumeNotNull(fixture);
        Context context = RuntimeEnvironment.getApplication();
        boolean allTaps = Boolean.getBoolean("aaris.hadithAllTaps");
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
                ar += checkWords(n, row, source, reader, source, allTaps);
                hi += checkWords(n, row, source, reader, reader.hindi, allTaps);
                // Repeated identical words must move the painted range, even if the
                // footer has the same text. Check every occurrence in both directions.
                if (n == 2127 || n == 2150 || n == 2467 || n == 2529 || n == 2562) {
                    int[] positions = n == 2127 ? new int[]{35, 59, 86}
                            : n == 2150 ? new int[]{55, 82}
                            : n == 2467 ? new int[]{19, 1229, 1231, 1238, 1258}
                            : n == 2529 ? new int[]{1425, 1527, 1822, 1851}
                            : new int[]{58, 75};
                    for (int pos : positions) {
                        HadithHindi.Span word = row.source.get(pos - 1);
                        List<HadithHindi.Span> pair = row.paired(word, true);
                        tap(source, word);
                        assertEquals(pair, ReflectionHelpers.getField(reader, "active"));
                        tap(reader.hindi, pair.get(0));
                        int[] ranges = ReflectionHelpers.getField(source, "translationRanges");
                        assertArrayEquals(new int[]{word.start, word.end}, ranges);
                    }
                }
                if (n == 2002) checkTap(row, source, reader, footer, 32, "छूते");
                if (n == 2178) {
                    checkTap(row, source, reader, footer, 48, "नहीं");
                    checkTap(row, source, reader, footer, 53, "न होती");
                }
                if (n == 2605) checkTap(row, source, reader, footer, 2, "सुनाने वाले का नाम");
                if (n == 2968) {
                    for (int pos : new int[]{95, 131, 165, 201, 237, 274, 330}) {
                        checkTap(row, source, reader, footer, pos, "जिब्रील");
                    }
                }
                if (n == 2982) {
                    for (int pos : new int[]{61, 64, 67, 70, 73}) {
                        checkTap(row, source, reader, footer, pos, "मैंने नमाज़ पढ़ी");
                        checkTap(row, source, reader, footer, pos + 1, "उनके साथ");
                    }
                }
                if (n == 2999) {
                    checkTap(row, source, reader, footer, 71, "मुझे चादर ओढ़ा दो");
                    checkTap(row, source, reader, footer, 72, "मुझे चादर ओढ़ा दो");
                }
                if (n == 3000) {
                    checkTap(row, source, reader, footer, 72, "और दज्जाल को");
                    checkTap(row, source, reader, footer, 98, "दज्जाल");
                }
                if (n == 2844) {
                    for (int position : new int[]{52, 69, 84, 101}) {
                        checkTap(row, source, reader, footer, position, "मेरी मदद कीजिए");
                    }
                }
                if (n == 1) checkTap(row, source, reader, footer, 49, "इरादा");
                if (n == 358) checkTap(row, source, reader, footer, 168, "सिवा");
                if (n == 1000) checkTap(row, source, reader, footer, 42, "नहीं");
                if (n == 1013) checkTap(row, source, reader, footer, 33, "नहीं");
                if (n == 1014) checkTap(row, source, reader, footer, 35, "नहीं");
                if (n == 1017) checkTap(row, source, reader, footer, 37, "नहीं");
                if (n == 1001) checkTap(row, source, reader, footer, 24, "सूरज को");
                if (n == 1002) checkTap(row, source, reader, footer, 52, "ग्रहण लगता");
                if (n == 1018) {
                    checkTap(row, source, reader, footer, 27, "उन्नीस दिन");
                    checkTap(row, source, reader, footer, 34, "उन्नीस दिन");
                }
                if (n == 1102) checkTap(row, source, reader, footer, 45, "और इशा");
                if (n == 1483) {
                    checkTap(row, source, reader, footer, 63, "ज़ुबैर को");
                    checkTap(row, source, reader, footer, 73, "ज़ुबैर के पास");
                }
                if (n == 1607) {
                    for (int index : new int[]{34, 42, 50}) {
                        checkTap(row, source, reader, footer, index, "हरज");
                        checkTap(row, source, reader, footer, index - 1, "नहीं");
                    }
                }
                if (n == 2000) {
                    checkTap(row, source, reader, footer, 51, "छू लेने");
                    checkTap(row, source, reader, footer, 52, "छू लेने");
                }
            }
        }
        assertEquals(HadithHindiPack.COUNT + HadithHindiPack.EXTENSION.count, readings);
        if (allTaps) System.out.printf("Verified %d complete touch selections%n", ar + hi);
        System.out.printf("Checked %d Arabic and %d Hindi word centers in %d readings%n", ar, hi, readings);
    }
}
