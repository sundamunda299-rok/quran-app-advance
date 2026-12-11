package com.aaris.quran;

import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.os.CancellationSignal;
import android.os.OperationCanceledException;
import com.aaris.quran.core.*;
import java.io.File;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Source-pack paging parity and isolated host storage budgets; not phone performance claims. */
public final class HadithPairRuntimeChecks {
    private static void require(boolean value,String message){if(!value)throw new AssertionError(message);}
    private static List<String> ids(HadithStore.SearchPage page){
        List<String> out=new ArrayList<>();for(HadithStore.Hit hit:page.hits)out.add(hit.record.id);return out;
    }
    private static int total(SQLiteDatabase corpus,String query){
        HadithSearchPlan plan=HadithSearchPlan.exactTerms(HadithQuery.parse(query));
        try(Cursor c=corpus.rawQuery("SELECT count(*) FROM hadith h WHERE "+plan.where,plan.args.toArray(new String[0]))){
            require(c.moveToFirst(),"No independent pair count");return c.getInt(0);
        }
    }
    // The original single-query ordering is an independent differential oracle for the new
    // two-phase page. Projecting only IDs avoids loading source bodies in this test oracle.
    private static List<String> expected(SQLiteDatabase corpus,String query,int limit,int offset){
        HadithQuery intent=HadithQuery.parse(query);HadithSearchPlan plan=HadithSearchPlan.exactTerms(intent);
        List<String> terms=TextMatch.tokens(intent.text),args=new ArrayList<>(plan.args);
        args.add(" "+terms.get(0)+" "+terms.get(1)+" ");args.add(" "+terms.get(1)+" "+terms.get(0)+" ");
        args.add(" "+terms.get(0)+" ");args.add(" "+terms.get(1)+" ");
        args.add(""+Math.max(1,Math.min(200,limit)));args.add(""+Math.max(0,offset));
        String text="(' '||h.search_ar||' ')";
        String sql="SELECT h.id FROM hadith h WHERE "+plan.where+
            " ORDER BY CASE WHEN instr("+text+",?)>0 THEN 0 WHEN instr("+text+",?)>0 THEN 1 ELSE 2 END,"+
            "abs(instr("+text+",?)-instr("+text+",?)),"+
            "CASE h.collection_id WHEN 'bukhari' THEN 0 WHEN 'muslim' THEN 1 ELSE 2 END,"+
            "h.collection_id,CAST(h.record_number AS INTEGER),h.record_number,h.id LIMIT ? OFFSET ?";
        List<String> out=new ArrayList<>();
        try(Cursor c=corpus.rawQuery(sql,args.toArray(new String[0]))){while(c.moveToNext())out.add(c.getString(0));}
        return out;
    }
    private static void page(HadithStore store,SQLiteDatabase corpus,String query,int limit,int offset,int total){
        List<String> expected=expected(corpus,query,limit,offset);SQLiteDatabase.fullRecordsRead.set(0);
        HadithStore.SearchPage actual=store.searchPage(query,limit,offset);
        require(ids(actual).equals(expected),"ID-first paging changed source order/scope: "+query+" at "+offset);
        require(actual.total==total&&!actual.limited,"ID paging changed the exhaustive source count");
        require(new HashSet<>(ids(actual)).size()==actual.hits.size(),"ID lookup duplicated a record");
        require(actual.nextOffset==Math.max(0,offset)+expected.size(),"Source cursor did not advance exactly");
        require(SQLiteDatabase.fullRecordsRead.get()==expected.size()&&expected.size()<=200,
            "Page loaded source bodies outside its bounded result window");
    }
    static void verify(HadithStore store,SQLiteDatabase corpus){
        int cases=0;
        for(String query:Arrays.asList("حدثنا قال","قال حدثنا","Bukhari حدثنا قال","حَدَّثَنَا قَالَ","حدثنا' قال")){
            int total=total(corpus,query);require(total>50,"Pair fixture does not exercise multiple source pages");
            page(store,corpus,query,50,0,total);cases++;
            page(store,corpus,query,50,Math.max(0,total-50),total);cases++;
        }
        int total=total(corpus,"حدثنا قال");
        page(store,corpus,"حدثنا قال",50,150,total);cases++;
        page(store,corpus,"حدثنا قال",500,-3,total);cases++;
        page(store,corpus,"حدثنا قال",50,total+7,total);cases++;
        for(int phase:new int[]{2,3}){
            CancellationSignal signal=new CancellationSignal();AtomicInteger queries=new AtomicInteger();
            SQLiteDatabase.fullRecordsRead.set(0);
            SQLiteDatabase.queryObserver=(sql,received)->{
                require(received==signal,"A pair-page query lost its cancellation signal");
                if(queries.incrementAndGet()==phase)signal.cancel();
            };
            boolean canceled=false;
            try{store.searchPage("حدثنا قال",50,150,signal);}
            catch(OperationCanceledException expected){canceled=true;}
            finally{SQLiteDatabase.queryObserver=null;}
            require(canceled&&queries.get()==phase&&SQLiteDatabase.fullRecordsRead.get()==0,
                "Cancellation did not stop before the ID/payload phase "+phase);
        }
        require(store.searchPage("Bukhari 556",1,0).total==1,"Canceled page blocked the next source lookup");
        System.out.println("Pair ID-page parity: "+cases+" actual-source pages; cancellation at ID and payload reads: PASS");
    }
    /** Called after installation by the Python harness under a 32-MiB per-file write limit. */
    public static void main(String[] args)throws Exception{
        Context context=new Context(new File(args[0]),new File(args[1]));
        try(HadithStore store=HadithStore.openIfBundled(context)){
            require(store!=null,"Pinned Arabic Hadith pack is absent");
            int total=store.searchPage("حدثنا قال",1,0).total;
            require(total>50000,"Storage fixture no longer covers a very common pair");
            SQLiteDatabase.fullRecordsRead.set(0);
            HadithStore.SearchPage tail=store.searchPage("حدثنا قال",50,total-50);
            require(tail.total==total&&tail.hits.size()==50&&tail.nextOffset==total&&!tail.limited,
                "The final pair page was truncated under the host storage budget");
            require(SQLiteDatabase.fullRecordsRead.get()==50,"Budgeted tail loaded extra source bodies");
            System.out.println("Pair storage budget: final 50 / "+total+" source records under a 32-MiB temporary-file limit: PASS");
            for(String query:Arrays.asList("قال قال رسول","حدثنا قتيبة بن سعيد حدثنا")){
                int repeatedTotal=store.searchPage(query,1,0).total;require(repeatedTotal>50,"Repeated-word budget fixture lost its source pages");
                SQLiteDatabase.fullRecordsRead.set(0);HadithStore.SearchPage repeated=store.searchPage(query,50,repeatedTotal-50);
                require(repeated.total==repeatedTotal&&repeated.hits.size()==50&&repeated.nextOffset==repeatedTotal&&!repeated.limited,
                    "Repeated-word tail was truncated under the storage budget");
                require(SQLiteDatabase.fullRecordsRead.get()==50,"Repeated-word tail loaded extra full source bodies");
                System.out.println("Repeated-word storage budget: final 50 / "+repeatedTotal+" source records under 32 MiB: PASS");
            }
        }
    }
}
