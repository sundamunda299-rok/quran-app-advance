package com.aaris.quran.core;

import java.util.*;

/**
 * Bounded planner for imperfect Hadith memory.
 *
 * Normal short queries stay on the fast exact/fuzzy path. Medium remembered passages are split
 * into overlapping token windows so one wrong or forgotten stretch cannot suppress a correct
 * fragment elsewhere in the query. This is retrieval-only; no text is rewritten for display.
 */
public final class HadithRecallQuery {
    private HadithRecallQuery() {}

    public static final int DIRECT_TOKENS=12;
    private static final int WINDOW_TOKENS=10;
    private static final int WINDOW_STEP=5;
    private static final int MAX_PROBES=8;

    public static final class Plan {
        public final List<String> probes;
        public final boolean segmented;
        public final int sourceTokens,sourceWindows;
        Plan(List<String> probes,boolean segmented,int sourceTokens,int sourceWindows){
            this.probes=Collections.unmodifiableList(new ArrayList<>(probes));
            this.segmented=segmented;this.sourceTokens=sourceTokens;this.sourceWindows=sourceWindows;
        }
    }

    public static Plan plan(String text){
        List<String> tokens=TextMatch.tokens(text);
        if(tokens.isEmpty())return new Plan(Collections.emptyList(),false,0,0);
        if(tokens.size()<=DIRECT_TOKENS)
            return new Plan(Collections.singletonList(String.join(" ",tokens)),false,tokens.size(),1);

        int maxStart=Math.max(0,tokens.size()-WINDOW_TOKENS);
        int sourceWindows=1+(maxStart+WINDOW_STEP-1)/WINDOW_STEP;
        int wanted=Math.min(MAX_PROBES,sourceWindows);
        LinkedHashSet<Integer> starts=new LinkedHashSet<>();
        if(wanted==1)starts.add(0);
        else for(int i=0;i<wanted;i++)
            starts.add((int)Math.round((double)i*maxStart/(wanted-1)));

        List<String> probes=new ArrayList<>();
        for(int start:starts){
            int end=Math.min(tokens.size(),start+WINDOW_TOKENS);
            int protectedStart=QueryContext.start(tokens,start,DIRECT_TOKENS);
            if(protectedStart<0)continue;
            start=protectedStart;end=Math.min(end,start+DIRECT_TOKENS);
            if(end-start<3)continue;
            if(tokens.subList(start,end).stream().allMatch(TextMatch::negative))continue;
            String probe=String.join(" ",tokens.subList(start,end));
            if(!probe.isEmpty()&&!probes.contains(probe))probes.add(probe);
        }
        return new Plan(probes,true,tokens.size(),sourceWindows);
    }

    /** Corpus-attested rarity anchors retain their adjacent context at the original positions. */
    public static String globalProbe(List<String> tokens,Map<String,Double> rarity){
        LinkedHashMap<String,Integer> first=new LinkedHashMap<>();
        for(int i=0;i<tokens.size();i++)if(rarity.containsKey(tokens.get(i)))first.putIfAbsent(tokens.get(i),i);
        if(first.size()<3)return "";
        List<Integer> ranked=new ArrayList<>(first.values());
        ranked.sort(Comparator.comparingDouble((Integer at)->rarity.get(tokens.get(at))).reversed()
            .thenComparingInt(at->at));
        List<Integer> selected=QueryContext.select(tokens,ranked,DIRECT_TOKENS);
        if(selected.size()<3||selected.stream().allMatch(at->TextMatch.negative(tokens.get(at))))return "";
        List<String> out=new ArrayList<>();for(int at:selected)out.add(tokens.get(at));
        return String.join(" ",out);
    }
}
