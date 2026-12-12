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
}
