package com.aaris.quran;

import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.os.CancellationSignal;
import android.os.OperationCanceledException;
import com.aaris.quran.core.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.lang.reflect.Method;

/** Real source membership, late pages and conservative topic evidence; no device timing claim. */
public final class HadithAdvancedRuntimeChecks {
    private static void require(boolean value,String message){if(!value)throw new AssertionError(message);}
    /** Independent relational-set oracle: no production candidate plan or fuzzy limit. */
    static Set<String> literalIds(SQLiteDatabase corpus,String raw){
        HadithQuery intent=HadithQuery.parse(raw);List<String> terms=TextMatch.tokens(intent.text);
        Map<String,Integer> required=new HashMap<>();for(String term:terms)required.merge(term,1,Integer::sum);
        boolean repeated=required.size()!=terms.size();
        List<String> subqueries=new ArrayList<>(),args=new ArrayList<>();
        for(String term:terms){subqueries.add("SELECT hadith_rowid FROM search_token WHERE token=?");args.add(term);}
        String where="h.rowid IN ("+String.join(" INTERSECT ",subqueries)+")"+intent.scopeSql();intent.addScopeArgs(args);
        Set<String> ids=new HashSet<>();
        try(Cursor c=corpus.rawQuery("SELECT h.id"+(repeated?",h.arabic":"")+" FROM hadith h WHERE "+where,args.toArray(new String[0]))){
            while(c.moveToNext()){
                if(repeated){
                    // The oracle reads original Arabic and counts tokens in Java. Production
                    // uses normalized FTS boundaries in SQL, never this full source scan.
                    Map<String,Integer> source=new HashMap<>();for(String word:TextMatch.tokens(c.getString(1)))source.merge(word,1,Integer::sum);
                    boolean enough=true;for(Map.Entry<String,Integer> need:required.entrySet())
                        if(source.getOrDefault(need.getKey(),0)<need.getValue()){enough=false;break;}
                    if(!enough)continue;
                }
                ids.add(c.getString(0));
            }
        }
        return ids;
    }
    private static Set<String> page(HadithStore store,String query,Set<String> expected,int offset){
        SQLiteDatabase.fullRecordsRead.set(0);HadithStore.SearchPage page=store.searchPage(query,50,offset);
        int wanted=Math.min(50,Math.max(0,expected.size()-offset));
        require(page.total==expected.size()&&!page.limited,"Literal memory lost exhaustive membership: "+query);
        require(page.hits.size()==wanted&&page.nextOffset==offset+wanted,"Literal source cursor did not reach its requested page");
        require(SQLiteDatabase.fullRecordsRead.get()==wanted,"Literal page materialized bodies beyond its visible window");
        List<String> terms=TextMatch.tokens(HadithQuery.parse(query).text);Set<String> seen=new HashSet<>();
        for(HadithStore.Hit hit:page.hits){
            require(expected.contains(hit.record.id)&&seen.add(hit.record.id),"Literal page returned an unsupported/duplicate source identity");
            require(hit.match.exact==terms.size()&&hit.match.matched==terms.size()&&!hit.topic&&!hit.reference,
                "A full literal page became repaired/topic/reference evidence");
            require(TextMatch.tokens(hit.record.arabic).containsAll(terms),"Indexed words did not exist in the original Arabic record");
        }
        return seen;
    }
    static void verifyLiteral(HadithStore store,SQLiteDatabase corpus){
        int cases=0;
        for(String query:Arrays.asList("قال حدثنا رسول","رسول حدثنا قال","حدثنا قال الله","Bukhari رسول حدثنا قال")){
            Set<String> expected=literalIds(corpus,query);
            require(expected.size()>HadithSearchPlan.CANDIDATE_LIMIT,"Full-coverage fixture no longer exceeds fuzzy recall budget");
            Set<String> first=page(store,query,expected,0);cases++;
            Set<String> next=page(store,query,expected,50);cases++;
            require(Collections.disjoint(first,next),"Literal pagination repeated first-page source records");
            page(store,query,expected,expected.size()-50);cases++;
            page(store,query,expected,expected.size()+7);cases++;
        }
        Set<String> ordinary=literalIds(corpus,"الاعمال بالنيات انما");
        require(ordinary.size()>1&&ordinary.size()<50,"Sparse canonical source fixture changed");
        require(page(store,"الاعمال بالنيات انما",ordinary,0).equals(ordinary),"Skipped/reordered words missed a source in another collection");
        require(page(store,"انما بالنيات الاعمال",ordinary,0).equals(ordinary),"Changing three word positions changed source membership");
        for(String query:Arrays.asList("قال قال رسول","Bukhari قال قال","الاعمال بالنيات قال قال")){
            Set<String> expected=literalIds(corpus,query);require(!expected.isEmpty(),"Repeated-word fixture has no witnessed source");
            Set<String> first=page(store,query,expected,0);cases++;
            if(expected.size()<=50)require(first.equals(expected),"Repeated-word recall omitted an actual source identity");
            else {page(store,query,expected,expected.size()-50);cases++;}
        }
        HadithStore.Record intentions=store.searchPage("Bukhari 1",1,0).hits.get(0).record;
        require(store.searchPage("Bukhari هاجر الحميدي الاعمال",50,0).hits.stream().anyMatch(hit->hit.record.id.equals(intentions.id)),
            "Far-apart source anchors across a narration were lost");
        require(store.searchPage("Bukhari ولا الاعمال بالنيات",200,0).hits.stream().noneMatch(hit->hit.record.id.equals(intentions.id)),
            "Exhaustive recall discarded a negative particle");
        for(String canceledQuery:Arrays.asList("رسول حدثنا قال","قال قال رسول"))for(int phase:new int[]{2,3}){
            CancellationSignal signal=new CancellationSignal();AtomicInteger queries=new AtomicInteger();
            SQLiteDatabase.fullRecordsRead.set(0);
            SQLiteDatabase.queryObserver=(sql,received)->{
                require(received==signal,"Literal-page query lost cancellation");
                if(queries.incrementAndGet()==phase)signal.cancel();
            };
            boolean canceled=false;
            try{store.searchPage(canceledQuery,50,150,signal);}catch(OperationCanceledException expected){canceled=true;}
            finally{SQLiteDatabase.queryObserver=null;}
            require(canceled&&queries.get()==phase&&SQLiteDatabase.fullRecordsRead.get()==0,
                "Literal cancellation ran into source bodies at phase "+phase);
        }
        require(store.searchPage("Bukhari 1",1,0).hits.size()==1,"Canceled literal search blocked the next source lookup");
        System.out.println("Multiword Hadith recall: "+cases+" exhaustive indexed pages, all source bodies bounded; reordered, distant and canceled cases: PASS");
    }
    static void verifyTopics(HadithStore store){
        HadithTopicQuery.Plan repeated=HadithTopicQuery.plan("prayer namaz");
        require(repeated.eligible&&repeated.groups.size()==1,"One repeated subject became independent topic evidence");
        require(!HadithTopicQuery.plan("الاعمال بالنيات").eligible,"Arabic literal search was converted to topic suggestions");
        for(String query:Arrays.asList("actions intentions not","अमल नियत नहीं","actions intentions 2","actions unicorn","prophet","nabi"))
            require(!HadithTopicQuery.plan(query).eligible,"Unsupported/negated/quantified topic query was silently simplified: "+query);
        for(String query:Arrays.asList("सब्र","नमाज़","fasting","नीयत")){
            HadithTopicQuery.Plan single=HadithTopicQuery.plan(query);require(single.eligible&&single.groups.size()==1,"A substantive single subject was rejected: "+query);
            SQLiteDatabase.fullRecordsRead.set(0);HadithStore.SearchPage page=store.searchPage(query,20,0);
            require(!page.hits.isEmpty()&&SQLiteDatabase.fullRecordsRead.get()<=20,"Single-topic source paging is absent or unbounded");
            require(page.hits.stream().allMatch(hit->hit.topic&&hit.match.total==1&&!hit.match.phrase&&!hit.match.verifiedSpacing),
                "A single-topic hint was presented as an exact original quotation");
        }
        HadithTopicQuery.Plan parents=HadithTopicQuery.plan("माता पिता भलाई");
        require(parents.eligible&&parents.groups.size()==2,"A curated parents phrase was split into two source assertions");
        HadithStore.Record intentions=store.searchPage("Bukhari 1",1,0).hits.get(0).record;
        int cases=0;
        for(String query:Arrays.asList("actions intentions","intentions actions","अमल नीयत","नीयत अमल",
                "amal niyat","Bukhari कर्म नियत","find hadith about actions intentions","अमल और नीयत की हदीस दिखाओ")){
            SQLiteDatabase.fullRecordsRead.set(0);HadithStore.SearchPage page=store.searchPage(query,50,0);
            HadithStore.Hit target=page.hits.stream().filter(hit->hit.record.id.equals(intentions.id)).findFirst().orElse(null);
            require(target!=null,"Curated topic anchors lost their actual Arabic source: "+query);
            require(page.query.equals(query)&&target.record.arabic.equals(intentions.arabic),"Topic lookup changed original query or source text");
            require(SQLiteDatabase.fullRecordsRead.get()<=50,"Topic page read source bodies outside its page");
            for(HadithStore.Hit hit:page.hits){
                require(hit.topic&&!hit.reference&&!hit.match.phrase&&!hit.match.verifiedSpacing,
                    "A topic suggestion was labeled as a quotation/reference/spacing repair");
                Set<String> source=new HashSet<>(TextMatch.tokens(hit.record.arabic));
                require(!hit.evidenceQuery.isEmpty()&&source.containsAll(TextMatch.tokens(hit.evidenceQuery)),
                    "Topic highlighting invented Arabic words absent from the source");
                if(query.startsWith("Bukhari "))require(hit.record.collectionId.equals("bukhari"),"Topic suggestions lost collection scope");
            }
            cases++;
        }
        require(store.searchPage("actions intentions not",50,0).hits.isEmpty(),"Negated English text acquired a positive topic suggestion");
        require(store.searchPage("अमल नियत नहीं",50,0).hits.isEmpty(),"Negated Hindi text acquired a positive topic suggestion");
        CancellationSignal signal=new CancellationSignal();boolean[] observed={false};SQLiteDatabase.fullRecordsRead.set(0);
        SQLiteDatabase.queryObserver=(sql,received)->{
            if(sql.startsWith("SELECT token,df FROM search_vocabulary")){
                require(signal==received,"Topic vocabulary read lost cancellation");observed[0]=true;signal.cancel();
            }
        };
        boolean canceled=false;
        try{store.searchPage("actions intentions",50,0,signal);}catch(OperationCanceledException expected){canceled=true;}
        finally{SQLiteDatabase.queryObserver=null;}
        require(canceled&&observed[0]&&SQLiteDatabase.fullRecordsRead.get()==0,"Canceled topic query continued into source bodies");
        require(store.searchPage("Bukhari 1",1,0).hits.get(0).record.arabic.equals(intentions.arabic),"Topic lookup altered the immutable source record");
        System.out.println("Curated Hadith topics: "+cases+" Hindi/roman/English source-witness cases, original source labels, unsupported controls and cancellation: PASS");
    }
    static void verifyTopicIds(HadithStore store,SQLiteDatabase corpus){
        // Independently reviewed Arabic noun forms for this frozen source pack. Neither
        // production topic planning nor its SQL builder supplies this membership oracle.
        String[] witnesses={"بالنيات","النية","بالنية","فالنية","نية"};
        String marks=String.join(",",Collections.nCopies(witnesses.length,"?"));Set<String> expected=new HashSet<>();
        try(Cursor c=corpus.rawQuery("SELECT h.id FROM hadith h JOIN search_token st ON st.hadith_rowid=h.rowid WHERE st.token IN ("+marks+")",witnesses)){
            while(c.moveToNext())expected.add(c.getString(0));
        }
        require(expected.size()>5,"Topic ID oracle must exercise more than one page");
        for(String query:Arrays.asList("नीयत","niyat","intentions","intentions niyat")){
            Set<String> seen=new HashSet<>();int offset=0;
            while(offset<expected.size()){
                SQLiteDatabase.fullRecordsRead.set(0);HadithStore.SearchPage page=store.searchPage(query,5,offset);
                require(page.total==expected.size()&&page.nextOffset>offset,"Topic count/cursor differs from independently witnessed source IDs");
                require(SQLiteDatabase.fullRecordsRead.get()==page.hits.size()&&page.hits.size()<=5,"Topic paging loaded unrelated source bodies");
                for(HadithStore.Hit hit:page.hits){
                    require(expected.contains(hit.record.id)&&seen.add(hit.record.id),"Topic pagination duplicated or invented an identity");
                    require(hit.topic&&!hit.reference&&hit.match.total==1,"A repeated topic acquired extra match evidence");
                    require(!Collections.disjoint(TextMatch.tokens(hit.record.arabic),Arrays.asList(witnesses)),"Returned topic has no original-source witness");
                }
                offset=page.nextOffset;
            }
            require(seen.equals(expected),"Topic pagination omitted actual source IDs");
        }
        System.out.println("Single-topic ID parity: every one of "+expected.size()+" witnessed intention records across Hindi/roman/English and repeated-subject pages: PASS");
    }
    static void verifyCandidateCache(HadithStore store)throws Exception{
        // Exercise the actual lower-budget entry used by long-memory probes, as if one was
        // the last completed stage before cancellation or an interleaved typed request.
        String query="Tirmidhi قتيبه بن سعيد حدثنا";
        Method probe=HadithStore.class.getDeclaredMethod("searchPage",String.class,int.class,int.class,CancellationSignal.class,int.class);
        probe.setAccessible(true);
        HadithStore.SearchPage small=(HadithStore.SearchPage)probe.invoke(store,query,50,0,new CancellationSignal(),HadithStore.RECALL_CANDIDATE_LIMIT);
        require(small.limited&&small.total<=HadithStore.RECALL_CANDIDATE_LIMIT+1,"Cache fixture must exercise a truncated recall probe");
        SQLiteDatabase.fullRecordsRead.set(0);HadithStore.SearchPage ordinary=store.searchPage(query,200,0);
        require(ordinary.total>small.total&&SQLiteDatabase.fullRecordsRead.get()>HadithStore.RECALL_CANDIDATE_LIMIT,
            "A smaller recall cache silently truncated an ordinary typed query");
        require(SQLiteDatabase.fullRecordsRead.get()<=HadithSearchPlan.CANDIDATE_LIMIT+1,"Expanding the cache exceeded its normal body budget");
        Set<String> seen=new HashSet<>();for(HadithStore.Hit hit:ordinary.hits)seen.add(hit.record.id);
        int offset=ordinary.nextOffset;SQLiteDatabase.fullRecordsRead.set(0);
        while(offset<ordinary.total){
            HadithStore.SearchPage more=store.searchPage(query,200,offset);
            require(more.nextOffset>offset,"Expanded fuzzy cache cursor stalled");
            for(HadithStore.Hit hit:more.hits)require(seen.add(hit.record.id),"Expanded cache paging duplicated a source ID");
            offset=more.nextOffset;
        }
        require(SQLiteDatabase.fullRecordsRead.get()==0&&seen.size()==ordinary.total,"Paging reran scoring or omitted cached source IDs");
        for(HadithStore.Hit hit:small.hits)require(seen.contains(hit.record.id),"Expanding a recall budget lost a previously supported source");
        System.out.println("Candidate-cache budget: "+small.total+"-record recall cohort expanded to "+ordinary.total+" ordinary matches; page IDs complete without rescoring: PASS");
    }
}
