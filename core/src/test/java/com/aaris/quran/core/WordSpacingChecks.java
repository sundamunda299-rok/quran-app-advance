package com.aaris.quran.core;

import java.util.*;
import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicInteger;

/** Boundary/provenance checks; actual installed corpus cases live in the host runtime checks. */
public final class WordSpacingChecks {
    private static int checks;
    private static void check(boolean ok,String message){checks++;if(!ok)throw new AssertionError(message);}
    public static int run(){
        checks=0;
        Set<String> vocabulary=new HashSet<>(Arrays.asList("انما","الاعمال","بالنيات","ولا","لا","لم","تقتلوا","قتلوا",
            "انفسكم","ولات","ولادة","انسان","الاع","مال","قل","هو","الله","احد"));
        for(String query:Arrays.asList("انماالاعمالبالنيات","انماالاعمال بالنيات","انما الاعمالبالنيات","انما الاع مال بالنيات")){
            List<String> forms=WordSpacing.forms(query,vocabulary::contains,null);
            check(forms.contains("انما الاعمال بالنيات"),"Attested spacing path missing: "+query);
            check(forms.size()<=WordSpacing.MAX_FORMS,"Spacing form budget exceeded");
            for(String form:forms)check(TextMatch.normalize(form).replace(" ","").equals(TextMatch.normalize(query).replace(" ","")),
                "Spacing changed query characters");
            WordSpacing.Evidence evidence=WordSpacing.find(query,TextMatch.tokens("قال انما الاعمال بالنيات وإنما"),vocabulary::contains,null);
            check(evidence!=null&&evidence.query.equals("انما الاعمال بالنيات")&&evidence.start==1&&evidence.end==4,
                "Spacing evidence lost its complete source-word span");
            TextMatch match=TextMatch.compare(evidence.tokens,evidence.tokens,Collections.emptyMap(),Collections.emptyMap()).withSpacingRepair();
            check(match.accepted&&match.spacingRepaired&&match.exact==0&&!match.phrase&&match.explanation().contains("spacing repaired"),
                "Spacing repair claimed literal original evidence");
            check(match.withoutPhrase().spacingRepaired,"Evidence copy lost its spacing provenance");
            TextMatch verified=TextMatch.compare(evidence.tokens,evidence.tokens,Collections.emptyMap(),Collections.emptyMap()).withVerifiedSpacingRepair();
            check(verified.verifiedSpacing&&!verified.phrase&&verified.exact==0&&verified.withoutPhrase().verifiedSpacing,
                "Verified spacing lost source proof or invented literal input evidence");
            check(!match.verifiedSpacing&&TextMatch.compareRank(verified,match)<0&&TextMatch.compareRank(match,verified)>0,
                "Generic spacing was granted the same proof rank as verified source characters");
        }
        check(WordSpacing.find("انماالاعمالبالنيات",TextMatch.tokens("انما بالنيات الاعمال"),vocabulary::contains,null)==null,
            "A reordered source was falsely proved as a contiguous compact phrase");
        check(WordSpacing.find("انماالاعمالبالنيات",TextMatch.tokens("انما الاعمال"),vocabulary::contains,null)==null,
            "Partial source coverage accepted a guessed spacing repair");
        check(WordSpacing.find("انما الاعمال بالنيات",TextMatch.tokens("انما الاعمال بالنيات"),vocabulary::contains,null)==null,
            "An unchanged literal query was labeled spacing-repaired");
        check(WordSpacing.hasJoinedNegative("ولاتقتلوا",vocabulary::contains,null),"An attested joined negative escaped protection");
        check(!WordSpacing.hasJoinedNegative("ولادة",vocabulary::contains,null),"A known lexical word became a negative particle");
        check(WordSpacing.forms("ولاتقتلوا انفسكم",vocabulary::contains,null).contains("ولا تقتلوا انفسكم"),
            "A protected negative split was not recalled");
        check(WordSpacing.forms("ولاتقتلوا انفسكم",vocabulary::contains,null).stream().noneMatch(s->s.startsWith("ولات ")),
            "Another segmentation bypassed the attested negative prefix");
        for(String source:Arrays.asList("تقتلوا انفسكم","ولات قتلوا انفسكم","لا ولات قتلوا انفسكم"))
            check(WordSpacing.find("ولاتقتلوا انفسكم",TextMatch.tokens(source),vocabulary::contains,null)==null,
                "Missing/locality-invalid negative witness accepted: "+source);
        check(WordSpacing.find("ولاتقتلواانفسكم",TextMatch.tokens("ولا تقتلوا انفسكم"),vocabulary::contains,null)!=null,
            "Protected joined input lost its correct source span");
        check(WordSpacing.find("ولادةانسان",TextMatch.tokens("ولادة انسان"),vocabulary::contains,null)!=null,
            "A known lexical prefix in a joined phrase was stripped as negation");
        check(WordSpacing.find("لا لاالاعمالبالنيات",TextMatch.tokens("لالا الاعمال بالنيات"),vocabulary::contains,null)==null,
            "Distinct negative occurrences did not require distinct source witnesses");
        for(String query:Arrays.asList("زز","abc moon","१२३","زززززز","ا".repeat(97),"قل ".repeat(17)))
            check(WordSpacing.forms(query,vocabulary::contains,null).isEmpty(),"Unsupported/over-budget input acquired speculative words: "+query);
        check(WordSpacing.vocabularyCandidates("ا".repeat(96)).size()<=2496,"Indexed vocabulary lookup budget exceeded");
        String longNoise="ولاتقتلوا "+"زز".repeat(48)+" انفسكم";
        check(WordSpacing.vocabularyCandidates(longNoise).isEmpty(),"Whole-phrase spacing escaped its limit");
        List<String> negativeTerms=WordSpacing.negativeVocabularyCandidates(longNoise,null);
        check(negativeTerms.contains("ولاتقتلوا")&&negativeTerms.contains("تقتلوا")&&negativeTerms.size()<=2496,
            "Over-budget surrounding noise disabled bounded negative attestation");
        check(WordSpacing.negativeVocabularyCandidates("لاهم",null).containsAll(Arrays.asList("لاهم","هم")),
            "The spacing minimum disabled short joined-negative attestation");
        TextMatch pronunciation=TextMatch.pronunciation(2,2,.9,1,1).withSpacingRepair();
        check(pronunciation.pronunciation&&pronunciation.spacingRepaired&&pronunciation.explanation().contains("Approximate pronunciation")
            &&!pronunciation.explanation().contains("Contiguous"),"Spacing erased approximate-pronunciation provenance or invented source proof");
        boolean refused=false;
        try{pronunciation.withVerifiedSpacingRepair();}catch(IllegalStateException expected){refused=true;}
        check(refused,"Pronunciation-only evidence became a verified source-spacing phrase");
        refused=false;
        try{TextMatch.compare(Arrays.asList("انما","الاعمال","بالنيات"),Arrays.asList("الاعمال","انما","بالنيات"),
            Collections.emptyMap(),Collections.emptyMap()).withVerifiedSpacingRepair();}catch(IllegalStateException expected){refused=true;}
        check(refused,"A reordered word bag was labeled a verified contiguous source span");
        AtomicInteger calls=new AtomicInteger();boolean cancelled=false;
        try{WordSpacing.forms("انماالاعمالبالنيات",vocabulary::contains,()->{if(calls.incrementAndGet()==4)throw new CancellationException();});}
        catch(CancellationException expected){cancelled=true;}
        check(cancelled,"Spacing planning ignored a cancellation signal");
        cancelled=false;Thread.currentThread().interrupt();
        try{WordSpacing.vocabularyCandidates("انماالاعمالبالنيات");}catch(CancellationException expected){cancelled=true;}finally{Thread.interrupted();}
        check(cancelled,"Spacing vocabulary enumeration ignored interruption");
        return checks;
    }
    public static void main(String[] args){System.out.println("Word spacing checks passed: "+run());}
}
