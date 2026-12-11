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
    private static final class LocalTopic {
        final List<String> arabic;
        LocalTopic(String words){arabic=Collections.unmodifiableList(new ArrayList<>(new TreeSet<>(TextMatch.tokens(words))));}
    }
    // These small source-word families belong to the Arabic Hadith topic lane only. They
    // neither translate a narration nor change Quran literal/translation matching.
    private static final LocalTopic BROTHER=new LocalTopic("أخ أخيه لأخيه أخاه أخوه أخوك أخاك أخيك الأخ إخوة إخوان");
    private static final LocalTopic SELF=new LocalTopic("نفس نفسه لنفسه نفسك لنفسك الأنفس أنفسهم");
    private static final LocalTopic LOVE=new LocalTopic("يحب أحب محبة المحبة يحبون تحب تحبون أحبه");
    private static final Map<String,LocalTopic> LOCAL_TOPICS=new HashMap<>();
    private static final Set<String> WISH_FORMS=new HashSet<>(Arrays.asList(
        "चाहो","चाहते","चाहने","चाहता","chaho","chahte","chahne","chahta","want","wants","wish","wishes"
    ));
    private static final Set<String> HADITH_SOURCES=new HashSet<>(Arrays.asList(
        "hadith","hadeeth","hadees","hadiths","हदीस","हदीसें","हदीसे","हदीथ"
    ));
    static {
        local(BROTHER,"भाई","भाइयों","bhai","brother","brothers");
        local(SELF,"खुद","ख़ुद","स्वयं","khud","swayam","self","oneself","yourself","himself");
        local(LOVE,"प्यार","प्रेम","मोहब्बत","मुहब्बत","pyar","pyaar","prem","mohabbat","muhabbat","love","loves","loving");
    }
    private static void local(LocalTopic topic,String... aliases){
        for(String alias:aliases)LOCAL_TOPICS.put(TextMatch.normalize(alias),topic);
    }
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
        List<String> focused=MeaningSearch.focusTokens(MeaningSearch.requestTokens(topicWords(original)));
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
            LocalTopic local=LOCAL_TOPICS.get(token);if(local!=null)arabic.addAll(local.arabic);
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
    /** Closed conversational frames leave every unknown noun, number and negative intact. */
    private static List<String> topicWords(List<String> original){
        List<String> words=new ArrayList<>(original);
        // Only a demonstrative inside a complete Hadith request prefix is instruction text.
        // Keep the source/action tokens so the existing request parser still owns the frame.
        int first=0;
        if(!words.isEmpty()&&Arrays.asList("मुझे","mujhe","please","कृपया").contains(words.get(0)))first++;
        if(first+2<words.size()&&Arrays.asList("वह","वो","वही","woh","wo","wahi").contains(words.get(first))
                &&HADITH_SOURCES.contains(words.get(first+1))&&MeaningSearch.requestAction(words.get(first+2)))words.remove(first);

        if(hasConcept(words,"deeds")&&hasConcept(words,"intention")){
            // हिसाब remains substantive outside these complete connectors. The bridge is
            // restricted to the already grounded deeds + intentions topic family.
            words=removePhrases(words,"के हिसाब से","ke hisab se","ke hisaab se","के अनुसार","ke anusar","के मुताबिक","ke mutabik",
                "पर निर्भर है","par nirbhar hai","होते हैं","होता है","hote hain","hota hai");
        }
        boolean brother=hasLocal(words,BROTHER),self=hasLocal(words,SELF)
            ||hasPhrase(words,"अपने लिए")||hasPhrase(words,"apne liye");
        boolean wish=hasLocal(words,LOVE);for(String token:words)if(WISH_FORMS.contains(token))wish=true;
        if(brother&&self&&wish){
            // चाहो can mean a general request. It becomes the love/wish topic only in this
            // explicit brother + self relation, backed by all three Arabic word families.
            words=replacePhrase(words,"अपने भाई के लिए","brother");
            words=replacePhrase(words,"apne bhai ke liye","brother");
            words=replacePhrase(words,"भाई के लिए","brother");
            words=replacePhrase(words,"bhai ke liye","brother");
            words=replacePhrase(words,"अपने लिए","self");
            words=replacePhrase(words,"apne liye","self");
            words=replacePhrase(words,"खुद के लिए","self");
            words=replacePhrase(words,"ख़ुद के लिए","self");
            words=replacePhrase(words,"khud ke liye","self");
            words=removePhrases(words,"को कहा गया है","ko kaha gaya hai","होते हैं","होता है","hote hain","hota hai");
            boolean comparison=words.contains("वही")&&words.contains("जो")||words.contains("wahi")&&words.contains("jo");
            List<String> reduced=new ArrayList<>();
            for(int i=0;i<words.size();i++){
                String token=words.get(i),next=i+1<words.size()?words.get(i+1):"";
                if(comparison&&(Arrays.asList("वही","जो","wahi","jo").contains(token)
                    ||"भी".equals(token)&&"वही".equals(next)||"bhi".equals(token)&&"wahi".equals(next)))continue;
                reduced.add(WISH_FORMS.contains(token)?"love":token);
            }
            words=reduced;
        }
        return words;
    }
    private static boolean hasConcept(List<String> words,String concept){
        for(String word:words)if(word.equals(concept)||MeaningSearch.alternatives(word).contains(concept))return true;
        return false;
    }
    private static boolean hasLocal(List<String> words,LocalTopic topic){
        for(String word:words)if(LOCAL_TOPICS.get(word)==topic)return true;return false;
    }
    private static boolean hasPhrase(List<String> words,String phrase){return Collections.indexOfSubList(words,TextMatch.tokens(phrase))>=0;}
    private static List<String> removePhrases(List<String> words,String... phrases){
        List<String> out=words;for(String phrase:phrases)out=replacePhrase(out,phrase,null);return out;
    }
    private static List<String> replacePhrase(List<String> words,String phrase,String replacement){
        List<String> pattern=TextMatch.tokens(phrase),out=new ArrayList<>();
        for(int i=0;i<words.size();){
            cancelled();
            if(i+pattern.size()<=words.size()&&words.subList(i,i+pattern.size()).equals(pattern)){
                if(replacement!=null)out.add(replacement);i+=pattern.size();
            }else out.add(words.get(i++));
        }
        return out;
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
