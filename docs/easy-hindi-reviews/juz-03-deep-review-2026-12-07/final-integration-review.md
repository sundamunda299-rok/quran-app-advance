# वास्तविक Para 12 upstream के साथ अंतिम समेकन की समीक्षा

**7 दिसंबर 2026 · संस्करण 1.3.44 · नया semantic reading credit: 0**

यह engineering review हमारे पहले से समेकित parent `58f27f659f5b1868715cae244f4582eea3dc4c82` और वास्तविक merged `main`, `5f5807178c35c3993d84e15a7fb0d8c7a2488280`, के लिए है। सामान्य आधार `97c2e38a67c15c27caac096a4e285f2a966d9a04` है। नया upstream पारा 12 के PR #140 को समाहित करता है। यह पारा 12 की नई अर्थ-समीक्षा या उसके पुराने CI की पुनर्पुष्टि का दावा नहीं है।

## पढ़कर जाँचा गया सटीक diff

सामान्य आधार से वास्तविक upstream तक **नौ फ़ाइलें** बदलीं: सूरह 011/012 के दो source, दो expanded export और दो runtime files; दोनों generated manifests; तथा `ReaderHitTest.java`। incoming diff में builder, workflow, मूल अरबी, reference translations, gate code या ऐतिहासिक receipts का बदलाव नहीं है।

Source, export और runtime को अलग-अलग पढ़कर तुलना की गई। सूरह 011 में **39** और सूरह 012 में **24** आयत रिकॉर्ड बदले हैं। सभी बदलाव **11:6–12:52** के भीतर हैं। इस पारे के बाहर उन्हीं फ़ाइलों के रिकॉर्ड और runtime envelopes समान हैं। कार्यशील वृक्ष की छह incoming content files वास्तविक merged upstream की files के बिल्कुल समान मिलीं।

अंतिम [आयतवार समेकन प्रमाण](final-upstream-integration.json) का नियम है: **पारा 3 की 126 आयतें अपने reviewed parent से, बाकी सभी आयतें नवीनतम merged upstream से।** पहले से समेकित पारा 4 के रिकॉर्ड तथा पारा 3 के 78 source-record सुधार अपरिवर्तित रहते हैं। नई समीक्षा का credit या कोई नया अर्थ-संशोधन इस समेकन से नहीं जोड़ा गया है।

## Reader tests का पूरा संघ

दोनों parents के `@Test` नाम अलग-अलग निकालकर live merged Java से मिलाए गए। हमारे parent में **150**, upstream में **147** और सामान्य आधार में **145** methods हैं। किसी parent ने आधार का method नहीं हटाया। live merged harness ठीक **152-method संघ** है, जिसमें हर parent का method मौजूद है। Java का merge अपने आप हुआ; दोनों branches के संपादित base-line ranges परस्पर अलग थे।

नए पारा 12 methods `juzTwelveSelectsOnlyTheReviewedHindiFragments` और `juzTwelveHindiParticlesSelectTheirArabicWord` सुरक्षित हैं। पुराने literal test में 12:10 के लिए **मत → शब्द 4** और **मार … डालो → शब्द 5** का सुधार भी बना है। पारा 12 के चार linked/expanded/visible-owner guards और **5,899** Hindi targets सुरक्षित हैं। पारा 3 के strict checks, expanded Arabic-start check और **5,757** targets, तथा पारा 4 के **5,574** targets भी बने हैं।

Method union की जाँच execution pass नहीं है। नया **32-method केंद्रित run निर्धारित** है; वास्तविक परिणाम [final native receipt](final-native-verification.json) में दर्ज होगा। पूर्ण **152-method CI अभी लंबित** है।

## Metadata और पुराने pins

Incoming manifests में सिर्फ़ सूरह 011/012 की generated metadata entries बदली थीं। Builder या audit-history के लिए आने वाली शाखा में नया field नहीं था। इसलिए generated manifests को दोनों sources से पुनः बनाना सही समाधान है; किसी एक parent का पूरा manifest लेना दूसरे के बदलाव खो सकता है।

नए builder के AST को `58f27f6` के manifest से मिलाकर जाँचा गया:

- संस्करण **1.3.44** है; latest integration में दोनों वास्तविक parents और सामान्य आधार सही हैं।
- `priorParaThreeFourIntegration` पुराने 1.3.43 `latestIntegration` की exact प्रति है।
- पारा 3 का `latestAudit` और पुराने **सभी `prior*` fields** अपने मूल values के साथ सुरक्षित हैं।
- नए integration record में `newSemanticReadingCredit: 0` और `expectedNativeMethods: 152` है।

Retained Para 6/7 identity gates Surah 004–006 की पुरानी श्रृंखला जाँचते हैं; यह incoming बदलाव केवल 011/012 का है। इसलिए कोई नया reverse overlay, बदला हुआ historical hash या बढ़ाई गई अनुमति आवश्यक नहीं है। पहले समेकन में verifier और **26 overlay tests** पास हुए थे; वह [पूर्व review](integration-review.md) और उसकी receipts में दर्ज ऐतिहासिक परिणाम है। इस read-only समीक्षा ने उसे नया test run नहीं कहा है।

Workflow incoming diff में अपरिवर्तित है। हमारी audit filters, Google Maven fallback, checksum checks, native Maven settings, bounded runner और Android build/Lint gates सुरक्षित हैं। इस समीक्षा ने production files, tests या पुराने receipts नहीं बदले।

## CI परिणामों की स्पष्ट सीमा

मूल `9380392` पर [147-method CI](prior-ci-147.json) पूरा पास है। `58f27f6` पर **27-method local integration run** पास है। उसी head के [CI run 47844468220 के verify job](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47844468220/job/146716480384) ने offline checks, Android Lint और APK/AAB builds पास किए, लेकिन उसके 150-method reader job का पूरा PASS परिणाम इस रिपोर्ट में दर्ज नहीं है। पुराने परिणाम अपने-अपने head के प्रमाण हैं।

अंतिम 1.3.44 डेटा पर नई [local verification](final-local-verification.json), [native verification](final-native-verification.json) और पूरे 152-method CI के परिणाम अलग दर्ज किए जाएँगे। नए संयुक्त head के सभी आवश्यक gates पास होने पर ही अंतिम merge का निष्कर्ष निकलेगा।
