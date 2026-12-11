package com.aaris.quran.core;

import java.util.*;

/**
 * Small, explicit concept hints for searching the unchanged Arabic Hadith corpus.
 * These are retrieval groups, never translations, quotations, or religious conclusions.
 */
public final class HadithTopicQuery {
    private HadithTopicQuery() {}
    public static final int MAX_GROUPS=6,MAX_ARABIC_FORMS=48;
    private static final Set<String> REQUEST_WORDS=new HashSet<>(Arrays.asList(
        "hadith","hadeeth","hadees","hadiths","हदीस","हदीसें","हदीसे","हदीथ",
        "about","regarding","related","बारे","संबंधित","वाली","वाले","वाला"
    ));
    // Deliberate subject categories, not word-length or corpus-frequency guesses. Broad
    // entities such as prophet/nabi need another topic; a concrete subject can stand alone.
    private static final Set<String> SINGLE_TOPICS=new HashSet<>(Arrays.asList(
        "prayer","fasting","patience","intention","intentions","deeds","actions",
        "charity","almsgiving","pilgrimage","ablution","supplication","forgiveness",
        "parents","mother","father","kindness","mercy","faith","mosque","qibla"
    ));
    public static final class Group {
        public final String original;
        public final List<String> arabic;
        private Group(String original,List<String> arabic){this.original=original;this.arabic=Collections.unmodifiableList(arabic);}
    }
    public static final class Plan {
        public final List<Group> groups;
        public final boolean eligible;
        private Plan(List<Group> groups){this.groups=Collections.unmodifiableList(groups);eligible=!groups.isEmpty();}
    }
    private static Plan empty(){return new Plan(Collections.emptyList());}
    public static Plan plan(String raw){
        if(raw==null||raw.length()>512)return empty();
        List<String> original=TextMatch.tokens(raw);
        if(original.size()>40)return empty();
        for(String token:original){
            cancelled();
            // A noun-topic dictionary cannot ground a negative assertion or a quantity.
            if(TextMatch.negative(token)||token.codePoints().anyMatch(Character::isDigit))return empty();
        }
        List<Group> groups=new ArrayList<>();Set<String> distinct=new HashSet<>();boolean bridged=false;
        List<String> focused=MeaningSearch.focusTokens(MeaningSearch.requestTokens(original));
        for(int index=0;index<focused.size();index++){
            String token=focused.get(index);
            // Curated multiword concepts such as माता पिता are one group, not two
            // assertions satisfied by the same Arabic parents token.
            for(int length=Math.min(3,focused.size()-index);length>=2;length--){
                String joined=String.join(" ",focused.subList(index,index+length));
                if(!MeaningSearch.alternatives(joined).isEmpty()){token=joined;index+=length-1;break;}
            }
            cancelled();if(REQUEST_WORDS.contains(token))continue;
            TreeSet<String> arabic=new TreeSet<>();
            if(arabicToken(token))arabic.add(token);
            for(String alias:MeaningSearch.alternatives(token))if(arabicToken(alias)&&!TextMatch.negative(alias))arabic.add(alias);
            // Unknown content cannot be silently dropped to turn any sentence into a topic.
            if(arabic.isEmpty())return empty();
            if(!Arabic.hasArabic(token))bridged=true;
            String identity=String.join(" ",arabic);
            if(distinct.add(identity))groups.add(new Group(token,new ArrayList<>(arabic)));
            if(groups.size()>MAX_GROUPS)return empty();
        }
        boolean substantive=groups.size()==1&&(SINGLE_TOPICS.contains(groups.get(0).original)
            ||MeaningSearch.alternatives(groups.get(0).original).stream().anyMatch(SINGLE_TOPICS::contains));
        return bridged&&(groups.size()>=2||substantive)?new Plan(groups):empty();
    }
    private static boolean arabicToken(String value){
        return value!=null&&!value.isEmpty()&&value.indexOf(' ')<0&&Arabic.hasArabic(value)
            &&value.codePoints().allMatch(cp->Character.UnicodeScript.of(cp)==Character.UnicodeScript.ARABIC
                ||Character.getType(cp)==Character.NON_SPACING_MARK);
    }
    /** Finite grammatical candidates; a caller must intersect these with its source vocabulary. */
    public static List<String> vocabularyCandidates(Group group){
        LinkedHashSet<String> candidates=new LinkedHashSet<>(group.arabic);
        // Keep an entire curated plural/lexical form intact. Only add ordinary attached
        // conjunctions/articles; root stemming and arbitrary spelling repair are excluded.
        for(String word:group.arabic)for(String stem:Arabic.lightForms(word)){
            cancelled();
            for(String prefix:Arrays.asList("","ال","و","ف","وال","فال","ب","بال","وبال","ل","لل")){
                String form=prefix+stem;
                if(!TextMatch.negative(form)&&Arabic.lightFormRelated(word,form))candidates.add(form);
                if(candidates.size()>=256)return new ArrayList<>(candidates);
            }
        }
        return new ArrayList<>(candidates);
    }
    private static void cancelled(){if(Thread.currentThread().isInterrupted())throw new java.util.concurrent.CancellationException();}
}
