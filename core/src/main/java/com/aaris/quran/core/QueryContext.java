package com.aaris.quran.core;

import java.util.*;

/** Bounded query-only context. Indices always refer to the original, uncompressed token list. */
final class QueryContext {
    private QueryContext() {}

    /** A predicate and its immediately preceding negative run fit together or are omitted together. */
    static int start(List<String> words,int anchor,int budget){
        int from=anchor;
        while(from>0&&TextMatch.negative(words.get(from-1))){
            if(anchor-from+1>=budget)return -1;
            from--;
        }
        return from;
    }

    static List<Integer> select(List<String> words,List<Integer> ranked,int budget){
        SortedSet<Integer> selected=new TreeSet<>();
        for(int anchor:ranked){
            if(Thread.currentThread().isInterrupted())throw new java.util.concurrent.CancellationException();
            int from=start(words,anchor,budget);if(from<0)continue;
            int cost=0;for(int at=from;at<=anchor;at++)if(!selected.contains(at))cost++;
            if(selected.size()+cost>budget)continue;
            // Deduplicate overlapping positions, never separate occurrences of the same negative.
            for(int at=from;at<=anchor;at++)selected.add(at);
        }
        return new ArrayList<>(selected);
    }
}
