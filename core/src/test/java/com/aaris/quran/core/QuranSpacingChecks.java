package com.aaris.quran.core;

import java.util.*;

/** Joined Arabic retrieval and polarity regressions using unchanged archived source strings. */
public final class QuranSpacingChecks {
    private static int checks;
    private static void check(boolean value,String message){checks++;if(!value)throw new AssertionError(message);}
    public static void main(String[] args){System.out.println("Quran spacing checks passed: "+run());}
    public static int run(){
        checks=0;
        List<SearchEngine.Document> documents=Arrays.asList(
            new SearchEngine.Document(new Ayah(2,54,"وَإِذْ قَالَ مُوسَىٰ لِقَوْمِهِۦ يَٰقَوْمِ إِنَّكُمْ ظَلَمْتُمْ أَنفُسَكُم بِٱتِّخَاذِكُمُ ٱلْعِجْلَ فَتُوبُوٓا۟ إِلَىٰ بَارِئِكُمْ فَٱقْتُلُوٓا۟ أَنفُسَكُمْ ذَٰلِكُمْ خَيْرٌ لَّكُمْ عِندَ بَارِئِكُمْ فَتَابَ عَلَيْكُمْ ۚ إِنَّهُۥ هُوَ ٱلتَّوَّابُ ٱلرَّحِيمُ","archived-source",60),""),
            new SearchEngine.Document(new Ayah(4,29,"يَٰٓأَيُّهَا ٱلَّذِينَ ءَامَنُوا۟ لَا تَأْكُلُوٓا۟ أَمْوَٰلَكُم بَيْنَكُم بِٱلْبَٰطِلِ إِلَّآ أَن تَكُونَ تِجَٰرَةً عَن تَرَاضٍ مِّنكُمْ ۚ وَلَا تَقْتُلُوٓا۟ أَنفُسَكُمْ ۚ إِنَّ ٱللَّهَ كَانَ بِكُمْ رَحِيمًا","archived-source",521),""),
            new SearchEngine.Document(new Ayah(4,66,"وَلَوْ أَنَّا كَتَبْنَا عَلَيْهِمْ أَنِ ٱقْتُلُوٓا۟ أَنفُسَكُمْ أَوِ ٱخْرُجُوا۟ مِن دِيَٰرِكُم مَّا فَعَلُوهُ إِلَّا قَلِيلٌ مِّنْهُمْ ۖ وَلَوْ أَنَّهُمْ فَعَلُوا۟ مَا يُوعَظُونَ بِهِۦ لَكَانَ خَيْرًا لَّهُمْ وَأَشَدَّ تَثْبِيتًا","archived-source",558),""),
            new SearchEngine.Document(new Ayah(9,36,"إِنَّ عِدَّةَ ٱلشُّهُورِ عِندَ ٱللَّهِ ٱثْنَا عَشَرَ شَهْرًا فِى كِتَٰبِ ٱللَّهِ يَوْمَ خَلَقَ ٱلسَّمَٰوَٰتِ وَٱلْأَرْضَ مِنْهَآ أَرْبَعَةٌ حُرُمٌ ۚ ذَٰلِكَ ٱلدِّينُ ٱلْقَيِّمُ ۚ فَلَا تَظْلِمُوا۟ فِيهِنَّ أَنفُسَكُمْ ۚ وَقَٰتِلُوا۟ ٱلْمُشْرِكِينَ كَآفَّةً كَمَا يُقَٰتِلُونَكُمْ كَآفَّةً ۚ وَٱعْلَمُوٓا۟ أَنَّ ٱللَّهَ مَعَ ٱلْمُتَّقِينَ","archived-source",1270),""),
            new SearchEngine.Document(new Ayah(38,3,"كَمْ أَهْلَكْنَا مِن قَبْلِهِم مِّن قَرْنٍ فَنَادَوا۟ وَّلَاتَ حِينَ مَنَاصٍ","archived-source",3972),""),
            new SearchEngine.Document(new Ayah(112,1,"بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ قُلْ هُوَ ٱللَّهُ أَحَدٌ","archived-source",6221),""));
        SearchEngine engine=new SearchEngine(documents);
        for(String query:Arrays.asList("قلهواللهاحد","قل هوالله احد","قُلْهُوَٱللَّهُأَحَدٌ")){
            SearchEngine.Response response=engine.search(query,30);
            check(!response.results.isEmpty()&&response.results.get(0).ayah.id.equals("Q:112:1"),"Joined source words lost112:1: "+query);
            SearchEngine.Result first=response.results.get(0);
            check(first.match.spacingRepaired&&first.match.verifiedSpacing&&first.match.exact==0&&!first.match.phrase&&first.strength==SearchEngine.Strength.RELATED,
                "Restored spacing must not claim exact original tokens or an exact typed quotation");
            check(response.query.equals(query)&&response.variants.stream().allMatch(variant->variant.original.equals(query)),
                "The original input identity changed during spacing repair");
            check(!first.evidenceQuery.isEmpty()&&compact(first.evidenceQuery).equals(compact(query))
                    &&(" "+TextMatch.normalize(first.ayah.arabic)+" ").contains(" "+first.evidenceQuery+" "),
                "Highlight evidence must be an attested contiguous source-word span with conserved characters");
        }
        for(String query:Arrays.asList("ولاتقتلواانفسكم","ولاتقتلوا انفسكم","ولا تقتلواانفسكم")){
            SearchEngine.Response response=engine.search(query,30);
            check(!response.results.isEmpty()&&response.results.get(0).ayah.id.equals("Q:4:29"),"Joined negative lost its source passage: "+query);
            check(response.results.stream().noneMatch(result->result.ayah.id.equals("Q:2:54")||result.ayah.id.equals("Q:4:66")||result.ayah.id.equals("Q:9:36")),
                "A raw morphology/gloss lane or an unrelated negative bypassed the exact source-span proof: "+query);
            check(response.results.get(0).match.spacingRepaired&&response.results.get(0).evidenceQuery.equals("ولا تقتلوا انفسكم"),
                "Joined-negative evidence must retain the actual negative token and restored source boundaries");
        }
        SearchEngine.Result literal=engine.search("ولا تقتلوا انفسكم",30).results.get(0);
        check(literal.ayah.id.equals("Q:4:29")&&literal.match.phrase&&literal.match.exact==3&&!literal.match.spacingRepaired&&literal.evidenceQuery.isEmpty(),
            "An already spaced exact source phrase must remain literal evidence");
        literal=engine.search("ولات حين مناص",30).results.get(0);
        check(literal.ayah.id.equals("Q:38:3")&&literal.match.phrase&&!literal.match.spacingRepaired,
            "The actual lexical Quran token ولات must not be split into a guessed negative prefix");
        check(engine.search("ولاقلهواللهاحد",30).results.isEmpty(),
            "A manufactured joined negative cannot be dropped to retrieve a positive passage");
        check(engine.search("قلهواللهاحدزززز",30).results.isEmpty(),
            "Full spacing proof must not discard an unsupported suffix");
        check(engine.search("انماالاعمالبالنيات",30).results.isEmpty(),
            "Spacing repair cannot manufacture a Quran match for absent source wording");
        for(SearchEngine.Document document:documents)
            check(engine.search(document.ayah.id,1).results.get(0).ayah.arabic.equals(document.ayah.arabic),
                "Source identity changed while deriving spacing evidence");
        return checks;
    }
    private static String compact(String value){return TextMatch.normalize(value).replace(" ","");}
}
