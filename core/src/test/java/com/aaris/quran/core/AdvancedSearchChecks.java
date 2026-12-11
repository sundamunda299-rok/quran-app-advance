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
}
