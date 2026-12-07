# पारा 3: अरबी–हिंदी शब्द, तर्जुमा और टैप की गहरी जाँच

**समीक्षा: 7 दिसंबर 2026 · अंतिम समेकित हिंदी संस्करण: 1.3.44**

पारा 3 की सभी 126 आयतों को मूल अरबी के साथ शब्द-दर-शब्द पढ़कर आसान हिंदी, शब्दों के अर्थ, उनके आपसी लिंक और वाक्य के जुड़ाव की समीक्षा की गई। सुधारों के बाद हर अर्थपूर्ण हिंदी हिस्से का अरबी लक्ष्य है। अलग किए जा सकने वाले शब्दों के हाइलाइट अलग किए गए हैं; बचे हुए वास्तविक मुहावरों में भी हर अरबी शब्द अपना मूल अर्थ, संदर्भ वाला अर्थ और नोट दिखाता है।

मूल पारा 3 समीक्षा के **18 केंद्रित native reader टेस्ट और पूरे 147-method CI suite पास** हुए। उसी CI में Android Lint और APK/AAB builds भी पास हुए। पारा 4 के साथ पहले समेकन का **27-method केंद्रित run भी पास** है। उसके बाद `main` में आई पारा 12 की समीक्षा भी सुरक्षित जोड़ दी गई है। **अंतिम संयुक्त 152-method native suite तथा उसके Android build/Lint merge gates इस रिपोर्ट को लिखते समय लंबित हैं।** नीचे हर परिणाम का अपना head और प्रमाण अलग दर्ज है।

## अंतिम upstream समेकन: संस्करण 1.3.44

हमारे पारा 3 + पारा 4 head `58f27f659f5b1868715cae244f4582eea3dc4c82` की CI चलते समय पारा 12 का PR #140 `main` में merge हुआ। नया upstream `5f5807178c35c3993d84e15a7fb0d8c7a2488280` है; दोनों शाखाओं का साझा आधार `97c2e38a67c15c27caac096a4e285f2a966d9a04` है। वास्तविक merged upstream को लेने के बाद संस्करण **1.3.44** बनाया गया है।

आने वाले पारा 12 बदलाव सिर्फ़ सूरह 011/012 की **63 आयतों—39 और 24—** के source, runtime और export में हैं। सभी **11:6–12:52** के भीतर हैं। पारा 3 के 126 reviewed रिकॉर्ड अपने `58f27f6` parent से और बाकी सभी आयतें नए upstream से सुरक्षित हैं; पारा 4 के बदलाव भी बने रहते हैं। [अंतिम प्रति-आयत proof](final-upstream-integration.json) तथा [स्वतंत्र अंतिम integration review](final-integration-review.md) इस सीमा और metadata के संरक्षण को दर्ज करते हैं। समेकन से कोई नया शब्दार्थ-संशोधन या नया semantic reading credit नहीं लिया गया।

पहले समेकन के [CI run 47844468220](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47844468220) में [verify job 146716480384](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47844468220/job/146716480384) **पास** है: offline/content checks, Android Lint और APK/AAB builds सफल हुए। उस run के **150-method reader job का पूरा PASS परिणाम दर्ज नहीं है**। उसे इस नए 152-method head के प्रमाण के रूप में नहीं गिना गया है।

अंतिम harness दोनों parents का ठीक **152-method संघ** है। पारा 3/4 के साथ पारा 12 को शामिल करने वाला नया **32-method केंद्रित run पास है**: छह fresh JVM batches, 168.934 सेकंड, शून्य failures/errors/skips, exact coverage और सभी **211 input hashes अपरिवर्तित**। उसके [final native record](final-native-verification.json), [input hashes](final-native-inputs.json) और [JUnit परिणाम](final-native-results.xml) अलग सुरक्षित हैं। पारा 3/4/11/12 के संबंधित पूरे traversals और 12:10 का बदला regression पास हुआ। नए [स्थानीय verification record](final-local-verification.json) में इसी अंतिम डेटा पर सफल हुए हिंदी/static/core checks दर्ज हैं। पुराने 18-method, 27-method और सफल 147-method receipts सुरक्षित हैं। अंतिम merge के लिए इसी नए संयुक्त head पर पूरा 152-method CI और Android gates पास होना आवश्यक है।

## पहला पारा 3 + पारा 4 समेकन: संस्करण 1.3.43

पारा 3 के reviewed head `9380392f3b253c67fa765c7de4f06bd29896fbdf` पर [CI run 47837544054](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47837544054) सफल रहा। उसके [reader job 146692360247](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47837544054/job/146692360247) ने सभी **147 native methods** पास किए। [verify job 146692360752](https://github.com/sundamunda299-rok/quran-app-advance/actions/runs/47837544054/job/146692360752) में offline/content gates, Android debug/release Lint, debug/release APK और release AAB पास हुए। [पुराने CI का रिकॉर्ड](prior-ci-147.json) इसी head का प्रमाण है।

इस बीच पारा 4 का PR #141 `main` में आया और upstream head `97c2e38a67c15c27caac096a4e285f2a966d9a04` हुआ। साझा सूरह 003 में दोनों बदलाव अलग आयतों पर हैं: **3:1–92 पारा 3 के reviewed parent से, और 3:93–200 पारा 4 वाले upstream से** लिए गए। पारा 3 के सभी 126 रिकॉर्ड अपने parent से और उसके बाहर की सभी आयतें नए upstream से सुरक्षित हैं। [प्रति-आयत समेकन प्रमाण](para3-para4-integration.json) source, runtime और export की तुलना दर्ज करता है। इस समेकन में कोई नया अर्थ-संशोधन या नया semantic reading credit नहीं जोड़ा गया है।

उस समेकन में दोनों parents के reader tests का पूरा संघ **150 methods** था। दोनों की audit history और मूल receipts सुरक्षित हैं। [स्वतंत्र integration review](integration-review.md) में पुराने hash gates, metadata और workflow की जाँच दर्ज है। संयुक्त **27-method केंद्रित run चार सीमित JVM batches में पास हुआ**: शून्य failures/errors/skips, exact coverage और सभी **211 input hashes अपरिवर्तित**, कुल 114.165 सेकंड। उसके [verification record](integration-native-verification.json), [input hashes](integration-native-inputs.json) और [JUnit परिणाम](integration-native-results.xml) अलग रखे गए हैं। दोनों पारों के पूरे traversal ने दोनों चौड़ाइयों और layouts पर काम किया। उस डेटा पर [स्थानीय हिंदी/static/core checks](integration-local-verification.json) भी पास हैं। बाद में उसका CI verify job पास हुआ; पूरे 150-method reader suite का PASS दावा नहीं किया गया है।

मूल [scope record](scope-verification.json), [18-method native receipt](native-verification.json) और [स्थानीय जाँचों की receipts](local-verification.json) `9380392` तक पहुँची पारा 3 समीक्षा के ऐतिहासिक प्रमाण हैं। उन्हें नया समेकित run दिखाने के लिए बदला नहीं गया है। अंतिम merge का आधार नए संयुक्त head का सफल CI होगा।

## दायरा और बदलाव

मूल पारा 3 audit उस समय के `main` के `878b7fbebbe5abc16e3e1d6bdad67063db713a90` पर समेकित था। उसमें पारा 6 का संस्करण 1.3.41 पहले से शामिल था। शुरुआती पढ़ाई का आधार `1fd54220d61528a19deeebfad944b6c0b635468e` था; पारा 3 के अपने बदलावों की तुलना `878b7fb` से की गई है। [दायरा और प्रति-आयत hashes](scope-verification.json) तथा [बदलावों का विवरण](change-log.json) नीचे की संख्याओं का आधार हैं। संस्करण 1.3.43 और 1.3.44 के दोनों समेकनों में ये reviewed पारा 3 रिकॉर्ड और सभी संख्याएँ अपरिवर्तित हैं।

| जाँच या बदलाव | अंतिम संख्या |
| --- | ---: |
| आयतें | 126: अल-बक़रा 2:253–286 और आले इमरान 3:1–92 |
| आयतों के मूल अरबी शब्द | 2,622 |
| आले इमरान से पहले बिस्मिल्लाह के अलग शब्द | 4 |
| अंतिम clause खंड | 411 |
| बदले हुए स्रोत रिकॉर्ड | 78: बक़रा 24, आले इमरान 54 |
| बदले हुए मुख्य हिंदी अनुच्छेद | 34: दोनों सूरह में 17–17 |
| जिन individual word cards के fields बदले | 204 |
| साझा phrase groups | 74 से घटकर 14 |
| बचे हुए groups के सदस्य | 28; सभी के अपने base/context/note |
| बिना लिंक के अर्थपूर्ण हिंदी हिस्से | 22 हिस्से, जिनमें 31 शब्द थे → 0 |
| इस पारा 3 समीक्षा द्वारा उसके बाहर बदले हुए आयत रिकॉर्ड | 0 |

मूल अरबी और संग्रहित संदर्भ अनुवाद बदले नहीं गए। मूल पारा 3 समीक्षा में उसके बाहर की आयतें `878b7fb` के समान थीं; अंतिम 1.3.44 समेकन में बाहर की आयतें नए upstream `5f58071` के समान हैं, जिससे पारा 4 और पारा 12 की समीक्षाएँ भी सुरक्षित हैं। यहाँ canonical JSON तुलना का अर्थ है कि एक समान serialization में रिकॉर्ड के bytes समान हैं; पूरी फ़ाइल की formatting या संस्करण metadata को आयत के अर्थ में बदलाव नहीं माना गया है।

## पढ़ने और समीक्षा का तरीका

बक़रा की सभी 34 आयतों और आले इमरान की सभी 92 आयतों के लिए दो अलग समीक्षा कार्य किए गए। हर आयत में अरबी शब्दों का क्रम, पूरा हिंदी वाक्य, हर हिंदी लिंक, मूल और संदर्भ अर्थ, मुहावरे और अगली आयत तक चलने वाले वाक्य पढ़े गए। उसके बाद दोनों समीक्षकों ने एक-दूसरे के बदले हुए रिकॉर्ड स्वतंत्र रूप से जाँचे। केवल पुराने audit में “पास” लिखा होना इस समीक्षा का आधार नहीं था।

अरबी के लिए संग्रहित [Tanzil पाठ](../../../source-vault/tanzil/quran-uthmani.txt), तुलना के लिए अपरिवर्तित [जालंधरी उर्दू](../../../source-vault/translations/urdu_jalandhari.json), [ओमरी हिंदी](../../../source-vault/translations/hindi_omari.json) और [Saheeh अंग्रेज़ी](../../../source-vault/translations/english_saheeh.json) का उपयोग हुआ। कठिन व्याकरण और व्याख्या वाले स्थानों पर नीचे दिए Quranic Arabic Corpus और Quran.com संदर्भ भी देखे गए। चुनी हुई व्याख्या को संबंधित नोट में स्पष्ट रखा गया है।

यह **AI द्वारा स्रोतों से तुलना और स्वतंत्र पुनर्समीक्षा** का रिकॉर्ड है। इसे किसी मानव आलिम की मंज़ूरी नहीं कहा गया है। पढ़ाई के रिकॉर्ड और automated tests अलग प्रमाण देते हैं: पहला अर्थ और भाषा पर निर्णय दर्ज करता है; दूसरा उन्हीं निर्णयों का डेटा तथा reader में सही लागू होना जाँचता है।

## अर्थ और लिंक के प्रमुख सुधार

| आयत / अरबी हिस्सा | सुधार और उसका कारण |
| --- | --- |
| **2:260 — فَصُرْهُنَّ / إِلَيْكَ** | पक्षियों से संबंधित क्रिया और “अपने पास” की दिशा अलग की गई। क्रिया के अपने base meaning से पड़ोसी दिशा हटाई गई; अलग व्याख्याओं का उल्लेख नोट में है। इससे क्रिया पर टैप करने पर अगले शब्द का अर्थ अपना अर्थ बनकर नहीं दिखता। [व्याकरण संदर्भ](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=260)। |
| **2:261, 2:268, 3:73 — وَاسِعٌ** | ख़र्च, इनाम और मेहरबानी के संदर्भ में “बहुत उदार है” रखा गया। मूल विस्तार वाला भाव base/note में समझाया गया है। [3:73 का पाठ और अनुवाद](https://quran.com/3/73) इस संदर्भ को स्पष्ट करते हैं। |
| **2:265 — وَتَثْبِيتًا مِنْ أَنفُسِهِمْ** | “अपने मन के पक्के यक़ीन से” के साथ यक़ीन, अपने मन और “से” के योगदान अलग किए गए। यह संदर्भ के अनुकूल चुनी हुई व्याख्या है; [2:265 की तफ़सीर](https://quran.com/2/265) यक़ीन के भाव को समझाती है। |
| **2:275 — لَا … إِلَّا और يَقُومُونَ** | “सिर्फ़ वैसे ही” नकार–अपवाद की संयुक्त सीमा है; “वे … उठेंगे” बीच की क्रिया का अपना हिस्सा है। साझा सीमा पर टैप करने से क्रिया का हिंदी हिस्सा साथ नहीं चिपकता। दोनों particles के मूल अर्थ अपने cards में अलग रहते हैं। [व्याकरण संदर्भ](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=275)। |
| **2:282 — إِحْدَاهُمَا / الْأُخْرَىٰ** | शब्द 70–71 में “उनमें से एक दूसरी को” से याद दिलाने वाली और जिसे याद दिलाया जा रहा है, दोनों की भूमिका साफ़ हुई। क्षमता वाले हिस्से में “बोलकर लिखवाने / के / क़ाबिल हो” अलग लक्ष्य हैं। “जब भी” का مَا ज़ोर देता है; उसे सवाल या नकार नहीं बताया गया। [व्याकरण संदर्भ](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=282)। |
| **2:286 — إِلَّا / وُسْعَهَا; مِنْ / قَبْلِنَا** | “से बढ़कर” और “उसकी ताक़त” अलग हैं। नोट बताता है कि पहला पूरे नकार–अपवाद का संदर्भ वाला हिंदी रूप है, अकेले إِلَّا का शब्दकोश अर्थ नहीं। अंतिम native जाँच में शब्द 30 का visible context और export context अलग मिला; दोनों अब ठीक “हम … पहले थे” दिखाते हैं, और “से” पिछले مِنْ का है। [व्याकरण संदर्भ](https://corpus.quran.com/wordbyword.jsp?chapter=2&verse=286)। |
| **3:4, 3:27, 3:37** | “इससे / पहले”, “बदला / लेने वाला है” और “बिना / हिसाब” जैसे सीधे अलग हो सकने वाले हिस्से अलग किए गए। “बेहिसाब” की जगह “बिना हिसाब” रखने से दोनों अरबी शब्दों का सटीक हिंदी लक्ष्य भी मिलता है। |
| **3:73 — बीच में उत्तर, फिर पहले कथन की पूर्ति** | “कह दो” वाला उत्तर और पहले से चल रही मनाही का अगला हिस्सा स्पष्ट किया गया। दोबारा आया “यह न मानो” उसी clause के स्पष्ट وَلَا / تُؤْمِنُوا से जुड़ता है; नोट बताता है कि हिंदी में अर्थ दोहराया गया है। जालंधरी के अनुकूल चुनी हुई पढ़त और वैकल्पिक पढ़त का भेद सुरक्षित है। [संदर्भ](https://quran.com/3/73)। |
| **3:79 — مَا كَانَ; مِنْ دُونِ; कहने की छूटी हुई क्रिया** | “यह हक़” और “नहीं”, तथा “को” और “छोड़कर” अलग किए गए। “बल्कि वह कहेगा” उसी वाक्य की يَقُولَ क्रिया को स्पष्ट करता है; नोट इसे नई अरबी क्रिया होने का दावा नहीं करता। |
| **3:81 — مِنْ كِتَابٍ وَحِكْمَةٍ** | स्वाभाविक क्रम “मैं तुम्हें किताब और समझ-बूझ में से जो भी दूँ” रखा गया। “में से”, “किताब” और “और समझ-बूझ” के अपने शब्द-लिंक हैं। [व्याकरण संदर्भ](https://corpus.quran.com/wordbyword.jsp?chapter=3&verse=81)। |
| **3:90 — तौबा का संदर्भ** | “दिखावे” की नीयत को निश्चित बताने वाला नोट हटाया गया। नोट अब मौत तक इनकार पर अड़े रहने और आख़िरी वक़्त की तौबा वाली व्याख्या को **इब्न कसीर की तफ़सीर** से जोड़ता है, और 3:89 में तौबा करके सुधारने वालों का संदर्भ साथ देता है। मुख्य आयत का तर्जुमा सुरक्षित है। [तफ़सीर संदर्भ](https://quran.com/3/90)। |

### छोटे हिंदी शब्द और वास्तविक मुहावरे

“के”, “से”, “को”, “में”, “कि”, “न”, “ही” और “और” को भी अलग अर्थपूर्ण लक्ष्य मानकर जाँचा गया। जहाँ आसान हिंदी में अतिरिक्त “और” अनावश्यक था और उसके लिए अलग अरबी connective नहीं था, वहाँ स्वाभाविक comma लगाया गया। जहाँ संबंध या छूटी हुई क्रिया को हिंदी में साफ़ करना ज़रूरी था, उसे अर्थ देने वाले वास्तविक अरबी शब्द से जोड़ा गया और नोट में कारण बताया गया।

किसी साझा अर्थ को केवल test पास कराने के लिए दो मनमाने शब्दार्थों में नहीं बाँटा गया। बचे हुए 14 phrase groups के हर सदस्य का अपना card है। वास्तविक साझा हिंदी अर्थ में reverse tap का निश्चित primary owner है; अरबी से टैप करने पर चुना हुआ अरबी सदस्य और उसका अपना अर्थ स्पष्ट रहते हैं। विरामचिह्न neutral रह सकते हैं; कोई हिंदी शब्द neutral नहीं बचा है।

### आयतों के बीच पूरा होने वाले वाक्य

Clause notes में, अन्य संबंधित स्थानों के साथ, **3:3–4**, **3:15–17**, **3:48–51**, **3:72–73**, **3:79–80** और **3:87–90** का जुड़ाव स्पष्ट किया गया। इससे पिछली आयत का कर्ता, जारी कथन, सूची या बाद की शर्त अगली आयत में पढ़ते समय छूटती नहीं। “हाथ”, “चेहरा”, “सामने” जैसे मुहावरे और “कلمة” जैसे संदर्भ वाले शब्द अपने मूल अर्थ से अलग समझाए गए हैं। संबंधित शब्द के popup में ज़रूरी नोट दिखने की स्वतंत्र अपेक्षाएँ भी दर्ज हैं।

## 360 px और 510 px पर जाँच का प्रमाण

मूल पारा 3 समीक्षा के केंद्रित run में production reader classes, packaged हिंदी assets, bundled Arabic font और **Android API 35 के Robolectric native graphics** इस्तेमाल हुए। वास्तविक Android `MotionEvent` से taps और holds भेजे गए। दोनों चौड़ाइयों में सामान्य paragraph और खुले हुए clause layout जाँचे गए। यह physical Android device पर किया गया परीक्षण नहीं है।

प्रत्येक चौड़ाई पर पूरा पारा, 2,622 मूल शब्द, चार opening words और **5,757 हिंदी lexical targets** traversal में आते हैं। छोटे शब्दों के अलावा शब्द के भीतर अलग मालिक वाले हिस्सों को भी जाँचा जाता है। हर reverse gesture को नया और सही callback देना होता है; पहले से चुना हुआ शब्द परीक्षण को अपने आप पास नहीं कर सकता।

इस audit के **442 स्वतंत्र अपेक्षा-उदाहरण** हैं:

| फ़ाइल | उदाहरण | क्या जाँचा जाता है |
| --- | ---: | --- |
| [literal-cases.json](literal-cases.json) | 134 | अरबी टैप पर हिंदी के ठीक अपेक्षित अक्षर/हिस्से हाइलाइट हों |
| [reverse-cases.json](reverse-cases.json) | 147 | हिंदी हिस्से का सही अरबी owner; tap और hold दोनों |
| [base-cases.json](base-cases.json) | 15 | अपना मूल और जहाँ दिया गया हो, संदर्भ वाला अर्थ |
| [note-cases.json](note-cases.json) | 146 | दिखाई देने वाला अर्थ और आवश्यक व्याकरण/संदर्भ नोट |

ये अपेक्षाएँ पढ़ाई से लिखी गई हैं; production ownership arrays से अपेक्षित उत्तर निकालकर उन्हीं से तुलना नहीं की गई। Reverse examples से दोनों layouts को मिलाकर **प्रति चौड़ाई 728 fresh taps/holds** होते हैं। दोहराए हुए “के” या “न” के लिए छोटे, एकमात्र स्थान बताने वाले anchors रखे गए हैं ताकि test ग़लत occurrence न चुन ले।

[Native verification record](native-verification.json), [208 input hashes](native-inputs.json) और [मूल JUnit XML](native-results.xml) मूल पारा 3 run का प्रमाण हैं। उसमें **18 methods, 44.326 सेकंड, शून्य failures/errors/skips** दर्ज हैं। run के शुरू और अंत के सभी 208 inputs के hashes समान रहे। ये मूल receipts सुरक्षित हैं; नए समेकन की receipts ऊपर अलग दी गई हैं।

## मूल समीक्षा और समेकन की सत्यापन स्थिति

नीचे स्थानीय pass संख्याएँ मूल समीक्षा की सुरक्षित receipts से हैं। नए संयुक्त head के परिणाम उसके अलग integration records और CI में दर्ज होंगे।

| जाँच | इस रिपोर्ट के समय परिणाम |
| --- | --- |
| सभी 6,236 आयतों का हिंदी runtime/data validation | पास |
| हिंदी validation tests | 89 पास |
| Quran gloss mapping tests | 7 पास |
| bounded native runner के self-tests | 21 पास |
| नया पारा 3 static gate | पास: पूरा 6,236-आयत pack, 126 आयतें, exact counts, मूल अरबी, शब्दार्थ, लिंक और singleton runtime/export context parity |
| पूर्ण JDK 17 के साथ `tools/check.py` | पास: 163 core checks, 31,180 संग्रहित translations तथा reference/corpus/audio जाँच |
| मूल केंद्रित API 35 native run | 18/18 पास; दोनों चौड़ाइयाँ और दोनों layouts |
| मूल reviewed head `9380392` का पूरा native suite | **147/147 पास**, CI run 47837544054 |
| मूल reviewed head का Android debug/release Lint | **पास**, उसी CI verify job में |
| मूल reviewed head के debug APK, release APK और release AAB | **पास**, उसी CI verify job में |
| संस्करण 1.3.43 का केंद्रित native run | **27/27 पास; चार fresh JVM batches, दोनों पारों का पूरा traversal, 211 स्थिर input hashes** |
| `58f27f6` का CI verify job | **पास**: run 47844468220, job 146716480384; offline checks, Android Lint और APK/AAB builds |
| `58f27f6` का 150-method CI reader job | **पूरा PASS परिणाम दर्ज नहीं; अंतिम 152-method run का विकल्प नहीं** |
| अंतिम 1.3.44 का केंद्रित native run | **32/32 पास; छह fresh JVM batches, 211 स्थिर input hashes, दोनों चौड़ाइयाँ** |
| अंतिम संयुक्त retained native suite | **152 methods: GitHub merge gate लंबित** |
| अंतिम संयुक्त head के Android Lint और APK/AAB builds | **GitHub merge gates लंबित** |
| 1.3.43 समेकन के पुराने Para 6/7 identity gates | अपरिवर्तित verifier पास; 26 overlay regression tests पास; मूल receipt सुरक्षित |

नया [verify.py](verify.py) केवल इस पारे की गिनती नहीं देखता। वह पूरा हिंदी runtime pack validate करता है और पारा 3 के source/export/runtime में अरबी क्रम, हर अर्थपूर्ण हिंदी हिस्से का लिंक, retained group के individual cards तथा singleton popup में दिखने वाले context की बराबरी भी जाँचता है। इसलिए export में सही दिखने पर भी reader में पुराना context रह जाना अब छिप नहीं सकता।

## जाँच दोबारा चलाना

Repository root से Python 3, **पूरा JDK 17** (`java` और `javac`) तथा Maven के साथ चलाएँ। Android packaging के लिए workflow में निर्धारित Android SDK/build-tools और Gradle वातावरण चाहिए।

```bash
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 tools/test_quran_gloss_mapping.py
python3 docs/easy-hindi-reviews/juz-03-deep-review-2026-12-07/verify.py
python3 docs/easy-hindi-reviews/native-reader/test_run_all.py
python3 tools/check.py
```

पूरे native suite के लिए [bounded runner](../native-reader/run_all.py) हर batch को नई JVM में चलाता है। वह कोई method छूटने, duplicate होने, skip होने, fail होने या input बदलने पर परिणाम असफल करता है। खाली results directory चाहिए; पुराना प्रमाण overwrite नहीं किया जाता। एक JVM में पूरा suite चलाने के बजाय इस runner का उपयोग करें।

Robolectric की native-runtime dependency पर upstream Maven Central से HTTP 429 मिला था। [Maven settings](../native-reader/ci-settings.xml) Central का mirror चुनती हैं। नीचे वही pinned API 35 SDK dependency पहले डाउनलोड करके उसका SHA-512 जाँचा जाता है जो CI इस्तेमाल करती है। यह dependency उपलब्धता का सुधार है; इसे ऐप के reader bug का प्रमाण नहीं माना गया है।

```bash
set -euo pipefail
AARIS_PARA3_NATIVE_WORK="$(mktemp -d)"
python3 docs/easy-hindi-reviews/native-reader/prepare.py \
  --repo "$PWD" --workdir "$AARIS_PARA3_NATIVE_WORK"

AARIS_PARA3_SDK_VERSION=15-robolectric-13954326-i7
AARIS_PARA3_SDK_JAR="android-all-instrumented-$AARIS_PARA3_SDK_VERSION.jar"
AARIS_PARA3_SDK_ARTIFACT="org/robolectric/android-all-instrumented/$AARIS_PARA3_SDK_VERSION/$AARIS_PARA3_SDK_JAR"
mkdir -p "$AARIS_PARA3_NATIVE_WORK/sdk"
for AARIS_PARA3_MIRROR in \
  https://maven-central.storage-download.googleapis.com/maven2 \
  https://repo.maven.apache.org/maven2; do
  if curl -fsSL --retry 2 "$AARIS_PARA3_MIRROR/$AARIS_PARA3_SDK_ARTIFACT" \
    -o "$AARIS_PARA3_NATIVE_WORK/sdk/$AARIS_PARA3_SDK_JAR"; then
    break
  fi
done
echo "5fc64ffccf4788154162686b3966ddd63abea8326542c465e2a7f0129fc92770d0e1e8ddcfabd7f1500e491ec02e3b4104b9e51b61fccd9cf08006c9dc02987c  $AARIS_PARA3_NATIVE_WORK/sdk/$AARIS_PARA3_SDK_JAR" | sha512sum -c -

python3 docs/easy-hindi-reviews/native-reader/run_all.py \
  --repo "$PWD" --workdir "$AARIS_PARA3_NATIVE_WORK" \
  --results-dir "$AARIS_PARA3_NATIVE_WORK/results" \
  --maven-arg="-s" \
  --maven-arg="$PWD/docs/easy-hindi-reviews/native-reader/ci-settings.xml" \
  --maven-arg="-Drobolectric.dependency.dir=$AARIS_PARA3_NATIVE_WORK/sdk"
```

पूर्ण retained suite और Android merge gates का विन्यास [verify-offline-content.yml](../../../.github/workflows/verify-offline-content.yml) में है। उसमें content rebuild/verification को network बंद करके चलाया जाता है; native reader के परिणाम, input hashes और batch receipts Actions artifacts में सुरक्षित होते हैं। Android packaging और lint अलग सीमित-memory Gradle invocations में चलते हैं:

```bash
./gradlew --no-daemon --no-parallel --max-workers=1 --stacktrace :app:assembleDebug
./gradlew --no-daemon --no-parallel --max-workers=1 --stacktrace :app:assembleRelease
./gradlew --no-daemon --no-parallel --max-workers=1 --stacktrace :core:lint :app:lintDebug :app:lintRelease
./gradlew --no-daemon --no-parallel --max-workers=1 --stacktrace :app:bundleRelease
```

## समीक्षा रिकॉर्ड

- [बक़रा की सभी आयतों का reading ledger](baqarah-reading-ledger.json) और [आले इमरान का reading ledger](imran-reading-ledger.json)।
- [बक़रा के बदलावों की स्वतंत्र समीक्षा](baqarah-independent-review.json) और [आले इमरान के बदलावों की स्वतंत्र समीक्षा](imran-independent-review.json)।
- [बदले हुए fields, कारण और पहले/बाद के hashes](change-log.json)।
- [मूल समीक्षा की सीमा, counts और source/runtime/export hashes](scope-verification.json)।
- [मूल 18-method केंद्रित native run](native-verification.json), [उसके inputs](native-inputs.json) और [JUnit परिणाम](native-results.xml)।
- [मूल स्थानीय build, हिंदी, मुख्य ऐप और पुराने audit checks की execution receipts](local-verification.json)।
- [मूल head पर सफल 147-method CI](prior-ci-147.json)।
- [पारा 3 + पारा 4 समेकन का प्रति-आयत प्रमाण](para3-para4-integration.json) और [स्वतंत्र integration review](integration-review.md)।
- [पहले समेकन का सफल 27-method run](integration-native-verification.json), [उसके inputs](integration-native-inputs.json) और [JUnit परिणाम](integration-native-results.xml)।
- [अंतिम upstream समेकन का प्रति-आयत प्रमाण](final-upstream-integration.json) और [स्वतंत्र अंतिम review](final-integration-review.md)।
- [अंतिम स्थानीय जाँचें](final-local-verification.json), [अंतिम केंद्रित native run](final-native-verification.json), [उसके inputs](final-native-inputs.json) और [JUnit परिणाम](final-native-results.xml)।

ये रिकॉर्ड इस संस्करण में वास्तव में पढ़े गए दायरे, किए गए सुधार और चलाए गए tests को अलग-अलग पहचानने देते हैं। पूरे CI merge gates का अंतिम निष्कर्ष उसी commit के PR/Actions परिणाम से लिया जाना चाहिए।
