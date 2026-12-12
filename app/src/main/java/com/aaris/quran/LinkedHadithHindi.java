package com.aaris.quran;

import android.annotation.SuppressLint;
import android.graphics.Canvas;
import android.graphics.RectF;
import android.text.Layout;
import android.text.TextUtils;
import android.view.GestureDetector;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.Collections;
import java.util.List;
import java.util.StringJoiner;

import static com.aaris.quran.Glass.dp;
import static com.aaris.quran.HadithHindi.Span;

/** One selection shared by both scripts. The footer keeps the other side in view on long reports. */
final class LinkedHadithHindi {
    private final HadithHindi entry;
    private final VoiceArabicText arabic;
    private final TextView footer;
    private final ScrollView scroll;
    final TextView hindi;
    private final RoundedTextHighlight marker;
    private final int color;
    private Span selected;
    private List<Span> active = Collections.emptyList();

    LinkedHadithHindi(HadithHindi entry, VoiceArabicText arabic, TextView footer,
                      ScrollView scroll, Appearance style, boolean contrast) {
        this.entry = entry;
        this.arabic = arabic;
        this.footer = footer;
        this.scroll = scroll;
        marker = new RoundedTextHighlight(arabic.getContext());
        color = Appearance.mix(style.effectiveSurface(), style.accent, contrast ? .35f : .23f);
        hindi = new TextView(arabic.getContext()) {
            @Override protected void onDraw(Canvas canvas) {
                for (Span span : active) marker.draw(canvas, this, span.start, span.end, color);
                super.onDraw(canvas);
            }
        };
        hindi.setText(entry.hindi);
        hindi.setTextDirection(View.TEXT_DIRECTION_LTR);
        hindi.setLayoutDirection(View.LAYOUT_DIRECTION_LTR);
        hindi.setGravity(Gravity.START);
        hindi.setTextSize(style.translationSize);
        hindi.setTextColor(Appearance.readableAcross(style.translationInk(), style.effectiveSurface(), color));
        hindi.setLineSpacing(dp(hindi.getContext(), 4), 1.12f);
        hindi.setHyphenationFrequency(Layout.HYPHENATION_FREQUENCY_NONE);
        hindi.setTextIsSelectable(true);
        footer.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        footer.setGravity(Gravity.CENTER);
        footer.setMaxLines(3);
        footer.setEllipsize(TextUtils.TruncateAt.END);
        footer.setMinimumHeight(dp(hindi.getContext(), 48));
        touches(arabic, entry.source);
        touches(hindi, entry.translation);
    }

    private static String phrase(String text, List<Span> spans) {
        StringJoiner words = new StringJoiner(" ");
        for (Span span : spans) words.add(span.read(text));
        return words.toString();
    }

    private void select(Span tapped, boolean fromArabic) {
        if (selected == tapped) {
            selected = null;
            active = Collections.emptyList();
            arabic.setTranslationRanges(new int[0], color);
            hindi.invalidate();
            footer.setVisibility(View.GONE);
            return;
        }
        selected = tapped;
        List<Span> paired = entry.paired(tapped, fromArabic);
        List<Span> original = fromArabic ? Collections.singletonList(tapped) : paired;
        active = fromArabic ? paired : Collections.singletonList(tapped);
        int[] ranges = new int[original.size() * 2];
        for (int i = 0; i < original.size(); i++) {
            ranges[i * 2] = original.get(i).start;
            ranges[i * 2 + 1] = original.get(i).end;
        }
        arabic.setTranslationRanges(ranges, color);
        hindi.invalidate();
        String label = "\u2067" + phrase(entry.arabic, original) + "\u2069  ·  \u2066" + phrase(entry.hindi, active) + "\u2069";
        footer.setText(label);
        footer.setContentDescription(label + "। दूसरी भाषा में यहाँ जाएँ");
        footer.setVisibility(View.VISIBLE);
        footer.setOnClickListener(v -> {
            TextView target = fromArabic ? hindi : arabic;
            Layout layout = target.getLayout();
            if (layout == null) return;
            int top = layout.getLineTop(layout.getLineForOffset(paired.get(0).start));
            int[] at = new int[2], origin = new int[2];
            target.getLocationInWindow(at);
            scroll.getLocationInWindow(origin);
            scroll.smoothScrollTo(0, Math.max(0, scroll.getScrollY() + at[1] - origin[1]
                    + target.getTotalPaddingTop() + top - scroll.getHeight() / 3));
        });
    }

    // Same line-clipped Android selection geometry as the linked Quran reader. Never round a
    // tap on empty space to the nearest word, especially at the ends of wrapped RTL lines.
    @SuppressLint("ClickableViewAccessibility")
    private void touches(TextView view, List<Span> spans) {
        GestureDetector detector = new GestureDetector(view.getContext(), new GestureDetector.SimpleOnGestureListener() {
            private final RectF bounds = new RectF();
            private Span pressed;

            private Span at(MotionEvent e) {
                Layout layout = view.getLayout();
                if (layout == null) return null;
                float x = e.getX() - view.getTotalPaddingLeft() + view.getScrollX();
                float y = e.getY() - view.getTotalPaddingTop() + view.getScrollY();
                if (y < 0 || y >= layout.getHeight()) return null;
                int line = layout.getLineForVertical((int) y);
                int begin = layout.getLineStart(line), end = layout.getLineVisibleEnd(line);
                for (Span span : spans) {
                    if (span.start >= end) break;
                    int from = Math.max(begin, span.start), to = Math.min(end, span.end);
                    if (from < to && marker.boundsForLine(layout, from, to, line, bounds)
                            && bounds.contains(x, y)) return span;
                }
                return null;
            }

            @Override public boolean onDown(MotionEvent e) { pressed = at(e); return true; }
            @Override public boolean onSingleTapUp(MotionEvent e) {
                if (pressed != null && at(e) == pressed) select(pressed, view == arabic);
                return true;
            }
        });
        view.setOnTouchListener((v, e) -> {
            detector.onTouchEvent(e);
            return false; // Keep the native long-press copy menu and parent scrolling.
        });
    }
}
