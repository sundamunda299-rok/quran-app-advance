package com.aaris.quran;

import static org.junit.Assert.*;
import android.os.Looper;
import android.text.Layout;
import android.text.Spanned;
import android.text.style.BackgroundColorSpan;
import android.text.style.MetricAffectingSpan;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;
import com.aaris.quran.core.SourceText;
import com.aaris.quran.core.TextMatch;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.time.Duration;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.BooleanSupplier;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.Shadows;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;
import org.robolectric.annotation.GraphicsMode;
import org.robolectric.annotation.LooperMode;

/** Original-text excerpts and actual archived Hadith cards; no changed corpus or search ranking. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk=35,application=QuranApp.class,qualifiers="w412dp-h892dp-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public final class HadithSnippetTest {
    private static final String QUERY="الأعمال بالنيات";

    @Test public void lateMatnAndReorderedWordsUseTheSameOriginalCompactExcerpt(){
        String original="حَدَّثَنَا "+"رَاوٍ ".repeat(30)+"قَالَ 😀 إِنَّمَا الْأَعْمَالُ، بِالنِّيَّاتِ؛ وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى ثُمَّ خَاتِمَةٌ طَوِيلَةٌ";
        assertTrue("This reproduces the old short-record early-return bug",new SourceText(original).tokens.size()<65);
        String excerpt=SearchHighlights.snippet(original,QUERY);
        assertEquals("Word order must not change the selected source passage",excerpt,SearchHighlights.snippet(original,"بالنيات الأعمال"));
        assertTrue(excerpt.startsWith("… "));assertTrue(excerpt.contains("😀 إِنَّمَا الْأَعْمَالُ، بِالنِّيَّاتِ؛"));
        assertTrue("The excerpt is a verbatim source substring with separate omission markers",original.contains(core(excerpt)));
        assertTrue("Long sanad is outside the result preview",excerpt.indexOf("رَاوٍ")<0);
        CharSequence marked=SearchHighlights.marked(excerpt,QUERY,0xffdaf0dc);
        assertEquals("Paint does not rewrite even one source character",excerpt,marked.toString());
        assertTrue(marked instanceof Spanned);Spanned spans=(Spanned)marked;
        BackgroundColorSpan[] backgrounds=spans.getSpans(0,spans.length(),BackgroundColorSpan.class);
        assertEquals(2,backgrounds.length);Set<String> highlighted=new HashSet<>();
        for(BackgroundColorSpan span:backgrounds){
            int start=spans.getSpanStart(span),end=spans.getSpanEnd(span);
            assertFalse("No highlight starts on half a surrogate",Character.isLowSurrogate(marked.charAt(start)));
            highlighted.add(marked.subSequence(start,end).toString());
        }
        assertTrue(highlighted.contains("الْأَعْمَالُ"));assertTrue(highlighted.contains("بِالنِّيَّاتِ"));
        assertEquals("Highlighting cannot reflow Arabic",0,spans.getSpans(0,spans.length(),MetricAffectingSpan.class).length);
    }

    @Test public void excerptBoundariesKeepNegationAndUnmatchedQueriesDoNotInventHighlights(){
        for(String negative:new String[]{"لَا","وَلَا"}){
            String original="تَمْهِيدٌ "+negative+" يَدْخُلُ "+"شيء ".repeat(22)+"الْجَنَّةَ خَاتِمَةٌ";
            String excerpt=SearchHighlights.snippet(original,"يدخل الجنة");
            assertTrue("A full 24-word match window must retain adjacent negation",excerpt.contains(negative+" يَدْخُلُ"));
            assertTrue(original.contains(core(excerpt)));
        }
        String original="«😀 قَالَ رَاوٍ: "+"نَصٌّ مَحْفُوظٌ ".repeat(35)+"»";
        String fallback=SearchHighlights.snippet(original,"not-in-this-source");
        assertTrue("No literal match uses an honest opening excerpt",fallback.startsWith("«😀 قَالَ"));
        assertTrue(fallback.endsWith(" …"));assertTrue(original.startsWith(core(fallback)));
        CharSequence marked=SearchHighlights.marked(fallback,"not-in-this-source",0xffdaf0dc);
        assertEquals(fallback,marked.toString());
        assertFalse("No translated or fuzzy offset is invented",marked instanceof Spanned);
    }

    @Test public void archivedAbiDawudMatnIsVisibleAndCardStillOpensTheUnchangedFullHadith() throws Exception {
        QuranApp app=(QuranApp)RuntimeEnvironment.getApplication();AtomicBoolean ready=new AtomicBoolean();app.ready(()->ready.set(true));
        await(()->ready.get()&&!app.hadithLoading,90);
        assertNull(app.loadError);assertNotNull("Actual bundled Hadith pack loaded",app.hadith);
        HadithStore.Record record=app.hadith.record("H:abudawud:open-hadith-data-1515f6cba21e:0:1882");
        assertNotNull("The live-reported source record is present",record);
        String untouched=record.arabic;
        try(ActivityController<MainActivity> host=Robolectric.buildActivity(MainActivity.class)){
            host.create().start().resume().visible();pump(30);MainActivity activity=host.get();
            Class<?> metadata=Class.forName("com.aaris.quran.MainActivity$HadithCardMeta");
            Method card=MainActivity.class.getDeclaredMethod("hadithResultCard",LinearLayout.class,HadithStore.Record.class,metadata,String.class);
            card.setAccessible(true);LinearLayout lastCard=null;String selected=null;
            for(int pass=0;pass<2;pass++){
                RuntimeEnvironment.setFontScale(pass==0?1f:2f);
                LinearLayout parent=new LinearLayout(activity);parent.setOrientation(LinearLayout.VERTICAL);
                card.invoke(activity,parent,record,null,pass==0?QUERY:"بالنيات الأعمال");
                int width=Math.round(372*activity.getResources().getDisplayMetrics().density);
                parent.measure(View.MeasureSpec.makeMeasureSpec(width,View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(0,View.MeasureSpec.UNSPECIFIED));
                parent.layout(0,0,parent.getMeasuredWidth(),parent.getMeasuredHeight());
                ArabicText source=findArabic(parent);assertNotNull(source);assertNotNull(source.getLayout());
                if(selected==null)selected=source.getText().toString();else assertEquals(selected,source.getText().toString());
                assertTrue(selected.startsWith("… "));assertFalse("Sanad opening cannot hide the late matn",selected.startsWith("حَدَّثَنَا"));
                Spanned marked=(Spanned)source.getText();BackgroundColorSpan[] spans=marked.getSpans(0,marked.length(),BackgroundColorSpan.class);
                assertEquals(2,spans.length);Layout layout=source.getLayout();int firstLine=Integer.MAX_VALUE;
                for(BackgroundColorSpan span:spans){
                    int start=marked.getSpanStart(span),end=marked.getSpanEnd(span);
                    firstLine=Math.min(firstLine,layout.getLineForOffset(start));
                    int line=layout.getLineForOffset(end-1);
                    assertTrue("Selected matn cannot fall beyond a TextView line limit",line<source.getMaxLines());
                    assertEquals("The searched matn is not ellipsized",0,layout.getEllipsisCount(line));
                    assertTrue("Native layout allocates height for every highlighted word",layout.getLineBottom(line)<=source.getHeight()-source.getTotalPaddingTop()-source.getTotalPaddingBottom());
                    assertTrue(TextMatch.tokens(QUERY).contains(TextMatch.normalize(marked.subSequence(start,end).toString())));
                }
                assertTrue("Matching words appear near the beginning, also at 200% font scale",firstLine<4);
                assertNull("The bounded source excerpt needs no second truncation",source.getEllipsize());
                lastCard=(LinearLayout)source.getParent();
            }
            assertNotNull(lastCard);assertTrue(lastCard.performClick());
            await(()->{
                try{HadithStore.Record shown=(HadithStore.Record)field(activity,"voiceHadithRecord");return shown!=null&&shown.id.equals(record.id);}
                catch(Exception e){throw new AssertionError(e);}
            },30);pump(30);
            assertEquals("Opening a result shows the complete archived source",untouched,((TextView)field(activity,"hadithVoiceText")).getText().toString());
            assertEquals("Preview and paint never modify the database record",untouched,app.hadith.record(record.id).arabic);
        }
    }

    private static String core(String excerpt){int start=excerpt.startsWith("… ")?2:0,end=excerpt.endsWith(" …")?excerpt.length()-2:excerpt.length();return excerpt.substring(start,end);}
    private static ArabicText findArabic(View view){if(view instanceof ArabicText)return (ArabicText)view;if(view instanceof ViewGroup)for(int i=0;i<((ViewGroup)view).getChildCount();i++){ArabicText found=findArabic(((ViewGroup)view).getChildAt(i));if(found!=null)return found;}return null;}
    private static Object field(Object owner,String name)throws Exception{Field f=owner.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(owner);}
    private static void pump(long millis){Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(millis));}
    private static void await(BooleanSupplier done,int seconds)throws Exception{long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(seconds);while(!done.getAsBoolean()&&System.nanoTime()<until){pump(30);Thread.sleep(10);}assertTrue("Background source operation completed",done.getAsBoolean());}
}
