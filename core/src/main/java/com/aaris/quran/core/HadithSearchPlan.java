package com.aaris.quran.core;

import java.util.*;

/** Indexed retrieval shared by Android and real-SQLite regression checks. */
public final class HadithSearchPlan {
    public static final int CANDIDATE_LIMIT=1200,MAX_ANCHORS=32;
    public static final int MAX_LITERAL_TERMS=HadithRecallQuery.DIRECT_TOKENS;
    public static final String ORDER=" ORDER BY CASE h.collection_id WHEN 'bukhari' THEN 0 WHEN 'muslim' THEN 1 ELSE 2 END,h.collection_id,CAST(h.record_number AS INTEGER),h.record_number,h.id";
    public final String where;
    public final List<String> args;
    private HadithSearchPlan(String where,List<String> args){this.where=where;this.args=Collections.unmodifiableList(args);}
    public static HadithSearchPlan phrase(HadithQuery intent){
        List<String> terms=TextMatch.tokens(intent.text),args=new ArrayList<>();
        // FTS syntax never comes from the raw user input. Search-normalized tokens are quoted.
        args.add("\""+String.join(" ",terms).replace("\"","\"\"")+"\"");
        String where="h.id IN (SELECT hadith_id FROM hadith_fts WHERE hadith_fts MATCH ?)"+intent.scopeSql();
        intent.addScopeArgs(args);return new HadithSearchPlan(where,args);
    }
    /** Exhaustive same-record intersection for a short literal memory, independent of word order. */
    public static HadithSearchPlan exactTerms(HadithQuery intent){
        List<String> original=TextMatch.tokens(intent.text);
        if(original.isEmpty()||original.size()>MAX_LITERAL_TERMS)throw new IllegalArgumentException("One to "+MAX_LITERAL_TERMS+" literal terms required");
        Map<String,Integer> occurrences=new LinkedHashMap<>();for(String term:original)occurrences.merge(term,1,Integer::sum);
        List<String> terms=new ArrayList<>(occurrences.keySet());
        List<String> args=new ArrayList<>(terms);
        String marks=String.join(",",Collections.nCopies(terms.size(),"?"));
        String where="h.rowid IN (SELECT st.hadith_rowid FROM search_token st WHERE st.token IN ("+marks+")"+
            " GROUP BY st.hadith_rowid HAVING count(DISTINCT st.token)="+terms.size()+")";
        if(original.size()!=terms.size()){
            List<String> fts=new ArrayList<>();for(String term:terms)fts.add("\""+term.replace("\"","\"\"")+"\"");
            args.add(String.join(" AND ",fts));
            StringBuilder repeated=new StringBuilder(" AND h.id IN (SELECT hadith_id FROM hadith_fts WHERE arabic MATCH ?");
            // FTS stores the exact search-token normalization, unlike legacy search_ar.
            // Doubling boundaries lets REPLACE count adjacent whole words independently;
            // one occurrence can never satisfy a repeated remembered word.
            String doubled="replace(' '||arabic||' ',' ','  ')";
            for(Map.Entry<String,Integer> occurrence:occurrences.entrySet())if(occurrence.getValue()>1){
                String word=" "+occurrence.getKey()+" ";args.add(word);
                repeated.append(" AND (length(").append(doubled).append(")-length(replace(")
                    .append(doubled).append(",?,'')))>=").append(occurrence.getValue()*word.codePointCount(0,word.length()));
            }
            where+=repeated.append(')').toString();
        }
        where+=intent.scopeSql();
        intent.addScopeArgs(args);return new HadithSearchPlan(where,args);
    }
    /** All concept groups need an attested word in the same source record. */
    public static HadithSearchPlan topics(HadithQuery intent,List<List<String>> groups){
        if(groups.isEmpty()||groups.size()>HadithTopicQuery.MAX_GROUPS)throw new IllegalArgumentException("One to six topic groups required");
        List<String> args=new ArrayList<>(),clauses=new ArrayList<>();
        for(List<String> group:groups){
            if(group.isEmpty()||group.size()>HadithTopicQuery.MAX_ARABIC_FORMS)throw new IllegalArgumentException("Bounded source vocabulary required");
            String marks=String.join(",",Collections.nCopies(group.size(),"?"));
            clauses.add("h.rowid IN (SELECT hadith_rowid FROM search_token WHERE token IN ("+marks+"))");args.addAll(group);
        }
        String where=String.join(" AND ",clauses)+intent.scopeSql();intent.addScopeArgs(args);
        return new HadithSearchPlan(where,args);
    }
    public static HadithSearchPlan candidates(HadithQuery intent,List<String> anchorTerms,Map<String,List<String>> repairs,Map<String,Double> weights){
        return candidates(intent,anchorTerms,repairs,weights,CANDIDATE_LIMIT);
    }
    public static HadithSearchPlan candidates(HadithQuery intent,List<String> anchorTerms,Map<String,List<String>> repairs,Map<String,Double> weights,int candidateLimit){
        int boundedLimit=Math.max(50,Math.min(CANDIDATE_LIMIT,candidateLimit));
        List<String> ranked=new ArrayList<>(new LinkedHashSet<>(anchorTerms));
        ranked.sort(Comparator.comparingDouble((String t)->weights.getOrDefault(t,1.)).reversed().thenComparing(t->t));
        ranked=ranked.subList(0,Math.min(MAX_ANCHORS,ranked.size()));
        List<String> args=new ArrayList<>();Map<String,Double> anchors=new LinkedHashMap<>();
        for(String term:ranked){
            double weight=weights.getOrDefault(term,1.);anchors.merge(term,weight,Math::max);
            for(String repair:repairs.getOrDefault(term,Collections.emptyList()))anchors.merge(repair,weight*.65,Math::max);
        }
        StringBuilder score=new StringBuilder("CASE st.token");
        for(Map.Entry<String,Double> entry:anchors.entrySet()){
            score.append(" WHEN ? THEN ?");args.add(entry.getKey());args.add(Double.toString(entry.getValue()));
        }
        score.append(" ELSE 0 END");
        args.addAll(anchors.keySet());String marks=String.join(",",Collections.nCopies(anchors.size(),"?"));
        String scope=intent.scopeSql();intent.addScopeArgs(args);
        // Rank the compact inverted index first. Never read all 62k full narrations to rank them.
        String ids="SELECT st.hadith_rowid FROM search_token st JOIN hadith h ON h.rowid=st.hadith_rowid WHERE st.token IN ("+marks+")"+scope+
            " GROUP BY st.hadith_rowid ORDER BY sum("+score+") DESC,count(*) DESC,st.hadith_rowid LIMIT "+(boundedLimit+1);
        // Placeholders occur in WHERE before ORDER BY.
        int scoreArgs=anchors.size()*2;
        List<String> ordered=new ArrayList<>(args.subList(scoreArgs,args.size()));ordered.addAll(args.subList(0,scoreArgs));
        return new HadithSearchPlan("h.rowid IN ("+ids+")",ordered);
    }
}
