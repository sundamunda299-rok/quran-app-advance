package com.aaris.quran;

import static org.junit.Assert.*;
import android.os.Looper;
import android.view.View;
import android.view.ViewGroup;
import android.view.inputmethod.EditorInfo;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.TextView;
import com.aaris.quran.core.Ayah;
import com.aaris.quran.core.QuranReference;
import com.aaris.quran.core.ReadingPosition;
import com.aaris.quran.core.SearchEngine;
import com.aaris.quran.core.TextMatch;
import com.aaris.quran.core.UnifiedQuery;
import java.lang.management.ManagementFactory;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.After;
import org.junit.Before;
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

/**
 * Optional real-Activity/source-corpus endurance check. The default performs one short matrix.
 * Set -Daaris.search.soak.seconds=N explicitly for a longer, continuously exercised wall-time run.
 * Its native host timings and memory telemetry are diagnostics, never phone/microphone claims.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk=35,application=QuranApp.class,qualifiers="w412dp-h892dp-mdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public final class SearchSoakTest {
    private static final int MATRIX_SIZE=30;
    private static final long MAX_SECONDS=4*60*60;
    private static final long MIB=1024L*1024L;
    private QuranApp app;
    private ActivityController<MainActivity> host;
    private MainActivity activity;
    private String intentionsId,intentionsArabic,brotherId,brotherArabic;
    private final List<Long> recentLatencies=new ArrayList<>();
    private final Map<String,String> hadithSources=new LinkedHashMap<>();
    private Set<String> distantIds,intentionIds;
    private long started,telemetryAt,heapAt,heapBaseline,searches,clears,cancellations,roundTrips,maxLatency;
    private int checks,matrices;

    @Before public void ready()throws Exception {
        app=(QuranApp)RuntimeEnvironment.getApplication();
        AtomicBoolean ready=new AtomicBoolean();app.ready(()->ready.set(true));
        await(()->ready.get()&&!app.hadithLoading,90,"Source stores became ready");
        assertNull(app.loadError);assertNotNull(app.hadithLoadError,app.hadith);
        app.quranSearchWorker.submit(()->app.searchIndex()).get(90,TimeUnit.SECONDS);
        HadithStore.Record intentions=app.searchWorker.submit(()->app.hadith.searchPage("Bukhari 1",1,0).hits.get(0).record).get(30,TimeUnit.SECONDS);
        intentionsId=intentions.id;intentionsArabic=intentions.arabic;
        // This installed edition numbers the brother/self/love narration 12; do not
        // substitute a familiar coordinate from another edition's numbering scheme.
        HadithStore.Record brother=app.searchWorker.submit(()->app.hadith.searchPage("Bukhari 12",1,0).hits.get(0).record).get(30,TimeUnit.SECONDS);
        assertEquals("bukhari",brother.collectionId);assertEquals("12",brother.number);
        brotherId=brother.id;brotherArabic=brother.arabic;
        host=Robolectric.buildActivity(MainActivity.class);host.create().start().resume().visible();
        advance(30);activity=host.get();openSearch();
    }

    @After public void closeFixture()throws Exception {
        if(host!=null){host.close();host=null;}
        if(app==null)return;
        // Production owns these for the application lifetime; this test owns that whole lifetime.
        app.main.removeCallbacksAndMessages(null);
        List<ExecutorService> workers=new ArrayList<>();
        for(Field field:QuranApp.class.getDeclaredFields())if(ExecutorService.class.isAssignableFrom(field.getType())){
            field.setAccessible(true);ExecutorService worker=(ExecutorService)field.get(app);
            if(worker!=null){workers.add(worker);worker.shutdownNow();}
        }
        for(ExecutorService worker:workers)assertTrue("A test-owned worker stopped",worker.awaitTermination(15,TimeUnit.SECONDS));
        if(app.audio!=null)app.audio.close();
        if(app.hadith!=null)app.hadith.close();
        if(app.translations!=null)app.translations.close();
        if(app.content!=null)app.content.close();
        if(app.learning!=null)app.learning.close();
        app.search=null;
        // These are only this isolated Robolectric application's source-pack copies.
        try(java.util.stream.Stream<Path> paths=Files.walk(app.getFilesDir().toPath())){
            for(Path path:(Iterable<Path>)paths.sorted(java.util.Comparator.reverseOrder())::iterator)Files.deleteIfExists(path);
        }
    }

    @Test public void sustainedSearchEditingKeepsCurrentSourcesAndBoundedState()throws Exception {
        long seconds=Long.parseLong(System.getProperty("aaris.search.soak.seconds","0"));
        assertTrue("Soak duration must be from0 to14400seconds",seconds>=0&&seconds<=MAX_SECONDS);
        started=System.nanoTime();telemetryAt=started;heapAt=started;
        long requested=TimeUnit.SECONDS.toNanos(seconds);
        System.out.printf(Locale.ROOT,"SEARCH_SOAK start utc=%s requested_seconds=%d mode=%s%n",
            Instant.now(),seconds,seconds==0?"single-matrix":"paced-wall-time");
        do{
            for(int step=0;step<MATRIX_SIZE;step++){
                exercise(step);checks++;
                invariantCurrentUi();
                if(System.nanoTime()-telemetryAt>=TimeUnit.SECONDS.toNanos(30))telemetry(false);
            }
            matrices++;
            if(heapBaseline==0)measureRetainedHeap(true);
            else if(System.nanoTime()-heapAt>=TimeUnit.MINUTES.toNanos(5))measureRetainedHeap(false);
        }while(System.nanoTime()-started<requested);
        clear();awaitWorkerDrain();invariantCurrentUi();measureRetainedHeap(false);telemetry(true);
        assertTrue("The full query/scope/cancellation/reader matrix ran",matrices>0&&checks>=MATRIX_SIZE);
        assertTrue("Every matrix exercised late-result cancellation",cancellations>=3L*matrices);
        assertTrue("Every matrix exercised a real reader return",roundTrips>=matrices);
        assertTrue("Long runs measure real elapsed time",System.nanoTime()-started>=requested);
    }

    private void exercise(int step)throws Exception {
        switch(step){
            case 0: search(UnifiedQuery.ALL,"25, 32","Q:25:32",false);exactQuran("Q:25:32");break;
            case 1: search(UnifiedQuery.ALL,"मुझे नमाज और सब्र वाली आयत दिखाओ","Q:2:45",false);assertTrue(hadithHits().isEmpty());break;
            case 2: search(UnifiedQuery.QURAN,"सब्र नमाज के बारे में आयत दिखाओ","Q:2:45",false);break;
            case 3: search(UnifiedQuery.QURAN,"تداينتم عليم","Q:2:282",false);distantIds=quranIds();break;
            case 4: search(UnifiedQuery.QURAN,"عليم تداينتم","Q:2:282",false);assertEquals("Distant word order preserves visible source recall",distantIds,quranIds());break;
            case 5: search(UnifiedQuery.ALL,"قل هو الله احد","Q:112:1",false);break;
            case 6: search(UnifiedQuery.HADITH,"Bukhari 1",intentionsId,false);assertEquals(1,hadithHits().size());break;
            case 7: search(UnifiedQuery.HADITH,"अमल नीयत",intentionsId,false);intentionIds=hadithIds();break;
            case 8: search(UnifiedQuery.HADITH,"नीयत अमल",intentionsId,false);assertEquals("Topic word order preserves visible source recall",intentionIds,hadithIds());staleSelection();break;
            case 9: search(UnifiedQuery.QURAN,"आकाश पक्षी अल्लाह","Q:16:79",false);break;
            case 10: search(UnifiedQuery.ALL,"मुझे स्मार्टफोन ब्लूटूथ वाली आयत दिखाओ",null,true);break;
            case 11: search(UnifiedQuery.ALL,"सूरह पच्चीस आयत बत्तीस","Q:25:32",false);exactQuran("Q:25:32");break;
            case 12: rotatingReference();break;
            case 13: invalidReference();break;
            case 14: search(UnifiedQuery.HADITH,"अमल नियत नहीं",null,true);break;
            case 15: search(UnifiedQuery.QURAN,"ولا تقتلوا أنفسكم","Q:4:29",false);assertFalse(quranIds().contains("Q:2:54"));assertFalse(quranIds().contains("Q:4:66"));break;
            case 16: cancelAndClear();break;
            case 17: readerRoundTrip();break;
            case 18: search(UnifiedQuery.QURAN,"show mercy","Q:23:118",false);break;
            case 19: search(UnifiedQuery.QURAN,"tell them that the water","Q:54:28",false);break;
            case 20: search(UnifiedQuery.QURAN,"أرني كيف تحيي الموتى","Q:2:260",false);break;
            case 21: search(UnifiedQuery.QURAN,"الجاهلين أعرض عن","Q:7:199",false);break;
            case 22: search(UnifiedQuery.ALL,"अमल और नीयत की हदीस दिखाओ",intentionsId,false);assertTrue(quranHits().isEmpty());break;
            case 23: search(UnifiedQuery.QURAN,"don't kill yourselves","Q:4:29",false);assertFalse(quranIds().contains("Q:2:54"));break;
            case 24: search(UnifiedQuery.QURAN,"ना अपने आपको क़त्ल करो","Q:4:29",false);assertFalse(quranIds().contains("Q:2:54"));break;
            case 25: search(UnifiedQuery.ALL,"surah Al-Baqara ayah 255","Q:2:255",false);exactQuran("Q:2:255");break;
            case 26: rememberedHadith(UnifiedQuery.ALL,"मुझे वह हदीस दिखाओ जिसमें अमल नीयत पर निर्भर है",intentionsId);break;
            case 27: rememberedHadith(UnifiedQuery.HADITH,"amal niyat ke hisab se hota hai",intentionsId);break;
            case 28: rememberedHadith(UnifiedQuery.HADITH,"अपने भाई के लिए वही चाहो जो अपने लिए चाहते हो",brotherId);break;
            case 29: rememberedHadith(UnifiedQuery.HADITH,"भाई खुद चाहो अपने लिए",brotherId);break;
            default:throw new AssertionError("Unknown scenario");
        }
    }

    private void search(int scope,String value,String expected,boolean absent)throws Exception {
        scope(scope);EditText query=query();int before=generation();
        long start=System.nanoTime();type(query,value);
        assertTrue("Editing owns a new generation",generation()>before);
        int owner=generation();
        await(()->settled(value,scope),30,"Search settled: "+value);
        assertEquals("A completion never changes query ownership",owner,generation());
        assertEquals("The user's original text stays in the editor",value,query.getText().toString());
        assertEquals("The rendered snapshot owns the current generation",owner,field(activity,"renderedSearchGeneration"));
        assertEquals("The rendered snapshot owns the selected scope",scope,field(activity,"renderedSearchScope"));
        assertFalse("A successful result has no stale Retry action",((TextView)field(activity,"searchStatus")).isClickable());
        if(expected!=null)assertTrue("Expected canonical source for "+value+": "+expected,
            expected.startsWith("Q:")?quranIds().contains(expected):hadithIds().contains(expected));
        if(absent){assertTrue("Unsupported Quran wording yields no source",quranHits().isEmpty());assertTrue("Unsupported Hadith wording yields no source",hadithHits().isEmpty());}
        if(scope==UnifiedQuery.QURAN)assertTrue("Quran scope excludes Hadith cards",hadithHits().isEmpty());
        if(scope==UnifiedQuery.HADITH)assertTrue("Hadith scope excludes Quran cards",quranHits().isEmpty());
        long elapsed=System.nanoTime()-start;searches++;maxLatency=Math.max(maxLatency,elapsed);
        recentLatencies.add(elapsed);if(recentLatencies.size()>256)recentLatencies.remove(0);
        invariantSources();
        // A brief real reading interval checks that delayed completions cannot replace this snapshot.
        advance(120);
        assertEquals(value,field(activity,"renderedSearchQuery"));assertEquals(owner,generation());
    }

    private void type(EditText query,String value)throws Exception {
        // Include intermediate edits both before and after the120ms debounce, using real wall time.
        int first=Math.max(1,value.length()/3),second=Math.max(first,value.length()*2/3);
        query.setText(value.substring(0,first));advance(70);
        query.append(value.substring(first,second));advance(150);
        query.append(value.substring(second));advance(30);
    }

    private void rotatingReference()throws Exception {
        int surah=1+(matrices*37)%114,ayah=1+(matrices*13)%QuranReference.ayahCount(surah);
        String plain=surah+", "+ayah;
        StringBuilder input=new StringBuilder();
        char zero=matrices%2==0?'०':'٠';
        for(int i=0;i<plain.length();i++){char ch=plain.charAt(i);input.append(ch>='0'&&ch<='9'?(char)(zero+ch-'0'):ch);}
        if(matrices%3==2){
            ContentStore.Surah meta=app.content.surah(surah);
            input=new StringBuilder("surah "+(matrices%2==0?meta.name:meta.arabic)+" ayah "+ayah);
        }
        String id="Q:"+surah+":"+ayah;search(UnifiedQuery.ALL,input.toString(),id,false);exactQuran(id);
    }

    private void invalidReference()throws Exception {
        scope(UnifiedQuery.ALL);query().setText(matrices%2==0?"25, 999":"25,");advance(180);
        query().onEditorAction(EditorInfo.IME_ACTION_SEARCH);advance(50);
        assertTrue("An invalid reference cannot navigate to a clamped ayah",(Boolean)field(activity,"searching"));
        assertTrue(quranHits().isEmpty());assertTrue(hadithHits().isEmpty());assertFalse(busy());
        assertFalse("An invalid reference cannot claim a current result snapshot",current());
        assertFalse("An invalid reference offers correction instead of a failing retry",((TextView)field(activity,"searchStatus")).isClickable());
    }

    private void staleSelection()throws Exception {
        CheckBox previous=findCheckbox((View)field(activity,"root"));assertNotNull(previous);
        previous.setChecked(true);assertFalse(((Set<?>)field(activity,"selectedHadith")).isEmpty());
        query().setText("Bukhari 2");
        assertTrue("A different query clears the prior Hadith selection",((Set<?>)field(activity,"selectedHadith")).isEmpty());
        previous.setChecked(false);previous.setChecked(true);
        assertTrue("A retained old checkbox cannot select into a new query",((Set<?>)field(activity,"selectedHadith")).isEmpty());
        assertFalse(previous.isChecked());
        clear();
    }

    private void cancelAndClear()throws Exception {
        scope(UnifiedQuery.QURAN);
        try(WorkerBlock blocked=new WorkerBlock(app.quranSearchWorker)){
            for(String value:new String[]{"الصبر الصلاة","أعمال نيات","السماء الطير"}){
                Future<?> previous=(Future<?>)field(activity,"quranSearchTask");
                query().setText(value);
                await(()->field(activity,"quranSearchTask")!=previous&&field(activity,"searchCancellation")!=null,
                    5,"A newer full-text job entered the controlled queue");
                Future<?> pending=(Future<?>)field(activity,"quranSearchTask");assertNotNull(pending);
                assertFalse("The controlled queue still owns the unfinished job",pending.isDone());
                query().setText(value+" ");
                assertTrue("An obsolete queued full-text job is canceled",pending.isCancelled());cancellations++;
                assertFalse("Canceled results cannot claim the current query",current());
            }
            search(UnifiedQuery.QURAN,"25, 32","Q:25:32",false);exactQuran("Q:25:32");
            clear();blocked.release();
        }
        awaitWorkerDrain();advance(100);
        assertEquals("",query().getText().toString());assertTrue(quranHits().isEmpty());assertTrue(hadithHits().isEmpty());assertFalse(busy());
    }

    private void readerRoundTrip()throws Exception {
        search(UnifiedQuery.ALL,"25, 32","Q:25:32",false);
        EditText old=query();View submit=findDescription((View)field(activity,"root"),"Search now");assertNotNull(submit);
        assertTrue(submit.performClick());advance(80);
        assertFalse("Submit opens the actual reader",(Boolean)field(activity,"searching"));
        assertEquals("Q:25:32",((ReadingPosition)field(activity,"readingPosition")).anchorId);
        openSearch();await(()->settled("25, 32",UnifiedQuery.ALL),30,"Returning to search restores its reference");
        old.onEditorAction(EditorInfo.IME_ACTION_SEARCH);advance(30);
        assertTrue("A detached editor cannot navigate over the returned search",(Boolean)field(activity,"searching"));
        roundTrips++;
    }

    private void clear()throws Exception {
        View clear=findDescription((View)field(activity,"root"),"Clear search");assertNotNull(clear);
        assertTrue(clear.performClick());advance(30);clears++;
        assertEquals("",query().getText().toString());assertTrue((Boolean)field(activity,"searching"));
        assertTrue(quranHits().isEmpty());assertTrue(hadithHits().isEmpty());assertFalse(busy());assertFalse(current());
    }

    private void scope(int scope)throws Exception {
        if((Integer)field(activity,"searchScope")==scope)return;
        String name=new String[]{"All","Quran","Hadith"}[scope];
        View chip=findDescription((View)field(activity,"root"),name);assertNotNull("Scope control "+name,chip);
        assertTrue(chip.performClick());assertEquals(scope,field(activity,"searchScope"));
    }

    private void exactQuran(String id)throws Exception {
        assertEquals("A numeric reference resolves exactly one ayah",1,quranHits().size());
        assertTrue(hadithHits().isEmpty());assertTrue(quranHits().get(0).reference);assertEquals(id,quranHits().get(0).ayah.id);
    }

    private void rememberedHadith(int scope,String query,String id)throws Exception {
        search(scope,query,id,false);
        for(HadithStore.Hit hit:hadithHits())if(hit.record.id.equals(id)){
            assertTrue("Remembered Hindi/Hinglish wording remains a related topic",hit.topic);
            assertFalse("A topic cannot claim an exact reference",hit.reference);
            assertFalse("A remembered topic cannot claim an original source quotation",hit.match.phrase);
            assertFalse("Topic retrieval is not a verified source spacing repair",hit.match.verifiedSpacing);
            return;
        }
        fail("Expected installed Hadith source: "+id);
    }

    private void invariantSources()throws Exception {
        Set<String> ids=new HashSet<>();
        for(SearchEngine.Result hit:quranHits()){
            assertTrue("A Quran result is displayed only once",ids.add(hit.ayah.id));
            Ayah source=app.content.ayah(hit.ayah.id);assertNotNull(source);
            assertEquals("Retrieval never rewrites the canonical Quran",source.arabic,hit.ayah.arabic);
        }
        for(HadithStore.Hit hit:hadithHits()){
            assertTrue("A Hadith result is displayed only once",ids.add(hit.record.id));
            if(hadithSources.size()<512||hadithSources.containsKey(hit.record.id)){
                String prior=hadithSources.putIfAbsent(hit.record.id,hit.record.arabic);
                if(prior!=null)assertEquals("Repeated retrieval preserves original Hadith text",prior,hit.record.arabic);
            }
            if(hit.record.id.equals(intentionsId))assertEquals(intentionsArabic,hit.record.arabic);
            if(hit.record.id.equals(brotherId))assertEquals("The installed brother/self/love source remains verbatim",brotherArabic,hit.record.arabic);
            if(hit.topic){
                assertFalse(hit.reference);assertFalse(hit.match.phrase);assertFalse(hit.match.verifiedSpacing);
                assertFalse(hit.evidenceQuery.isEmpty());
                assertTrue("Every highlighted topic anchor exists in its source",
                    new HashSet<>(TextMatch.tokens(hit.record.arabic)).containsAll(TextMatch.tokens(hit.evidenceQuery)));
            }
        }
        assertTrue("Initial search snapshots stay within the visible page bound",ids.size()<=50);
    }

    private void invariantCurrentUi()throws Exception {
        assertTrue((Boolean)field(activity,"searching"));assertSame(query(),field(activity,"searchField"));
        assertFalse("The completed scenario leaves no endless spinner",busy());
        if(!quranHits().isEmpty()||!hadithHits().isEmpty())assertTrue("Visible result identity belongs to the editor",current());
    }

    private void awaitWorkerDrain()throws Exception {
        Future<?> a=app.searchWorker.submit(()->{}),b=app.quranSearchWorker.submit(()->{}),c=app.searchDetailsWorker.submit(()->{});
        await(()->a.isDone()&&b.isDone()&&c.isDone(),30,"Canceled worker queues drained");
        a.get();b.get();c.get();
    }

    private void measureRetainedHeap(boolean initial)throws Exception {
        awaitWorkerDrain();System.gc();advance(40);
        long used=usedHeap(),maximum=Runtime.getRuntime().maxMemory();
        if(initial)heapBaseline=used;
        assertTrue("Retained heap stays below90% of the configured limit",used<maximum*9/10);
        assertTrue("Repeated searches do not retain an unbounded sequence of prior screens",
            used<=heapBaseline+Math.max(128*MIB,maximum/2));
        heapAt=System.nanoTime();
    }

    private void telemetry(boolean done)throws Exception {
        List<Long> sorted=new ArrayList<>(recentLatencies);Collections.sort(sorted);
        long p50=sorted.isEmpty()?0:sorted.get(sorted.size()/2),p95=sorted.isEmpty()?0:sorted.get(Math.max(0,(int)Math.ceil(sorted.size()*.95)-1));
        System.out.printf(Locale.ROOT,
            "SEARCH_SOAK %s utc=%s elapsed_s=%.1f matrices=%d scenarios=%d searches=%d canceled=%d clears=%d reader_roundtrips=%d recent_n=%d p50_ms=%.1f p95_ms=%.1f max_ms=%.1f heap_mib=%.1f max_heap_mib=%.1f baseline_retained_mib=%.1f rss_kib=%d threads=%d generation=%d%n",
            done?"PASS":"progress",Instant.now(),(System.nanoTime()-started)/1e9,matrices,checks,searches,cancellations,clears,roundTrips,
            sorted.size(),p50/1e6,p95/1e6,maxLatency/1e6,usedHeap()/(double)MIB,Runtime.getRuntime().maxMemory()/(double)MIB,
            heapBaseline/(double)MIB,residentKiB(),ManagementFactory.getThreadMXBean().getThreadCount(),generation());
        System.out.flush();telemetryAt=System.nanoTime();
    }

    private static long usedHeap(){Runtime runtime=Runtime.getRuntime();return runtime.totalMemory()-runtime.freeMemory();}
    private static long residentKiB(){
        try{for(String line:Files.readAllLines(Path.of("/proc/self/status")))if(line.startsWith("VmRSS:"))return Long.parseLong(line.replaceAll("[^0-9]",""));}
        catch(Exception ignored){}return -1;
    }
    private void openSearch()throws Exception{invoke(activity,"searchScreen");advance(30);}
    private EditText query()throws Exception{return (EditText)field(activity,"searchField");}
    private int generation()throws Exception{return ((AtomicInteger)field(activity,"searchGeneration")).get();}
    private boolean busy()throws Exception{View spinner=(View)field(activity,"searchProgress");return spinner!=null&&spinner.getVisibility()==View.VISIBLE;}
    private boolean current()throws Exception{return (Boolean)invoke(activity,"currentSearchResults");}
    private boolean settled(String query,int scope)throws Exception {
        return !busy()&&current()&&query.equals(field(activity,"renderedSearchQuery"))
            &&scope==(Integer)field(activity,"renderedSearchScope");
    }
    @SuppressWarnings("unchecked") private List<SearchEngine.Result> quranHits()throws Exception{return (List<SearchEngine.Result>)field(activity,"quranHits");}
    @SuppressWarnings("unchecked") private List<HadithStore.Hit> hadithHits()throws Exception{return (List<HadithStore.Hit>)field(activity,"hadithHits");}
    private Set<String> quranIds()throws Exception{Set<String> ids=new HashSet<>();for(SearchEngine.Result result:quranHits())ids.add(result.ayah.id);return ids;}
    private Set<String> hadithIds()throws Exception{Set<String> ids=new HashSet<>();for(HadithStore.Hit result:hadithHits())ids.add(result.record.id);return ids;}
    private interface Condition {boolean ready()throws Exception;}
    private static void await(Condition condition,int seconds,String message)throws Exception {
        long until=System.nanoTime()+TimeUnit.SECONDS.toNanos(seconds);
        while(!condition.ready()&&System.nanoTime()<until)advance(10);
        assertTrue(message,condition.ready());
    }
    /** Advance the paused Android main queue in real-time increments, never hours of virtual time. */
    private static void advance(long millis)throws Exception {
        long until=System.nanoTime()+TimeUnit.MILLISECONDS.toNanos(millis);
        do{
            long tick=Math.max(1,Math.min(10,TimeUnit.NANOSECONDS.toMillis(Math.max(0,until-System.nanoTime()))));
            long start=System.nanoTime();Shadows.shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(tick));
            long remaining=TimeUnit.MILLISECONDS.toNanos(tick)-(System.nanoTime()-start);
            if(remaining>0)TimeUnit.NANOSECONDS.sleep(remaining);
        }while(System.nanoTime()<until);
    }
    private static final class WorkerBlock implements AutoCloseable {
        private final CountDownLatch exit=new CountDownLatch(1);private final Future<?> future;
        WorkerBlock(ExecutorService worker)throws Exception {
            CountDownLatch entered=new CountDownLatch(1);
            future=worker.submit(()->{entered.countDown();try{exit.await(45,TimeUnit.SECONDS);}catch(InterruptedException e){Thread.currentThread().interrupt();}});
            assertTrue("The controlled worker barrier started",entered.await(30,TimeUnit.SECONDS));
        }
        void release(){exit.countDown();}
        @Override public void close()throws Exception{release();future.get(10,TimeUnit.SECONDS);}
    }
    private static CheckBox findCheckbox(View view){
        if(view instanceof CheckBox&&"Select for PDF".contentEquals(((CheckBox)view).getText()))return (CheckBox)view;
        if(view instanceof ViewGroup)for(int i=0;i<((ViewGroup)view).getChildCount();i++){CheckBox found=findCheckbox(((ViewGroup)view).getChildAt(i));if(found!=null)return found;}
        return null;
    }
    private static View findDescription(View view,String description){
        if(description.contentEquals(view.getContentDescription()==null?"":view.getContentDescription()))return view;
        if(view instanceof ViewGroup)for(int i=0;i<((ViewGroup)view).getChildCount();i++){View found=findDescription(((ViewGroup)view).getChildAt(i),description);if(found!=null)return found;}
        return null;
    }
    private static Object field(Object owner,String name)throws Exception{Field field=owner.getClass().getDeclaredField(name);field.setAccessible(true);return field.get(owner);}
    private static Object invoke(Object owner,String name)throws Exception{Method method=owner.getClass().getDeclaredMethod(name);method.setAccessible(true);return method.invoke(owner);}
}
