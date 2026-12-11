package com.aaris.quran;

import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.BackgroundColorSpan;
import com.aaris.quran.core.SourceText;
import com.aaris.quran.core.TextMatch;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Highlights only attested original characters, never guessed translation/root offsets. */
final class SearchHighlights {
    private SearchHighlights() { }
    static CharSequence marked(String original,String query,int color) {
        if(original==null||original.isEmpty())return "";
        Set<String> keys=new HashSet<>(TextMatch.tokens(query));
        if(keys.isEmpty())return original;
        SpannableString marked=null;
        int previousCodePoint=0,previousUtf16=0;
        for(SourceText.Token token:new SourceText(original).tokens) {
            // Advance from the previous source token, not from offset zero for every word.
            // The latter is quadratic on long vocalized Hadith and splits surrogate offsets
            // if somebody replaces code-point arithmetic with a raw char-index shortcut.
            int start=original.offsetByCodePoints(previousUtf16,token.start-previousCodePoint);
            int end=original.offsetByCodePoints(start,token.end-token.start);
            previousCodePoint=token.end;previousUtf16=end;
            if(keys.contains(TextMatch.normalize(token.key))){
                if(marked==null)marked=new SpannableString(original);
                marked.setSpan(new BackgroundColorSpan(color),start,end,Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            }
        }
        return marked==null?original:marked;
    }
    static String snippet(String original,String query) {
        if(original==null||original.isEmpty())return "";
        SourceText source=new SourceText(original);
        if(source.tokens.size()<=65)return original;
        Set<String> keys=new HashSet<>(TextMatch.tokens(query));
        // Normalize each source token once. Re-normalizing 45 neighbors for every hit
        // made common-word searches perform thousands of regex/Unicode passes per card.
        String[] hits=new String[source.tokens.size()];
        for(int i=0;i<hits.length;i++){
            String key=TextMatch.normalize(source.tokens.get(i).key);
            if(keys.contains(key))hits[i]=key;
        }
        Map<String,Integer> counts=new HashMap<>();
        ArrayDeque<Integer> positions=new ArrayDeque<>();
        int first=0,best=0,bestSpan=Integer.MAX_VALUE;
        for(int i=0;i<source.tokens.size();i++) {
            if(hits[i]!=null){counts.put(hits[i],counts.getOrDefault(hits[i],0)+1);positions.addLast(i);}
            int expired=i-60;
            if(expired>=0&&hits[expired]!=null){
                int remaining=counts.get(hits[expired])-1;
                if(remaining==0)counts.remove(hits[expired]);else counts.put(hits[expired],remaining);
                positions.removeFirst();
            }
            if(positions.isEmpty())continue;
            int span=positions.peekLast()-positions.peekFirst()+1;
            if(counts.size()>best||counts.size()==best&&span<bestSpan){
                best=counts.size();bestSpan=span;
                first=Math.max(0,Math.max(positions.peekFirst()-8,positions.peekLast()-59));
                first=Math.min(first,source.tokens.size()-60);
            }
        }
        int end=Math.min(source.tokens.size(),first+60);
        return (first>0?"… ":"")+source.range(first,end).text+(end<source.tokens.size()?" …":"");
    }
}
