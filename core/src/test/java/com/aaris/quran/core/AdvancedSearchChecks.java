package com.aaris.quran.core;

import java.util.*;
import java.util.concurrent.CancellationException;

/** Retrieval adversaries. Synthetic fixtures never enter the displayed source corpus. */
final class AdvancedSearchChecks {
    private static int checks;
    private static void check(boolean ok,String why){checks++;if(!ok)throw new AssertionError(why);}
    private static SearchEngine.Document doc(int number,String source,String hints){
        return new SearchEngine.Document(new Ayah(1,number,source,References.sha256(source),number-1),hints,"");
    }
    static int run(){
        checks=0;
        attachedNegatives();
        longNegativeContexts();
        SearchEngine mixed=new SearchEngine(Arrays.asList(
            doc(1,"الصبر","patience सब्र"),doc(2,"النور","light प्रकाश")));
        for(String query:Arrays.asList("الصبر सब्र","الصبر patience","patience الصبر")){
            SearchEngine.Response result=mixed.search(query,20);
            check(!result.results.isEmpty()&&result.results.get(0).ayah.number==1,"Mixed fields lost a supported two-word query: "+query);
            check(result.results.get(0).match.matched==2&&!result.results.get(0).match.phrase,
                "Mixed fields must cover query positions without inventing a cross-field quotation");
            check(result.query.equals(query)&&result.variants.get(0).original.equals(query),"Mixed search changed the user's wording");
        }
        check(mixed.search("الصبر नहीं",10).results.isEmpty(),"Mixed-language matching discarded negation");
        SearchEngine.Result repeated=mixed.search("الصبر الصبر patience",10).results.get(0);
        check(repeated.match.matched==2&&repeated.match.total==3,"One Arabic occurrence satisfied two query positions");

        SearchEngine forms=new SearchEngine(Arrays.asList(doc(1,"وبالصبر والصلوة",""),doc(2,"والنور","")));
        SearchEngine.Response ordinary=forms.search("صبر صلاة",10);
        check(!ordinary.results.isEmpty()&&ordinary.results.get(0).ayah.number==1,
            "Attested Arabic clitics and ordinary/Uthmani spelling failed in a two-word query");
        check(ordinary.results.get(0).strength==SearchEngine.Strength.RELATED,
            "Word-form repair was presented as the exact original text");
        check(forms.search("لا صبر صلاة",10).results.isEmpty(),"Word-form lookup dropped negation");
        check(!Arabic.lightFormRelated("سعيد","عيد")&&!Arabic.lightFormRelated("كتاب","تاب"),
            "Short lexical words were treated as productive clitics");
        check(!MeaningSearch.alternatives("rakah").contains("ركعتين"),
            "A singular retrieval alias silently changed an explicit dual quantity");

        SearchEngine spacing=new SearchEngine(Arrays.asList(doc(1,"المصدر الأول","silver moon bright"),
            doc(2,"المصدر الثاني","paper able"),doc(3,"المصدر الثالث","block chain")));
        for(String query:Arrays.asList("silvermoon bright","br ight silver")){
            SearchEngine.Response result=spacing.search(query,10);
            check(!result.results.isEmpty()&&result.results.get(0).ayah.number==1,"Corpus-attested spacing repair failed: "+query);
            check(result.variants.stream().anyMatch(v->v.spacingRepaired)&&result.variants.size()<=3,
                "Spacing repair was missing or exceeded its per-query budget");
            check(result.variants.stream().allMatch(v->v.original.equals(query)),"Spacing repair replaced original wording");
            check(result.results.get(0).reasons.stream().anyMatch(r->r.contains("spacing repaired")),
                "Spacing repair was not disclosed in result evidence");
            check(!result.results.get(0).match.phrase,"A spacing-repaired formulation became an exact original quotation");
        }
        check(spacing.search("notable",10).variants.stream().noneMatch(v->v.spacingRepaired),
            "Spacing repair silently introduced a negation");
        check(spacing.search("blockchain spaceship",10).results.isEmpty(),
            "Compound spacing repair accepted only the unrelated supported half of a query");

        List<String> query=TextMatch.tokens("rare anchor cluster");
        TextMatch compact=TextMatch.compare(query,TextMatch.tokens("rare "+"filler ".repeat(40)+"anchor cluster rare"),
            Collections.emptyMap(),Collections.emptyMap());
        check(compact.proximity==1&&!compact.phrase&&compact.matched==3,
            "An early isolated occurrence hid a later compact reordered match");
        List<String> noisy=TextMatch.tokens("alpha beta gamma delta epsilon zeta theta iota kappa lambda anchor cluster mu nu xi omicron");
        Map<String,Double> weights=new HashMap<>();for(String word:noisy)weights.put(word,2.);
        TextMatch sparse=TextMatch.compare(noisy,TextMatch.tokens("anchor cluster"),Collections.emptyMap(),weights);
        check(sparse.accepted&&sparse.band==TextMatch.Band.LOW&&sparse.coverage<.18,
            "Two adjacent rare literal anchors disappeared inside noisy remembered text");
        List<String> negative=new ArrayList<>(noisy);negative.add("not");
        check(!TextMatch.compare(negative,TextMatch.tokens("anchor cluster"),Collections.emptyMap(),weights).accepted,
            "Sparse anchor recovery discarded an unmatched negative");
        TextMatch distant=TextMatch.compare(noisy,TextMatch.tokens("anchor "+"filler ".repeat(30)+"cluster"),Collections.emptyMap(),weights);
        check(!distant.accepted,"Two distant weak words opened the sparse anchor gate");

        boolean cancelled=false;Thread.currentThread().interrupt();
        try{LongQuery.plan("unrelated memory ".repeat(1000));}catch(CancellationException expected){cancelled=true;}finally{Thread.interrupted();}
        check(cancelled,"Long-query planning ignored cancellation");
        HadithSearchPlan pair=HadithSearchPlan.exactTerms(HadithQuery.parse("Bukhari الاعمال بالنيات"));
        check(pair.where.contains("HAVING count(DISTINCT st.token)=2")&&pair.args.containsAll(Arrays.asList("الاعمال","بالنيات","bukhari")),
            "Short Hadith intersection lost literal terms or collection scope");
        return checks;
    }

    private static void attachedNegatives(){
        // These are search-input adversaries, never additions to the source corpus. The two
        // predicates below are present in Q4:29 and Q2:54 respectively; a missing negative must
        // not be excused by the ordinary partial-word recall gate.
        List<String> predicate=TextMatch.tokens("تقتلوا أنفسكم");
        for(String particle:Arrays.asList("لا","لم","لن","ليس","ليست","غير","دون")){
            for(String prefix:Arrays.asList("و","ف")){
                String joined=prefix+particle;
                check(TextMatch.negative(joined),"Joined Arabic negative is unprotected: "+joined);
                List<String> query=TextMatch.tokens(joined+" تقتلوا أنفسكم");
                check(!TextMatch.compare(query,predicate,Collections.emptyMap(),Collections.emptyMap()).accepted,
                    "An unmatched joined negative disappeared: "+joined);
                check(TextMatch.compare(query,query,Collections.emptyMap(),Collections.emptyMap()).phrase,
                    "Protecting joined negation changed literal source evidence: "+joined);
            }
        }
        for(String lexical:Arrays.asList("ولد","ولاة","ولادة","ولكن","فلاح","فراش","وما","فما"))
            check(!TextMatch.negative(lexical),"A lexical prefix or ambiguous ما was blanket-classified as negation: "+lexical);
        Map<String,List<String>> unsafe=Collections.singletonMap("ولا",Collections.singletonList("ولو"));
        check(!TextMatch.compare(TextMatch.tokens("ولا تقتلوا أنفسكم"),TextMatch.tokens("ولو تقتلوا أنفسكم"),unsafe,Collections.emptyMap()).accepted,
            "An explicit negative was repaired into a nonnegative word");
        check(TextMatch.distance("ولا","ولو",1)>1&&TextMatch.distance("فلا","فلو",1)>1,
            "Ordinary spelling repair changed a protected joined negative");
        for(String queryParticle:Arrays.asList("لا","ولا","فلا"))for(String sourceParticle:Arrays.asList("لا","ولا","فلا")){
            TextMatch match=TextMatch.compare(TextMatch.tokens(queryParticle+" تقربوا الزنا"),
                TextMatch.tokens(sourceParticle+" تقربوا الزنا"),Collections.emptyMap(),Collections.emptyMap());
            check(match.accepted&&match.matched==3,"The same witnessed negative particle lost conjunction-form recall");
            check(queryParticle.equals(sourceParticle)?match.exact==3&&match.phrase:match.exact==2&&!match.phrase,
                "A joined-negative retrieval variant became an exact original quotation");
        }
        check(!TextMatch.compare(TextMatch.tokens("ولم تقربوا الزنا"),TextMatch.tokens("ولا تقربوا الزنا"),
            Collections.emptyMap(),Collections.emptyMap()).accepted,"Distinct negative particles were conflated");
        check(!TextMatch.compare(TextMatch.tokens("ولا تقربوا الزنا"),TextMatch.tokens("لم تقربوا الزنا"),
            Collections.singletonMap("ولا",Collections.singletonList("لم")),Collections.emptyMap()).accepted,
            "An explicit alternative bypassed Arabic negative-particle identity");
        check(!TextMatch.compare(TextMatch.tokens("ولا ولا تقربوا"),TextMatch.tokens("ولا تقربوا"),
            Collections.emptyMap(),Collections.emptyMap()).accepted,"One source negative satisfied two query positions");
    }

    private static void longNegativeContexts(){
        String remembered="زززز زززز ولا الاعمال بالنيات "+"زززز ".repeat(8);
        for(String probe:HadithRecallQuery.plan(remembered).probes){
            List<String> words=TextMatch.tokens(probe);
            check(!words.contains("الاعمال")||words.contains("ولا"),
                "A Hadith window clipped the immediately preceding negative");
            check(words.size()<=HadithRecallQuery.DIRECT_TOKENS,"Protected Hadith context exceeded its direct-query budget");
        }
        for(int predicateAt:new int[]{558,560,562}){
            String raw="زززز ".repeat(110)+" ".repeat(predicateAt-554)+"ولا تقتلوا أنفسكم "+"زززز ".repeat(35);
            Set<String> original=new HashSet<>(TextMatch.tokens(raw));
            for(String probe:LongQuery.plan(raw).windows){
                List<String> words=TextMatch.tokens(probe);
                check(original.containsAll(words),"A character-window boundary invented partial original tokens");
                check(!words.contains("تقتلوا")||words.contains("ولا"),
                    "A Quran character window clipped its predicate's adjacent negative");
            }
        }
        String repeated="لا alpha لا beta "+"filler ".repeat(70);
        for(String probe:LongQuery.plan(repeated).windows){
            List<String> words=TextMatch.tokens(probe);
            if(words.containsAll(Arrays.asList("alpha","beta")))
                check(Collections.frequency(words,"لا")==2,"Compaction collapsed two distinct negative source occurrences");
        }
        check(LongQuery.plan("a".repeat(5000)).windows.isEmpty(),
            "An unsupported giant token was split into invented query words");
        Map<String,Double> rarity=new HashMap<>();rarity.put("alpha",5.);rarity.put("beta",4.);rarity.put("gamma",3.);
        for(String negative:Arrays.asList("لا","नहीं")){
            List<String> original=TextMatch.tokens(negative+" alpha filler "+negative+" beta gamma");
            List<String> probe=TextMatch.tokens(HadithRecallQuery.globalProbe(original,rarity));
            check(Collections.frequency(probe,negative)==2&&probe.size()<=HadithRecallQuery.DIRECT_TOKENS,
                "Global compaction lost distinct negative positions or an out-of-vocabulary context");
            check(!TextMatch.compare(probe,TextMatch.tokens(negative+" alpha beta gamma"),Collections.emptyMap(),Collections.emptyMap()).accepted,
                "One source negative satisfied two independently retained query occurrences");
        }
        List<String> separate=TextMatch.tokens(HadithRecallQuery.globalProbe(TextMatch.tokens("لا filler alpha beta gamma"),rarity));
        check(!separate.contains("لا")&&separate.containsAll(Arrays.asList("alpha","beta","gamma")),
            "Compacted adjacency attached an unrelated earlier negative to independent anchors");
        rarity.put("anchor",9.);
        List<String> overflow=TextMatch.tokens(HadithRecallQuery.globalProbe(TextMatch.tokens("لا ".repeat(12)+"anchor alpha beta gamma"),rarity));
        check(!overflow.contains("anchor")&&overflow.containsAll(Arrays.asList("alpha","beta","gamma")),
            "An over-budget protected group fell back to its bare positive anchor");
        check(HadithRecallQuery.plan("لا ".repeat(22)+"predicate").probes.isEmpty(),
            "A context-only negative run consumed a probe when its predicate could not fit");
        check(LongQuery.plan("لا ".repeat(70)).windows.isEmpty(),"Long compaction emitted context-only negative probes");
    }
}
