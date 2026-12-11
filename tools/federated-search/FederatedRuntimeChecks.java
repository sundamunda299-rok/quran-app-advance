package com.aaris.quran;

import android.content.Context;
import android.os.CancellationSignal;
import android.os.OperationCanceledException;
import com.aaris.quran.core.*;
import java.io.File;
import java.util.*;
import java.util.concurrent.CancellationException;

/** Executes the actual federator and HadithStore on the pinned host SQLite adapter. */
public final class FederatedRuntimeChecks {
    private static int checks;
    private static void check(boolean value,String message) {
        checks++;
        if(!value)throw new AssertionError(message);
    }
    private static SearchEngine engine(int documents,String wording) {
        List<SearchEngine.Document> docs=new ArrayList<>();
        for(int i=1;i<=documents;i++)docs.add(new SearchEngine.Document(
            new Ayah(2,i,wording,References.sha256(wording),i),""));
        return new SearchEngine(docs);
    }
    private static void ordered(List<FederatedSearch.Entry> entries) {
        Set<String> ids=new HashSet<>();
        for(int i=0;i<entries.size();i++) {
            if(!ids.add(entries.get(i).id))throw new AssertionError("Repeated source identity in unified list");
            if(i>0&&FederatedSearch.ORDER.compare(entries.get(i-1),entries.get(i))>0)
                throw new AssertionError("Loaded results are not ordered by descending evidence");
        }
        check(true,"Loaded source entries are unique and ordered");
    }
    private static void actualQuranFactory(Context context,HadithStore hadith)throws Exception {
        // Exercise the same factory as MainActivity, including authored Hindi and its Hinglish
        // shadows. A raw translations-only TSV misses those candidates and cannot guard the UI.
        try(ContentStore content=new ContentStore(context);TranslationStore translations=new TranslationStore(context)){
            SearchEngine search=content.buildSearch(translations);Set<String> forward=null;
            for(String query:Arrays.asList("rahman rahim","rahim rahman","rahmaan raheem","रहमान रहीम")){
                FederatedSearch.QuranLane lane=FederatedSearch.quran(search,Collections.singletonList(query),UnifiedQuery.ALL,false,null);
                List<FederatedSearch.Entry> hits=FederatedSearch.merge(lane,null);ordered(hits);
                check(!hits.isEmpty()&&hits.get(0).id.equals("Q:1:3"),"Direct pronunciation must beat a prefatory basmala or vowel collision: "+query);
                check(hits.get(0).quran.pronunciation&&hits.get(0).match().exact==0&&!hits.get(0).match().phrase,
                    "A pronunciation result claimed an exact original quotation");
                if(query.equals("rahman rahim"))forward=new HashSet<>(lane.entries.keySet());
                if(query.equals("rahim rahman"))check(forward.equals(lane.entries.keySet()),"Reordered same words changed production-factory recall");
                for(FederatedSearch.Entry hit:hits)if(hit.quran.pronunciation&&(hit.match().exact!=0||hit.match().phrase))
                    throw new AssertionError("Lossy-key equality escaped as literal evidence");
                System.out.println("Actual Quran factory: "+query+" -> "+hits.get(0).id+"; "+hits.size()+" candidates");
            }
            for(String[] expected:new String[][]{{"sabr","Q:103:3"},{"allazena yomenona bil gaib wa yuqimunas salat","Q:2:3"},{"la taqrabu zina","Q:17:32"}}){
                List<FederatedSearch.Entry> hits=FederatedSearch.merge(FederatedSearch.quran(search,Collections.singletonList(expected[0]),UnifiedQuery.ALL,false,null),null);
                check(!hits.isEmpty()&&hits.get(0).id.equals(expected[1]),"Existing source/meaning or explicit-negative pronunciation regressed: "+expected[0]+" -> "+hits.stream().limit(3).map(hit->hit.id+" "+hit.quran.reasons).collect(java.util.stream.Collectors.toList()));
            }
            // Actual archived Q4:29 wording must not admit Q2:54/Q4:66 by silently dropping
            // ولا or by repairing it to ولو. These are lexical polarity safeguards, not an
            // interpretation of every sentence in those ayahs.
            for(String query:Arrays.asList("ولا تقتلوا أنفسكم","أنفسكم ولا تقتلوا")){
                List<SearchEngine.Result> hits=search.search(query,6236).results;
                check(hits.stream().anyMatch(hit->hit.ayah.id.equals("Q:4:29")),
                    "The witnessed negative source disappeared: "+query);
                check(hits.stream().noneMatch(hit->hit.ayah.id.equals("Q:2:54")||hit.ayah.id.equals("Q:4:66")),
                    "Joined Arabic negation was ignored or repaired into a nonnegative source: "+query);
            }
            String longNegative="زززز ".repeat(111)+" ولا تقتلوا أنفسكم "+"زززز ".repeat(35);
            List<SearchEngine.Result> longHits=search.search(longNegative,6236).results;
            check(longHits.stream().anyMatch(hit->hit.ayah.id.equals("Q:4:29")),
                "Protected long-query context lost its actual Quran source");
            check(longHits.stream().noneMatch(hit->hit.ayah.id.equals("Q:2:54")||hit.ayah.id.equals("Q:4:66")),
                "A character-window boundary bypassed the original Quran query's negative witness");
            String independent="ولا تقتلوا أنفسكم "+"زززز ".repeat(150)+"اهدنا الصراط المستقيم";
            check(search.search(independent,6236).results.stream().anyMatch(hit->hit.ayah.id.equals("Q:1:6")),
                "An unrelated negative contaminated a separate positive Quran quotation");
            for(String[] expected:new String[][]{{"قلهواللهاحد","Q:112:1"},
                    {"ولاتقتلواانفسكم","Q:4:29"},{"ولاتقتلوا انفسكم","Q:4:29"}}){
                List<String> inputs=Collections.singletonList(expected[0]);
                FederatedSearch.QuranLane quran=FederatedSearch.quran(search,inputs,UnifiedQuery.ALL,false,null);
                FederatedSearch.HadithLane quotations=FederatedSearch.hadith(hadith,inputs,UnifiedQuery.ALL,null);
                List<FederatedSearch.Entry> hits=FederatedSearch.merge(quran,quotations);ordered(hits);
                check(!hits.isEmpty()&&hits.get(0).id.equals(expected[1]),
                    "Hadith quotations buried an equally attested compact Quran source outside the visible first page: "+expected[0]);
                TextMatch match=hits.get(0).match();
                check(match.verifiedSpacing&&match.spacingRepaired&&match.exact==0&&!match.phrase,
                    "Verified spacing priority fabricated literal original-query evidence");
                check(hits.get(0).query.equals(expected[0])&&!hits.get(0).quran.evidenceQuery.isEmpty(),
                    "Federated source proof lost original query identity or highlight provenance");
                if(expected[1].equals("Q:112:1"))
                    check(quotations.entries.size()>50,"The actual quoted-source fixture no longer exercises the first-page cutoff");
                else check(hits.stream().noneMatch(hit->hit.id.equals("Q:2:54")||hit.id.equals("Q:4:66")),
                    "An unsupported negative Quran match escaped into federation");
                System.out.println("Actual joined Quran federation: "+expected[0]+" -> "+hits.get(0).id+
                    "; "+quotations.entries.size()+" Hadith quotations remain accessible");
            }
        }
    }
    public static void main(String[] args)throws Exception {
        List<String> queries=FederatedSearch.queries("  alpha  beta  ",
            Arrays.asList("alpha beta","alpha\tbeta","alpha\u00a0beta",null,"gamma","delta","ignored"));
        check(queries.size()==3&&queries.get(0).equals("alpha  beta")&&queries.get(1).equals("gamma"),
            "Duplicate spacing variants must not consume the N-best budget or alter the displayed wording");
        check(FederatedSearch.queries("not alpha",Arrays.asList("alpha","नहीं alpha")).size()==3,
            "Distinct polarity and scripts are not collapsed as duplicate alternatives");
        check(FederatedSearch.queries(null,Arrays.asList(null,"\u00a0\t")).isEmpty(),
            "Whitespace-only alternatives do not trigger retrieval");
        String pasted="remembered passage ".repeat(1000);
        check(FederatedSearch.queries(pasted,null).get(0).equals(pasted.trim()),
            "Long pasted input is preserved for bounded retrieval planning");

        SearchEngine many=engine(205,"كلمة مميزة");
        FederatedSearch.QuranLane typed=FederatedSearch.quran(many,
            Collections.singletonList("كلمة مميزة"),UnifiedQuery.ALL,false,null);
        FederatedSearch.QuranLane voice=FederatedSearch.quran(many,
            Collections.singletonList("كلمة مميزة"),UnifiedQuery.ALL,true,null);
        check(typed.entries.size()==205&&!typed.limited,"Typed search exposes all fixture occurrences");
        check(voice.entries.size()==200&&voice.limited,"Voice search has an explicit, accurately marked cap");
        FederatedSearch.QuranLane exactCap=FederatedSearch.quran(engine(200,"كلمة مميزة"),
            Collections.singletonList("كلمة مميزة"),UnifiedQuery.ALL,true,null);
        check(exactCap.entries.size()==200&&!exactCap.limited,"Exactly 200 results must not claim nonexistent additional hits");
        check(FederatedSearch.quran(many,Collections.singletonList("Bukhari 556"),UnifiedQuery.ALL,false,null).entries.isEmpty(),
            "Explicit Hadith references cannot retrieve Quran pronunciation guesses");
        FederatedSearch.QuranLane repeated=FederatedSearch.quran(many,
            Arrays.asList("كلمة مميزة","كلمة   مميزة","كلمة مميزة"),UnifiedQuery.ALL,false,null);
        check(repeated.responses.size()==1&&repeated.entries.size()==typed.entries.size(),
            "Direct callers also receive bounded, duplicate-free query processing");

        CancellationSignal canceled=new CancellationSignal();canceled.cancel();
        boolean stopped=false;
        try { FederatedSearch.quran(many,Collections.emptyList(),UnifiedQuery.ALL,false,canceled); }
        catch(OperationCanceledException expected){stopped=true;}
        check(stopped,"Cancellation is checked even for an empty Quran request");
        stopped=false;
        try { FederatedSearch.hadith(null,Collections.emptyList(),UnifiedQuery.ALL,canceled); }
        catch(OperationCanceledException expected){stopped=true;}
        check(stopped,"Cancellation is checked before an absent corpus returns");
        stopped=false;Thread.currentThread().interrupt();
        try { FederatedSearch.quran(many,Collections.singletonList("كلمة"),UnifiedQuery.ALL,false,null); }
        catch(CancellationException expected){stopped=true;}
        finally { Thread.interrupted(); }
        check(stopped,"Worker interruption cancels a request before retrieval");

        Context context=new Context(new File(args[0]),new File(args[1]));
        try(HadithStore store=HadithStore.openIfBundled(context)) {
            check(store!=null,"The pinned Arabic Hadith corpus must be present for this test");
            actualQuranFactory(context,store);
            String phrase="حدثنا قتيبة بن سعيد حدثنا";
            List<String> one=Collections.singletonList(phrase);
            FederatedSearch.HadithLane first=FederatedSearch.hadith(store,one,UnifiedQuery.ALL,null);
            int total=first.totalForSingleQuery();
            check(total>200&&first.entries.size()==100&&first.hasMore(),
                "Common Hadith phrases return a first page and the total source occurrence count");
            FederatedSearch.HadithLane duplicates=FederatedSearch.hadith(store,
                Arrays.asList(phrase,phrase.replace(" ","   "),phrase),UnifiedQuery.ALL,null);
            check(duplicates.pages.size()==1&&duplicates.entries.keySet().equals(first.entries.keySet()),
                "Repeated N-best alternatives cannot duplicate pages or inflate evidence");
            for(String id:first.entries.keySet())
                if(first.entries.get(id).match().score!=duplicates.entries.get(id).match().score)
                    throw new AssertionError("Duplicate alternatives inflated a match score");
            check(true,"Duplicate alternatives leave match evidence unchanged");

            FederatedSearch.QuranLane sameWording=FederatedSearch.quran(engine(1,phrase),one,
                UnifiedQuery.ALL,false,null);
            List<FederatedSearch.Entry> mixed=FederatedSearch.merge(sameWording,first);
            ordered(mixed);
            check(mixed.get(0).quran!=null,"Equivalent exact wording in both corpora keeps the Quran coordinate first");
            check(FederatedSearch.hadith(store,Collections.singletonList("2:255"),UnifiedQuery.ALL,null).pages.isEmpty(),
                "Quran coordinates skip Hadith entirely");

            FederatedSearch.HadithLane next=FederatedSearch.more(store,first,null);
            check(first.entries.size()==100&&first.pages.get(phrase).offset==0,
                "Loading another page must not mutate the snapshot still on screen");
            check(next.entries.size()>first.entries.size()&&next.entries.keySet().containsAll(first.entries.keySet()),
                "Pagination retains previous hits and adds the next source page");
            int pages=1;
            while(next.hasMore()) {
                int previous=next.entries.size();next=FederatedSearch.more(store,next,null);pages++;
                check(next.entries.size()>previous,"Each available page must advance its source cursor");
                if(pages>100)throw new AssertionError("Pagination did not terminate");
            }
            check(next.entries.size()==total&&next.totalForSingleQuery()==total,
                "Every exact phrase occurrence remains reachable without duplicate IDs");
            ordered(FederatedSearch.merge(sameWording,next));
            stopped=false;
            try { FederatedSearch.more(store,first,canceled); }
            catch(OperationCanceledException expected){stopped=true;}
            check(stopped&&first.entries.size()==100,"Canceled pagination cannot change the displayed snapshot");

            FederatedSearch.HadithLane stalled=new FederatedSearch.HadithLane();
            stalled.pages.put("fixture",new HadithStore.SearchPage("fixture",Collections.emptyList(),50,10,false,10));
            check(!stalled.hasMore(),"A non-progressing source cursor cannot create an endless load-more action");
        }
        System.out.println("Federated runtime checks passed: "+checks+" (host adapter; not a phone benchmark)");
    }
}
