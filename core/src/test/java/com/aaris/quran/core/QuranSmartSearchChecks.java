package com.aaris.quran.core;

import java.util.*;

/** Search-request and candidate-screening regressions; fixtures never enter source content. */
public final class QuranSmartSearchChecks {
    private static int checks;
    private static void check(boolean value,String message){checks++;if(!value)throw new AssertionError(message);}
    private static List<String> request(String text){return MeaningSearch.requestTokens(TextMatch.tokens(text));}
    private static SearchEngine.Document fixture(int number,String hints){
        String text="مصدر اختباري "+number;
        return new SearchEngine.Document(new Ayah(2,number,text,References.sha256(text),number-1),hints,"");
    }
    public static int run(){
        checks=0;
        for(String query:Arrays.asList("मुझे नमाज और सब्र वाली आयत दिखाओ","नमाज सब्र के बारे में आयत दिखाओ"))
            check(request(query).equals(Arrays.asList("नमाज","सब्र")),"Request scaffold must leave the actual topics: "+query);
        check(request("मुझे सब्र के बारे में बताओ").equals(Collections.singletonList("सब्र")),
            "A one-topic question must not keep about/bare as a second topic");
        check(request("sabr ke bare mein batao").equals(Collections.singletonList("sabr")),
            "The same request works in ordinary Hinglish");
        check(request("find verses about parents kindness").equals(Arrays.asList("parents","kindness")),
            "Explicit English request syntax is metadata rather than matching evidence");
        check(request("कौन सी आयत में नमाज सब्र").equals(Arrays.asList("नमाज","सब्र")),
            "A source question keeps both requested concepts");
        check(request("कुरान में सब्र").equals(Collections.singletonList("सब्र")),
            "An initial corpus/location marker is not a second topic");
        check(request("آية عن الصبر").equals(Collections.singletonList("الصبر")),
            "Explicit Arabic verse/topic syntax keeps its source token");
        check(request("हदीस खोजो जिसमें क्वांटम कंप्यूटर है").equals(Arrays.asList("क्वांटम","कंप्यूटर")),
            "Search/source scaffold must not manufacture hits for unsupported words");
        check(request("नमाज के बाद नहीं वाली आयत दिखाओ").containsAll(Arrays.asList("नमाज","बाद","नहीं")),
            "Request cleanup must retain negation and time relation");
        check(request("दो रकात के बाद आयत दिखाओ").containsAll(Arrays.asList("दो","रकात","बाद")),
            "Request cleanup cannot remove a remembered quantity");
        check(request("२ नमाज वाली आयत दिखाओ").contains("2"),"Numeric quantities survive search scaffolding");
        check(request("अल्लाह ने कुरान उतारा आयत दिखाओ").contains("कुरान"),
            "A corpus name used as the sentence's subject is not metadata");
        for(String ordinary:Arrays.asList("नबी ने कहा नमाज","parents kindness","لا تقبل صلاة","नमाज नहीं",
                "show","find","tell","show mercy","mercy show","tell them that the water",
                "أرني","أعرض","أرني كيف تحيي الموتى","أعرض عن الجاهلين","الجاهلين أعرض عن"))
            check(request(ordinary).equals(TextMatch.tokens(ordinary)),"Ordinary text must not become a request: "+ordinary);
        check(MeaningSearch.alternatives("patient").isEmpty(),"Medical patient is not a patience topic");
        check(!MeaningSearch.alternatives("charity").contains("zakat"),"Charity does not assert the distinct zakat concept");
        check(!MeaningSearch.alternatives("mother").contains("ام"),"Ambiguous Arabic 'or' cannot stand in for mother");
        check(!MeaningSearch.alternatives("mercy").contains("رحم"),"Ambiguous bare womb/root is not a mercy seed");
        check(MeaningSearch.alternatives("niyat").contains("بالنيات"),"Intentions expose source-grounded Arabic vocabulary");

        for(String query:Arrays.asList("मुझे नीयत वाली हदीस दिखाओ","अमल और नीयत की हदीस दिखाओ",
                "find hadith about actions intentions","please show hadith about patience","اعرض حديث عن النية")){
            UnifiedQuery intent=UnifiedQuery.parse(query,UnifiedQuery.ALL);
            check(!intent.quran&&intent.hadith,"A closed Hadith request must not search a different corpus: "+query);
            check(UnifiedQuery.parse(query,UnifiedQuery.QURAN).quran&&!UnifiedQuery.parse(query,UnifiedQuery.QURAN).hadith,
                "The user's explicit Quran filter remains authoritative over source requests");
        }
        for(String query:Arrays.asList("मुझे नमाज और सब्र वाली आयत दिखाओ","find verses about parents kindness",
                "कुरान में सब्र दिखाओ","please show Quran verses about patience")){
            UnifiedQuery intent=UnifiedQuery.parse(query,UnifiedQuery.ALL);
            check(intent.quran&&!intent.hadith,"A closed Quran request must stay in its requested corpus: "+query);
            check(!UnifiedQuery.parse(query,UnifiedQuery.HADITH).quran&&UnifiedQuery.parse(query,UnifiedQuery.HADITH).hadith,
                "The user's explicit Hadith filter remains authoritative over source requests");
        }
        for(String query:Arrays.asList("which hadith after this","حديث النية","इस हदीस में अमल नीयत हैं",
                "they show hadith about intentions","people show verses","show mercy",
                "show Quran and hadith about patience","कुरान और हदीस दिखाओ",
                "don't show hadith","do not find Quran verses","हदीस नहीं दिखाओ",
                "\"find hadith about intentions\"","“show verses about kindness”","'find hadith about patience'")){
            UnifiedQuery intent=UnifiedQuery.parse(query,UnifiedQuery.ALL);
            check(intent.quran&&intent.hadith,"Ambiguous, quoted, mixed or negative source wording must retain both corpora: "+query);
        }
        String longRequest="find hadith about "+"remembered context ".repeat(180);
        UnifiedQuery longIntent=UnifiedQuery.parse(longRequest,UnifiedQuery.ALL);
        check(longIntent.quran&&longIntent.hadith&&longIntent.quranText.equals(longRequest.trim()),
            "Long pasted requests keep the bounded existing free-text routing path");
        UnifiedQuery manyWords=UnifiedQuery.parse("show hadith "+"word ".repeat(70),UnifiedQuery.ALL);
        check(manyWords.quran&&manyWords.hadith,"Source-request routing never scans a long token window");

        SearchEngine engine=new SearchEngine(Arrays.asList(
            fixture(1,"नमाज सब्र"),fixture(2,"आयत हदीस जिसमें मुझे बताओ खोजो है"),
            fixture(3,"patience prayer"),fixture(4,"क्वांटम आयत में कोई संबंध नहीं")));
        for(String query:Arrays.asList("मुझे नमाज और सब्र वाली आयत दिखाओ","सब्र नमाज के बारे में आयत दिखाओ")){
            SearchEngine.Response response=engine.search(query,20);
            check(!response.results.isEmpty()&&response.results.get(0).ayah.number==1,"Request intent lost its source: "+query);
            check(response.query.equals(query)&&response.variants.get(0).original.equals(query),"Original query identity changed");
            check(response.results.get(0).meaning&&!response.results.get(0).match.phrase,
                "Omitting request words must not become an exact quotation");
            check(response.results.stream().noneMatch(result->result.ayah.number==2),"Request words themselves produced a source match");
        }
        check(engine.search("हदीस खोजो जिसमें क्वांटम कंप्यूटर है",20).results.isEmpty(),
            "A single remaining topic plus request words cannot pass the two-word evidence gate");
        check(engine.search("नमाज सब्र नहीं वाली आयत दिखाओ",20).results.isEmpty(),
            "A positive passage cannot satisfy a negated search request");
        check(engine.search("आयत दिखाओ",20).results.isEmpty(),"An empty request has no fabricated intent");

        SearchEngine literal=new SearchEngine(Arrays.asList(
            fixture(1,"show mercy"),fixture(2,"mercy"),fixture(3,"tell them that the water"),
            fixture(4,"find verses about parents kindness"),fixture(5,"parents kindness"),fixture(6,"show verses")));
        for(String query:Arrays.asList("show mercy","tell them that the water","find verses about parents kindness","show verses")){
            SearchEngine.Response response=literal.search(query,20);
            check(!response.results.isEmpty()&&response.results.get(0).match.phrase&&!response.results.get(0).meaning,
                "Attested original source wording must survive request interpretation: "+query);
            check(response.results.get(0).match.total==TextMatch.tokens(query).size(),
                "A literal result accounts for all original query tokens: "+query);
        }
        SearchEngine.Response literalAndRequest=literal.search("find verses about parents kindness",20);
        check(literalAndRequest.results.stream().anyMatch(result->result.ayah.number==5&&result.meaning&&!result.match.phrase),
            "A separately labelled request lane may supplement the complete original quotation");
        check(literal.search("show verses verses",20).results.isEmpty(),
            "Request literal preservation cannot reuse one source occurrence for repeated original words");
        String actionSource="ارني اية";
        SearchEngine arabicRequestLiteral=new SearchEngine(Collections.singletonList(new SearchEngine.Document(
            new Ayah(2,1,actionSource,References.sha256(actionSource),0),"","")));
        SearchEngine.Response witnessed=arabicRequestLiteral.search(actionSource,10);
        check(witnessed.results.size()==1&&witnessed.results.get(0).strength==SearchEngine.Strength.STRONG_TEXT
                &&witnessed.results.get(0).match.phrase&&!witnessed.results.get(0).meaning,
            "Explicit Arabic request syntax still retains its complete original source quotation");

        Ayah fieldSource=new Ayah(2,1,"مصدر حقول الاختبار","test-field-source",0);
        SearchEngine fields=new SearchEngine(Collections.singletonList(SearchEngine.Document.withHintFields(fieldSource,Arrays.asList(
            SearchEngine.HintField.source("the most gracious"),SearchEngine.HintField.source("बहुत कृपालु"),
            SearchEngine.HintField.generated("atyant dayavan asim"),SearchEngine.HintField.source("not"),
            SearchEngine.HintField.source("और")),"")));
        for(String query:Arrays.asList("gracious बहुत","बहुत gracious","not और")){
            SearchEngine.Result result=fields.search(query,10).results.get(0);
            check(result.match.matched==result.match.total&&result.match.exact==result.match.total
                    &&result.match.band==TextMatch.Band.HIGH&&!result.meaning&&!result.match.phrase,
                "Independent source fields preserve full word evidence without inventing adjacency: "+query);
            check(result.match.continuity==0&&result.match.proximity==0&&!result.match.explanation().contains("Query order preserved"),
                "Independent fields cannot supply sequence or proximity proof: "+query);
        }
        for(String query:Arrays.asList("the most gracious","बहुत कृपालु")){
            SearchEngine.Result result=fields.search(query,10).results.get(0);
            check(result.match.phrase&&!result.meaning&&result.match.exact==result.match.total,
                "An original single-field phrase retains its literal source evidence: "+query);
        }
        SearchEngine.Result generated=fields.search("atyant dayavan asim",10).results.get(0);
        check(generated.meaning&&!generated.match.phrase&&generated.match.exact==0&&generated.match.matched==3,
            "Generated Hindi spellings aid recall but cannot be literal original source words");
        SearchEngine.Result mixedGenerated=fields.search("gracious dayavan",10).results.get(0);
        check(mixedGenerated.meaning&&!mixedGenerated.match.phrase&&mixedGenerated.match.exact==1,
            "Original and generated tokens retain their separate evidence counts");
        SearchEngine originalBeforeShadow=new SearchEngine(Collections.singletonList(SearchEngine.Document.withHintFields(fieldSource,Arrays.asList(
            SearchEngine.HintField.generated("alpha beta"),SearchEngine.HintField.source("alpha beta")),"")));
        SearchEngine.Result originalPreferred=originalBeforeShadow.search("alpha beta",10).results.get(0);
        check(originalPreferred.match.phrase&&originalPreferred.match.exact==2&&!originalPreferred.meaning,
            "An original phrase owns its evidence even when a generated duplicate was indexed first");
        SearchEngine realGap=new SearchEngine(Collections.singletonList(SearchEngine.Document.withHintFields(fieldSource,Arrays.asList(
            SearchEngine.HintField.source("alpha"),SearchEngine.HintField.source("beta"),
            SearchEngine.HintField.source("alpha intervening original beta")),"")));
        SearchEngine.Result orderedGap=realGap.search("alpha beta",10).results.get(0);
        SearchEngine.Result reversedGap=realGap.search("beta alpha",10).results.get(0);
        check(!orderedGap.match.phrase&&orderedGap.match.continuity==1&&orderedGap.match.proximity==.5,
            "A real ordered span with gaps owns its positions instead of the shorter artificial seam");
        check(!reversedGap.match.phrase&&reversedGap.match.continuity<1&&reversedGap.match.proximity==.5
                &&reversedGap.match.matched==2&&reversedGap.match.exact==2,
            "Reversing a real field retains its complete words and gap distance without claiming source order");
        List<SearchEngine.Document> sparseDocuments=new ArrayList<>();
        sparseDocuments.add(SearchEngine.Document.withHintFields(fieldSource,Arrays.asList(
            SearchEngine.HintField.source("anchoralpha"),SearchEngine.HintField.source("anchorbeta")),""));
        for(int number=2;number<=10;number++)sparseDocuments.add(fixture(number,"unrelatedword"+number));
        StringBuilder sparseQuery=new StringBuilder("anchoralpha anchorbeta");
        for(int number=0;number<20;number++)sparseQuery.append(" zqxv").append(number);
        SearchEngine.Response sparseFieldRecall=new SearchEngine(sparseDocuments).search(sparseQuery.toString(),10);
        check(!sparseFieldRecall.results.isEmpty()&&sparseFieldRecall.results.get(0).ayah.number==1
                &&sparseFieldRecall.results.get(0).match.matched==2&&sparseFieldRecall.results.get(0).match.coverage<.18
                &&sparseFieldRecall.results.get(0).match.continuity==0&&sparseFieldRecall.results.get(0).match.proximity==0,
            "Removing artificial positional claims must retain weak pooled-word recall without inventing a source sequence");
        SearchEngine generatedRequest=new SearchEngine(Collections.singletonList(SearchEngine.Document.withHintFields(fieldSource,
            Collections.singletonList(SearchEngine.HintField.generated("find verses about parents kindness")),"")));
        SearchEngine.Result requestShadow=generatedRequest.search("find verses about parents kindness",10).results.get(0);
        check(requestShadow.meaning&&!requestShadow.match.phrase&&requestShadow.match.exact==0,
            "The request-literal lane cannot relabel a generated-only request as original words");

        String distant="alpha "+"filler ".repeat(120)+"omega";
        SearchEngine gaps=new SearchEngine(Arrays.asList(fixture(1,distant),fixture(2,"alpha beta"),fixture(3,"omega gamma")));
        for(String query:Arrays.asList("alpha omega","omega alpha","please find alpha omega")){
            SearchEngine.Response response=gaps.search(query,10);
            check(response.results.size()==1&&response.results.get(0).ayah.number==1,
                "Posting screening must keep all same-document distant/reordered witnesses: "+query);
            check(response.results.get(0).match.matched==2,"One source word cannot count twice");
        }

        String source="مرجع محفوظ";Ayah ayah=new Ayah(25,32,source,References.sha256(source),3000);
        for(String query:Arrays.asList("25, 32","२५, ३२","سورة ٢٥ آية ٣٢")){
            SearchEngine.Response response=SearchEngine.reference(query,ayah);
            check(response.results.size()==1&&response.results.get(0).ayah==ayah&&response.results.get(0).reference,
                "The index-free reference result must preserve the exact source object");
            check(response.query.equals(query)&&response.trace.get("direct_reference")==1,
                "Direct references retain original request and do not pretend to scan a text index");
        }
        check(SearchEngine.reference("25, 3",ayah).results.isEmpty(),"A stale coordinate must not open a supplied different ayah");
        check(SearchEngine.reference("25, 999",ayah).results.isEmpty(),"Invalid coordinates never clamp to a different ayah");
        check(SearchEngine.reference("25, 32",null).results.isEmpty(),"An unavailable source remains an empty result");
        return checks;
    }
    public static void main(String[] args){System.out.println("Smart Quran search checks: "+run()+" passed");}
}
