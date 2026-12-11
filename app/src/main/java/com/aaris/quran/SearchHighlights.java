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
import java.util.List;
import java.util.Set;

/** Highlights only attested original characters, never guessed translation/root offsets. */
final class SearchHighlights {
    private static final int SNIPPET_WORDS=24,SNIPPET_CODE_POINTS=240;
    private static final int CONTEXT_BEFORE=2,CONTEXT_AFTER=6;
    private SearchHighlights() { }
    static CharSequence marked(String original,String query,int color) {
        return marked(original,query,color,false);
    }
    static CharSequence marked(String original,String query,int color,boolean contiguous) {
        if(original==null||original.isEmpty())return "";
        Set<String> keys=new HashSet<>(TextMatch.tokens(query));
        if(keys.isEmpty())return original;
        SourceText source=new SourceText(original);
        int[] span=contiguous?contiguousSpan(source,TextMatch.tokens(query)):null;
        if(contiguous&&span==null)return original;
        SpannableString marked=null;
        int previousCodePoint=0,previousUtf16=0,index=0;
        for(SourceText.Token token:source.tokens) {
            // Advance from the previous source token, not from offset zero for every word.
            // The latter is quadratic on long vocalized Hadith and splits surrogate offsets
            // if somebody replaces code-point arithmetic with a raw char-index shortcut.
            int start=original.offsetByCodePoints(previousUtf16,token.start-previousCodePoint);
            int end=original.offsetByCodePoints(start,token.end-token.start);
            previousCodePoint=token.end;previousUtf16=end;
            if((span==null||index>=span[0]&&index<=span[1])&&keys.contains(TextMatch.normalize(token.key))){
                if(marked==null)marked=new SpannableString(original);
                marked.setSpan(new BackgroundColorSpan(color),start,end,Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            }
            index++;
        }
        return marked==null?original:marked;
    }
    static String snippet(String original,String query) {
        return snippet(original,query,false);
    }
    static String snippet(String original,String query,boolean contiguous) {
        if(original==null||original.isEmpty())return "";
        SourceText source=new SourceText(original);
        if(source.tokens.isEmpty())return original;
        Set<String> keys=new HashSet<>(TextMatch.tokens(query));
        // Query order does not affect the excerpt. Normalize every original token once,
        // then find the most distinct query words inside a bounded, compact source window.
        String[] hits=new String[source.tokens.size()];
        for(int i=0;i<hits.length;i++){
            String key=TextMatch.normalize(source.tokens.get(i).key);
            if(keys.contains(key))hits[i]=key;
        }
        Map<String,Integer> counts=new HashMap<>();
        ArrayDeque<Integer> positions=new ArrayDeque<>();
        int first=0,last=0,best=0,bestSpan=Integer.MAX_VALUE,bestCharacters=Integer.MAX_VALUE;
        int[] witnessed=contiguous?contiguousSpan(source,TextMatch.tokens(query)):null;
        if(witnessed!=null&&fits(source,witnessed[0],witnessed[1])){
            first=witnessed[0];last=witnessed[1];best=keys.size();
        }
        for(int i=0;!contiguous&&i<source.tokens.size();i++) {
            if(hits[i]==null)continue;
            counts.put(hits[i],counts.getOrDefault(hits[i],0)+1);positions.addLast(i);
            while(positions.size()>1&&!fits(source,positions.peekFirst(),i))removeFirst(positions,counts,hits);
            // Earlier repeated occurrences add no coverage and can hide the useful passage.
            while(positions.size()>1&&counts.get(hits[positions.peekFirst()])>1)removeFirst(positions,counts,hits);
            int span=positions.peekLast()-positions.peekFirst()+1;
            int characters=source.tokens.get(i).end-source.tokens.get(positions.peekFirst()).start;
            if(counts.size()>best||counts.size()==best&&(span<bestSpan||span==bestSpan&&characters<bestCharacters)){
                best=counts.size();bestSpan=span;bestCharacters=characters;
                first=positions.peekFirst();last=i;
            }
        }
        if(best==0){
            // A root, translation, or spelling match has no attested literal highlight.
            // Fall back to an honest opening excerpt instead of guessing source offsets.
            while(last+1<source.tokens.size()&&fits(source,0,last+1))last++;
        }else{
            int anchor=first;
            for(int n=0;n<CONTEXT_BEFORE&&first>0;n++){
                if(!fits(source,first-1,last)||source.tokens.get(anchor).start-source.tokens.get(first-1).start>48)break;
                first--;
            }
            for(int n=0;n<CONTEXT_AFTER&&last+1<source.tokens.size();n++){
                if(!fits(source,first,last+1))break;
                last++;
            }
            // A one-token soft-budget exception keeps a source's adjacent negation from
            // disappearing at either excerpt edge. The original token is copied verbatim.
            if(first>0&&negativeEdge(source.tokens.get(first-1).key))first--;
            if(last+1<source.tokens.size()&&negativeEdge(source.tokens.get(last+1).key))last++;
        }
        // Convert only the final code-point boundaries. Whole source tokens include their
        // combining marks; punctuation between them and source-edge punctuation stay intact.
        int start=first==0?0:original.offsetByCodePoints(0,source.tokens.get(first).start);
        int end=last==source.tokens.size()-1?original.length():original.offsetByCodePoints(0,source.tokens.get(last).end);
        return (start>0?"… ":"")+original.substring(start,end)+(end<original.length()?" …":"");
    }
    /** Repaired spacing evidence must point to the same ordered source phrase, not a nearby bag of words. */
    private static int[] contiguousSpan(SourceText source,List<String> query){
        if(query.isEmpty())return null;
        String[] words=new String[source.tokens.size()];
        for(int i=0;i<words.length;i++)words[i]=TextMatch.normalize(source.tokens.get(i).key);
        for(int start=0;start+query.size()<=words.length;start++){
            boolean matched=true;
            for(int j=0;j<query.size();j++)if(!query.get(j).equals(words[start+j])){matched=false;break;}
            if(matched)return new int[]{start,start+query.size()-1};
        }
        return null;
    }
    private static boolean fits(SourceText source,int first,int last){
        return last-first+1<=SNIPPET_WORDS&&source.tokens.get(last).end-source.tokens.get(first).start<=SNIPPET_CODE_POINTS;
    }
    private static boolean negativeEdge(String token){
        String key=TextMatch.normalize(token);
        return TextMatch.negative(key)||key.length()>1&&(key.charAt(0)=='و'||key.charAt(0)=='ف')&&TextMatch.negative(key.substring(1));
    }
    private static void removeFirst(ArrayDeque<Integer> positions,Map<String,Integer> counts,String[] hits){
        String key=hits[positions.removeFirst()];int remaining=counts.get(key)-1;
        if(remaining==0)counts.remove(key);else counts.put(key,remaining);
    }
}
