package com.aaris.quran;

import android.content.Context;
import com.aaris.quran.core.*;
import java.io.File;
import java.sql.*;
import java.util.*;

/** Original source fields independently bound phrase proof; generated hints only aid retrieval. */
public final class FieldBoundaryRuntimeChecks {
    private static int checks;
    private static final List<String> failures=new ArrayList<>();
    private static void check(boolean value,String message){checks++;if(!value)failures.add(message);}
    private static Set<String> ids(SearchEngine.Response response){
        Set<String> found=new HashSet<>();for(SearchEngine.Result result:response.results)found.add(result.ayah.id);return found;
    }
    private static SearchEngine.Result result(SearchEngine.Response response,String id){
        for(SearchEngine.Result hit:response.results)if(hit.ayah.id.equals(id))return hit;return null;
    }
    private static List<String> sourceFields(File assets,ContentStore content,TranslationStore translations,String id)throws Exception{
        // Read individual archived columns, never buildSearch/searchText or their packed hints.
        List<String> fields=new ArrayList<>();Ayah ayah=content.ayah(id);if(ayah!=null)fields.add(ayah.arabic);
        try(Connection db=DriverManager.getConnection("jdbc:sqlite:file:"+new File(assets,"quran.sqlite").getAbsolutePath()+"?mode=ro");
            PreparedStatement query=db.prepareStatement("SELECT gloss_en,gloss_hi,gloss_ur,transliteration FROM word WHERE ayah_id=? ORDER BY position")){
            query.setString(1,id);
            try(ResultSet words=query.executeQuery()){
                while(words.next())for(int column=1;column<=4;column++)if(words.getString(column)!=null)fields.add(words.getString(column));
            }
        }
        try(Connection db=DriverManager.getConnection("jdbc:sqlite:file:"+new File(assets,"translations.sqlite").getAbsolutePath()+"?mode=ro");
            PreparedStatement query=db.prepareStatement("SELECT text FROM translation WHERE ayah_id=? ORDER BY edition_id")){
            query.setString(1,id);
            try(ResultSet editions=query.executeQuery()){while(editions.next())fields.add(editions.getString(1));}
        }
        String authored=translations.easyHindi.text(id);if(authored!=null)fields.add(authored);
        return fields;
    }
    private static boolean phraseInField(List<String> fields,String query){
        List<String> wanted=TextMatch.tokens(query);
        if(wanted.isEmpty())return false;
        for(String field:fields)if(Collections.indexOfSubList(TextMatch.tokens(field),wanted)>=0)return true;
        return false;
    }
    private static Set<String> sourceWords(List<String> fields){
        Set<String> words=new HashSet<>();for(String field:fields)words.addAll(TextMatch.tokens(field));return words;
    }
    private static boolean literalField(List<String> fields,String query){
        Map<String,Integer> wanted=new HashMap<>();for(String word:TextMatch.tokens(query))wanted.merge(word,1,Integer::sum);
        for(String field:fields){
            Map<String,Integer> available=new HashMap<>();for(String word:TextMatch.tokens(field))available.merge(word,1,Integer::sum);
            boolean complete=true;for(Map.Entry<String,Integer> word:wanted.entrySet())if(available.getOrDefault(word.getKey(),0)<word.getValue()){complete=false;break;}
            if(complete)return true;
        }
        return false;
    }
    private static boolean orderedInField(List<String> fields,String query){
        List<String> wanted=TextMatch.tokens(query);if(wanted.isEmpty())return false;
        for(String field:fields){
            int next=0;for(String word:TextMatch.tokens(field))if(word.equals(wanted.get(next))&&++next==wanted.size())return true;
        }
        return false;
    }
    private static void originalSource(ContentStore content,SearchEngine.Result hit,String query){
        Ayah original=content.ayah(hit.ayah.id);
        check(original!=null&&original.arabic.equals(hit.ayah.arabic)&&original.sha256.equals(hit.ayah.sha256)
            &&References.sha256(hit.ayah.arabic).equals(hit.ayah.sha256),"Field-aware retrieval changed original source: "+query);
    }
    public static void main(String[] args)throws Exception{
        checks=0;failures.clear();File assets=new File(args[0]);Context context=new Context(assets,new File(args[1]));
        try(ContentStore content=new ContentStore(context);TranslationStore translations=new TranslationStore(context)){
            SearchEngine engine=content.buildSearch(translations);
            Map<String,List<String>> fields=new HashMap<>();
            fields.put("Q:1:3",sourceFields(assets,content,translations,"Q:1:3"));
            fields.put("Q:4:29",sourceFields(assets,content,translations,"Q:4:29"));
            List<FederatedSearch.Entry> seamEvidence=new ArrayList<>();
            String[][] seams={
                {"gracious बहुत","Q:1:3"},
                {"merciful निहायत","Q:1:3"},
                {"है جو","Q:1:3"},
                {"merciful 3 the entirely","Q:1:3"},
                {"رحم والا بڑا مہربان","Q:1:3"},
                {"not और","Q:4:29"}
            };
            for(String[] fixture:seams){
                String query=fixture[0],id=fixture[1];List<String> original=fields.get(id);
                check(!phraseInField(original,query),"The artificial-seam fixture became a real source phrase: "+query);
                check(sourceWords(original).containsAll(TextMatch.tokens(query)),"Every seam word needs a real source witness: "+query);
                SearchEngine.Response response=engine.search(query,6236);SearchEngine.Result hit=result(response,id);
                check(hit!=null,"Separating source fields lost complete unordered recall: "+query);if(hit==null)continue;
                check(response.query.equals(query),"Boundary handling replaced the user's query: "+query);
                check(hit.match.matched==hit.match.total&&hit.match.exact==hit.match.total,
                    "Real words in separate fields lost complete literal coverage: "+query);
                check(hit.match.band==TextMatch.Band.HIGH&&!hit.meaning&&!hit.pronunciation,
                    "Real cross-field words were incorrectly downgraded to semantic/phonetic evidence: "+query);
                check(!hit.match.phrase&&!hit.match.explanation().contains("Exact phrase"),
                    "Independent source fields invented an exact phrase: "+query);
                if(!literalField(original,query))check(hit.match.continuity==0&&hit.match.proximity==0,
                    "Unrelated source fields invented sequence/proximity evidence: "+query);
                if(!orderedInField(original,query))check(hit.match.continuity<1&&!hit.match.explanation().contains("Query order preserved"),
                    "A field seam claimed a source word order that no original field contains: "+query);
                originalSource(content,hit,query);
                if(id.equals("Q:1:3"))seamEvidence.add(new FederatedSearch.Entry(response,hit,0));
                List<String> reverse=new ArrayList<>(TextMatch.tokens(query));Collections.reverse(reverse);
                String reordered=String.join(" ",reverse);SearchEngine.Response reversed=engine.search(reordered,6236);
                SearchEngine.Result reverseHit=result(reversed,id);
                check(reverseHit!=null&&reverseHit.match.matched==reverseHit.match.total&&reverseHit.match.exact==reverseHit.match.total,
                    "Field boundaries lost shuffled complete source words: "+reordered);
                check(ids(response).equals(ids(reversed)),"Field boundaries changed the source ID set when words were shuffled: "+query);
                System.out.println("Actual field seam: "+query+" -> "+id+"; exact="+hit.match.exact+"/"+hit.match.total+"; phrase="+hit.match.phrase);
            }

            FederatedSearch.Entry literalEvidence=null;
            for(String query:Arrays.asList("the most gracious","the most merciful","the entirely merciful",
                    "असीम दया वाला","निहायत रहम करने वाला","بڑا مہربان نہایت رحم والا","الرحمن الرحيم")){
                check(phraseInField(fields.get("Q:1:3"),query),"Within-field fixture lost its original phrase witness: "+query);
                SearchEngine.Response response=engine.search(query,6236);SearchEngine.Result hit=result(response,"Q:1:3");
                check(hit!=null,"A real original phrase disappeared: "+query);if(hit==null)continue;
                check(hit.match.phrase&&hit.match.exact==hit.match.total&&hit.match.band==TextMatch.Band.HIGH
                    &&!hit.meaning&&!hit.pronunciation,"A genuine within-field phrase lost its proof: "+query);
                originalSource(content,hit,query);
                if(query.equals("the most gracious"))literalEvidence=new FederatedSearch.Entry(response,hit,0);
            }
            check(literalEvidence!=null,"Missing actual literal phrase comparator control");
            if(literalEvidence!=null)for(FederatedSearch.Entry seam:seamEvidence){
                check(FederatedSearch.ORDER.compare(literalEvidence,seam)<0&&FederatedSearch.ORDER.compare(seam,literalEvidence)>0,
                    "A field seam competes as an equally proven phrase: "+seam.query);
            }

            for(String[] pair:new String[][]{
                    {"compassionate merciful","merciful compassionate"},
                    {"दयावान् वाला","वाला दयावान्"},
                    {"بڑا والا","والا بڑا"}}){
                String ordered=pair[0],reversed=pair[1];List<String> original=fields.get("Q:1:3");
                check(literalField(original,ordered)&&orderedInField(original,ordered)&&!phraseInField(original,ordered),
                    "Ordered-with-gaps control requires a real single-field sequence: "+ordered);
                check(literalField(original,reversed)&&!orderedInField(original,reversed),
                    "Reversed control unexpectedly has a real ordered source witness: "+reversed);
                SearchEngine.Response forward=engine.search(ordered,6236),backward=engine.search(reversed,6236);
                SearchEngine.Result forwardHit=result(forward,"Q:1:3"),backwardHit=result(backward,"Q:1:3");
                check(forwardHit!=null&&backwardHit!=null,"Source-field allocation lost one order of real words: "+ordered);
                if(forwardHit==null||backwardHit==null)continue;
                check(forwardHit.match.exact==forwardHit.match.total&&backwardHit.match.exact==backwardHit.match.total
                    &&forwardHit.match.band==TextMatch.Band.HIGH&&backwardHit.match.band==TextMatch.Band.HIGH,
                    "A real reordered same-field memory lost its full lexical band: "+ordered);
                check(!forwardHit.match.phrase&&forwardHit.match.continuity==1&&forwardHit.match.proximity>0&&forwardHit.match.proximity<1,
                    "A true ordered source span lost its supported gap/sequence evidence: "+ordered);
                check(!backwardHit.match.phrase&&backwardHit.match.continuity<1&&backwardHit.match.proximity>0,
                    "A reversed source span acquired a fabricated word order or lost real proximity: "+reversed);
                check(ids(forward).equals(ids(backward)),"Source-field preference changed shuffled source reachability: "+ordered);
                originalSource(content,forwardHit,ordered);originalSource(content,backwardHit,reversed);
            }

            String shadowQuery="atyant dayavan asim";
            Set<String> originals=sourceWords(fields.get("Q:1:3"));
            check(!phraseInField(fields.get("Q:1:3"),shadowQuery)
                &&Collections.disjoint(originals,TextMatch.tokens(shadowQuery)),"Generated-Hindi fixture must have no literal archived-word witness");
            SearchEngine.Response shadowResponse=engine.search(shadowQuery,6236);SearchEngine.Result shadow=result(shadowResponse,"Q:1:3");
            check(shadow!=null,"Generated Hinglish hints no longer retrieve the original source");
            if(shadow!=null){
                check(shadow.match.matched==shadow.match.total,"Derived hints lost their supported word coverage");
                check(!shadow.match.phrase&&shadow.match.exact==0&&(shadow.meaning||shadow.pronunciation),
                    "Generated Hinglish was labeled as literal original-source wording");
                check(!shadow.match.explanation().contains("Exact phrase"),"Generated hints retained an exact-quotation explanation");
                originalSource(content,shadow,shadowQuery);
                if(literalEvidence!=null)check(FederatedSearch.ORDER.compare(literalEvidence,new FederatedSearch.Entry(shadowResponse,shadow,0))<0,
                    "Generated hint evidence outranked an actual source phrase");
            }
            System.out.println("Original English/Hindi/Urdu/Arabic phrases and generated Hinglish provenance checked");
        }
        if(!failures.isEmpty())throw new AssertionError("Field-boundary failures "+failures.size()+" / "+checks+":\n"+String.join("\n",failures));
        System.out.println("Field-boundary actual-source checks: "+checks+" passed");
    }
}
