package com.aaris.quran;

import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import com.aaris.quran.core.HadithTopicQuery;
import com.aaris.quran.core.TextMatch;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

/** Remembered search requests, not translations: every target comes from the installed source. */
public final class HadithNaturalTopicRuntimeChecks {
    private static int assertions;
    private static void check(boolean value,String message){assertions++;if(!value)throw new AssertionError(message);}
    private static final class Source {
        final String id,arabic,sourceRef,sha256;
        Source(Cursor row){id=row.getString(0);arabic=row.getString(1);sourceRef=row.getString(2);sha256=row.getString(3);}
    }
    private static String digest(String source)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(source.getBytes(StandardCharsets.UTF_8)));
    }
    private static Source source(SQLiteDatabase corpus,String collection,String number)throws Exception{
        try(Cursor row=corpus.rawQuery("SELECT id,arabic,source_ref,source_sha256 FROM hadith WHERE collection_id=? AND record_number=?",
                new String[]{collection,number})){
            check(row.moveToFirst(),"Missing independent original-source fixture: "+collection+" "+number);
            Source source=new Source(row);
            check(!row.moveToNext(),"Ambiguous original-source fixture: "+collection+" "+number);
            check(digest(source.arabic).equals(source.sha256),"Original Arabic source hash changed");
            return source;
        }
    }
    private static void positive(HadithStore store,Source expected,String query,int groups)throws Exception{
        HadithTopicQuery.Plan plan=HadithTopicQuery.plan(query);
        check(plan.eligible&&plan.groups.size()==groups,"Closed remembered topic frame was not recognized: "+query);
        SQLiteDatabase.fullRecordsRead.set(0);
        HadithStore.SearchPage page=store.searchPage(query,50,0);
        check(page.query.equals(query),"Remembered topic search rewrote the user's original query");
        check(!page.limited&&SQLiteDatabase.fullRecordsRead.get()<=50,"Remembered topic search escaped source-page bounds");
        HadithStore.Hit target=page.hits.stream().filter(hit->hit.record.id.equals(expected.id)).findFirst().orElse(null);
        check(target!=null,"Witnessed source was absent from the first 50 topic results: "+query);
        check(target.record.arabic.equals(expected.arabic)&&target.record.sourceRef.equals(expected.sourceRef)
            &&digest(target.record.arabic).equals(expected.sha256),"Remembered topic search altered source identity or Arabic");
        for(HadithStore.Hit hit:page.hits){
            check(hit.topic&&!hit.reference&&!hit.selectionOnly&&!hit.match.phrase&&!hit.match.verifiedSpacing,
                "A remembered topic suggestion acquired quotation/reference/spacing proof");
            Set<String> words=new HashSet<>(TextMatch.tokens(hit.record.arabic));
            check(!hit.evidenceQuery.isEmpty()&&words.containsAll(TextMatch.tokens(hit.evidenceQuery)),
                "Topic evidence invented an Arabic source word");
        }
    }
    private static void blocked(HadithStore store,String query){
        check(!HadithTopicQuery.plan(query).eligible,"A negative, quantity or unknown word was silently removed: "+query);
        check(store.searchPage(query,50,0).hits.isEmpty(),"Unsupported remembered input acquired an ungrounded topic result: "+query);
    }
    static void verify(HadithStore store,SQLiteDatabase corpus)throws Exception{
        Source intentions=source(corpus,"bukhari","1"),brother=source(corpus,"bukhari","12");
        check(TextMatch.tokens(intentions.arabic).containsAll(Arrays.asList("الاعمال","بالنيات")),
            "The intentions oracle no longer has the required original source words");
        check(TextMatch.tokens(brother.arabic).containsAll(Arrays.asList("يحب","لاخيه","لنفسه")),
            "The brother/self/love oracle no longer has all three original source concepts");
        // This pinned edition numbers this narration 12. The independent row lookup, Arabic
        // witnesses and hash prevent common alternate numbering from becoming an invented match.
        check(brother.sha256.equals("e74d62c60e3beb144674c3646557cf787a0ca75e901734514b2ea70ed9d3496f"),
            "The installed brother narration differs from the reviewed source fixture");

        String[] intentionQueries={
            "अमल नीयत के अनुसार होते हैं","मुझे वह हदीस दिखाओ जिसमें अमल नीयत पर निर्भर है",
            "नीयत के हिसाब से अमल","अमल नीयत","अमल नीयत के मुताबिक होते हैं",
            "amal niyat ke hisab se hota hai","mujhe amal niyat wali hadith dikhao",
            "niyat ke hisab se amal","amal niyat","niyat amal ke hisab se hote hain",
            "amal niyat ke hisaab se hota hai","niyat ke hisaab se amal","amal niyat ke mutabik hota hai"
        };
        for(String query:intentionQueries)positive(store,intentions,query,2);
        String[] brotherQueries={
            "अपने भाई के लिए वही चाहो जो अपने लिए चाहते हो",
            "वह हदीस खोजो जिसमें अपने भाई के लिए भी वही चाहने को कहा गया है जो खुद के लिए चाहते हैं",
            "भाई खुद चाहो अपने लिए","भाई अपने लिए चाहो",
            "apne bhai ke liye wahi chaho jo apne liye chahte ho",
            "mujhe woh hadith dikhao jisme apne bhai ke liye wahi chahne ko kaha gaya hai jo khud ke liye chahte hain",
            "bhai khud chaho apne liye","bhai apne liye chaho",
            "भाई खुद प्यार","भाई खुद मोहब्बत","bhai khud mohabbat","brother self love"
        };
        for(String query:brotherQueries)positive(store,brother,query,3);
        for(String base:Arrays.asList("अमल नीयत के हिसाब से होते हैं","amal niyat ke hisaab se hota hai",
                "अपने भाई के लिए वही चाहो जो अपने लिए चाहते हो","bhai khud chaho apne liye"))
            for(String guard:Arrays.asList(" नहीं"," न"," ना"," not"," nahi"," 2"," २"," ٢"," कंप्यूटर"," quantum"))
                blocked(store,base+guard);
        for(String query:Arrays.asList("अमल नीयत हिसाब","amal niyat hisab","amal niyat hisaab",
                "amal niyat mutabik","अमल नीयत मुताबिक","amal niyat ke hisab","अमल नीयत के हिसाब",
                "चाहो नमाज़","want prayer","bhai chaho","भाई खुद टेबलेट","brother self grain"))blocked(store,query);

        // حب without source vowels can mean grain. Those bare ambiguous noun forms must
        // not ground a love topic, even when the record also contains charity vocabulary.
        HadithStore.SearchPage loveCharity=store.searchPage("love charity",200,0);
        check(!loveCharity.limited&&loveCharity.nextOffset>=loveCharity.total,"The grain exclusion oracle must inspect the complete topic cohort");
        for(String number:Arrays.asList("1627","1628")){
            Source grain=source(corpus,"muslim",number);
            check(TextMatch.tokens(grain.arabic).containsAll(Arrays.asList("حب","صدقة")),"The grain/charity source control changed");
            check(loveCharity.hits.stream().noneMatch(hit->hit.record.id.equals(grain.id)),
                "An ambiguous grain token became an English love-topic witness");
            check(store.searchPage("Muslim "+number,1,0).hits.get(0).record.arabic.equals(grain.arabic),
                "Removing an ambiguous topic seed damaged the original-source reference path");
        }
        check(!HadithTopicQuery.plan("يحب لاخيه لنفسه").eligible,"Original Arabic was rerouted to translated topic evidence");
        HadithStore.Hit literal=store.searchPage("يحب لاخيه لنفسه",50,0).hits.stream()
            .filter(hit->hit.record.id.equals(brother.id)).findFirst().orElse(null);
        check(literal!=null&&!literal.topic&&literal.match.exact==3,"The unchanged Arabic literal source path lost its evidence");
        System.out.println("Natural Hadith topics: "+(intentionQueries.length+brotherQueries.length)
            +" witnessed Hindi/Hinglish/English requests; polarity, quantity, unknown-content and grain controls; "
            +assertions+" assertions: PASS");
    }
    public static void main(String[] args)throws Exception{
        Context context=new Context(new File(args[0]),new File(args[1]));
        try(HadithStore store=HadithStore.openIfBundled(context);
            SQLiteDatabase corpus=SQLiteDatabase.openDatabase(new File(args[0],"hadith.sqlite").getAbsolutePath(),null,SQLiteDatabase.OPEN_READONLY)){
            verify(store,corpus);
        }
    }
}
