# पारा 21: अरबी, आसान हिंदी और दोनों दिशाओं में टैप की गहरी जाँच

दिनांक: 9 दिसंबर 2026। आसान हिंदी संस्करण: **1.3.75**।

यह समीक्षा **29:46 से 33:30 तक सभी 178 आयतों** की है। दो स्वतंत्र AI पढ़ाइयों में हर मूल अरबी शब्द, पूरा हिंदी वाक्य, सार, शब्द का मूल और संदर्भगत अर्थ, पढ़ाने वाला नोट, क्लॉज़ तथा हिंदी के मुख्य और साझा जुड़ाव पढ़े गए। पहले लेखक के सुधारों को दूसरे समीक्षक ने फिर पढ़ा। हर आयत की वास्तविक reading observations और अंतिम source hashes साथ रखे गए हैं; hashes अथवा स्वचालित परीक्षणों को अर्थ पढ़ने का विकल्प नहीं माना गया है।

## पूरा दायरा

| सूरह | आयतें | आयतों की संख्या | मूल अरबी शब्द |
|---|---|---:|---:|
| अल-अनकबूत (29) | 46–69 | 24 | 328 |
| अर-रूम (30) | 1–60 | 60 | 817 |
| लुक़मान (31) | 1–34 | 34 | 546 |
| अस-सजदा (32) | 1–30 | 30 | 372 |
| अल-अहज़ाब (33) | 1–30 | 30 | 519 |
| **कुल** | **29:46–33:30** | **178** | **2,582** |

सूरह 30, 31, 32 और 33 की शुरुआती बिस्मिल्लाह के **16 अरबी शब्द** अलग जाँचे गए। पारे के बाहर 29:1–45 और 33:31–73 सहित सभी आयतें सुरक्षित रखी गई हैं।

## क्या बदला

**150 source आयतों** में पाठ, शब्द-कार्ड, नोट, क्लॉज़ या alignment का सुधार है। इनमें **43 मुख्य हिंदी अनुच्छेद** बदले हैं। Expanded export में **382 प्रभावी शब्द-कार्ड** के किसी मूल अर्थ, संदर्भगत अर्थ या नोट में बदलाव है। `changes.json` हर बदली आयत का पहले/बाद का hash, बदले fields, दोनों समीक्षकों की observations और बदला हुआ मुख्य पाठ देता है। `word-card-changes.json` हर बदले card को पुराने और नए रूप में रखता है।

कुछ ठोस उदाहरण:

| संदर्भ | सुधार और उसका कारण |
|---|---|
| 29:58 | जन्नत के ऊँचे कमरों में **बसाने** का भाव हिंदी में स्पष्ट किया गया। |
| 29:62; 30:37 | रोज़ी बढ़ाने वाले वाक्य को अधिक स्वाभाविक हिंदी दी गई। |
| 29:65 | केवल अल्लाह की बंदगी करने का भाव आसान हिंदी में रखा गया; साझा सर्वनाम और क्रिया का हिस्सा ठीक किया गया। |
| 30:18 | “उसकी” अब 30:17 के **अल्लाह** वाले शब्द से, और “पाकी बयान करो” उसी आयत के **फ़सुब्हान** वाले शब्द से जुड़ता है। इन्हें स्थानीय “और जब” का अर्थ नहीं बनाया गया। |
| 31:11 | “सिवा” का reverse-primary अब `دُونِهِ` है; संबंधित `مِن` का साझा योगदान बना रहता है। |
| 31:33 | संतान वाला संज्ञा-शब्द और उसकी ओर लौटने वाला सर्वनाम अलग किए गए। संज्ञा “कोई बच्चा” चुनती है, सर्वनाम साझा “बच्चा”; दोनों के अलग कार्ड हैं। |
| 32:12 | “हमारे रब!” का संबोधन उसी कही गई बात के क्लॉज़ में रहता है। अंतिम ranges 1–8 / 9–11 / 12–14 / 15–16 हैं। |
| 32:27 | फ़सल और मवेशियों वाले अर्थ तथा साझा सर्वनाम ठीक किए गए। |
| 33:17 | प्रश्न का पूरा रूप और बाद का तीसरे व्यक्ति का सर्वनाम रखा गया। जुड़े हिंदी शब्द “उससे” में “उस” और “से” अपने सही अरबी हिस्सों से जुड़ते हैं। |
| 33:30 | दोगुना किए जाने वाली क्रिया और दोगुनी मात्रा का शब्द, दोनों सही साझा हिंदी “दोगुनी” से जुड़े हैं। |

चार संदर्भगत card forms भी runtime और expanded export में एक जैसे किए गए: 31:22w3, 31:32w15, 32:23w10 और 33:14w8। दोनों समीक्षकों ने इन्हें फिर पढ़ा; इनके लिए मुख्य वाक्य, literal base, notes या ownership नहीं बदले।

## टैप और हाइलाइट का सटीक व्यवहार

पारे में **390 runtime क्लॉज़**, **224 authored क्लॉज़**, और **168 साझा हिंदी spans** हैं। स्थानीय हिंदी body में **5,410 lexical targets** तथा चार openings में **48 targets** हैं: कुल **5,458 स्थानीय हिंदी targets**। पिछले संस्करण का 5,452 वाला हिसाब हटाकर नया स्पष्ट 5,458 assertion रखा गया है; प्रत्येक बदली आयत का count delta `native-aggregate-change.json` में है।

अरबी के हर body/opening शब्द और हिंदी के हर स्थानीय lexical target का production reader में पता जाँचा जाता है। हिंदी tap और long press, collapsed और expanded दोनों रूपों में, 360 और 510 px चौड़ाई पर चलते हैं। अरबी selection को clear state और पहले से चुने गए दूसरे शब्द की state से जाँचा जाता है।

### अर्थ साझा होने की सही जगहें

30:38 में दो वास्तविक मुहावरे हैं। **रिश्तेदार** के लिए ठीक words **2–3**, और **मुसाफ़िर** के लिए ठीक words **6–7** हैं। इन दो पूरे मुहावरों का reverse highlight उन्हीं exact sets पर जाता है। हर member का अपना literal अर्थ, context और समझाने वाला note बना रहता है। अन्य स्थानीय links किसी अतिरिक्त पड़ोसी अरबी शब्द को साथ नहीं लेते।

तीन हिंदी शब्द अर्थ को स्पष्ट करने के लिए दिए गए हैं; उनका कोई अलग लिखित अरबी शब्द नहीं है:

| आयत | हिंदी अंश | स्पष्ट explanation card |
|---|---|---|
| 30:30 | रहो | word 5 |
| 30:35 | सही | word 7 |
| 30:41 | अंजाम | word 10 |

इन पर झूठा Arabic owner नहीं लगाया गया है। इनके **60 native gestures** में clear, selected और pinned स्थितियों से tap/hold किया जाता है। अपेक्षा है कि कोई नया Arabic selection, details callback या गलत paint न बने और पुरानी selection/pin state बनी रहे।

### 30:17–18 का जुड़ा हुआ पाठ

जब दोनों आयतें एक ही reader page पर उपलब्ध हों, पिछले अरबी शब्द को चुनने से उसका अर्थ दोनों आयतों में दिखाई देता है। 30:18 के जारी हिंदी हिस्से पर tap/hold करने से 30:17 का सही शब्द चुना जाता है। पिछले स्रोत की अनुपस्थिति में उसी exact word ID वाला details fallback बना रहता है।

इसके लिए `MainActivity` में केवल **30:18** का connection जोड़ा गया है। पहले से स्वीकृत सूरह 67–77 का behavior जस का तस रहता है। Native case में दोनों source words, दोनों directions, neighboring selection clearing और pin behavior की अलग अपेक्षाएँ हैं।

## पढ़ाई का रिकॉर्ड

| मूल पढ़ाई | स्वतंत्र दूसरी पढ़ाई | पूरा दायरा |
|---|---|---|
| root | tap_architecture | 29:46–69 और 33:1–30: 54 आयतें, 847 शब्द |
| review_surah30 | review_surah31_32 | 30:1–60: 60 आयतें, 817 शब्द |
| review_surah31_32 | review_surah30 | 31:1–34 और 32:1–30: 64 आयतें, 918 शब्द |

`reading-coverage.json` सभी 178 आयतों को दोनों वास्तविक receipts, व्यक्तिगत observations और अंतिम source hash से बाँधता है। मूल receipts अलग रखे गए हैं। शुरुआती reading baseline `23dc4622` था। बीच में आया Para 29 commit **`d11874a4`** साथ लिया गया; उसने इस पारे के पाँच source files नहीं बदले। इसके बाद पारा 20 का accepted commit **`7200dcce`** (tree `b363fe71`) भी साथ लिया गया। सूरह 29 में उसकी 1–45 आयतें और हमारी 46–69 आयतें दोनों सुरक्षित हैं। इसके बाद पारा 24 का accepted commit **`dd3e027c`** (tree `7d9c8d19`) भी साथ लिया गया; उसने इस पारे के पाठ या semantic cases नहीं बदले। वर्तमान preservation gate इसी accepted main को आधार बनाता है और **2,793 unaffected tracked files** की रक्षा करता है। पारा 20 की सभी **171 आयतों** और पारा 24 की सभी **175 आयतों** के live source/runtime/export, semantic cases और पढ़ाई के रिकॉर्ड संयुक्त वर्तमान डेटा पर जाँचे जाते हैं। पारा 24 की पूरी sealed publication जाँच उसी authenticated `dd3e027c` historical tree पर बिना बदलाव चलती है; उसके साथ सात और historical snapshots अपनी exact commit/tree पहचान पर चलते हैं। नया wrapper सभी snapshots की पहचान और relevant bytes/modes को पहले तथा बाद में जाँचता है। पहले का पारा 20 wrapper byte-for-byte सुरक्षित है। सभी पुराने metadata records सुरक्षित हैं; नए incoming पारा 24 के latestAudit को अलग `priorJuzTwentyFourFinalRereadAudit` में रखा गया है।

अरबी के लिए repository का Tanzil text और तुलना के लिए archived Omari Hindi, Saheeh English तथा चुने हुए संदर्भों में Jalandhari Urdu पढ़े गए। कठिन व्याख्याओं के लिए primary sources भी देखे गए, जिनमें [29:58](https://quran.com/al-ankabut/58), [29:66](https://quran.com/al-ankabut/66/translation/en-sahih-international), [30:35](https://quran.com/ar-rum/35/tafsirs/en-tafisr-ibn-kathir), [31:32](https://quran.com/luqman/32/tafsirs/en-tafisr-ibn-kathir), [33:4](https://quran.com/al-ahzab/4) और [33:14](https://quran.com/al-ahzab/14?font=v1&translations=20) शामिल हैं। अलग स्वीकार्य व्याख्याओं वाली जगहों पर चुना गया अर्थ और ज़रूरी qualification notes में रखा गया है। मूल Arabic और reference translations नहीं बदली गई हैं।

## सत्यापन और merge protection

**719 independently authored semantic cases** हैं: 269 literal selections, 269 reverse targets, 176 word meanings/notes, 2 continuation fragments और 3 neutral fragments। Expectations लिखने के बाद उन्हें अंतिम डेटा पर जाँचा गया है। वे production ownership से अपने-आप बनाए गए semantic answers नहीं हैं।

`verify_review.py`:

- accepted commit/tree और हर unaffected tracked file की पहचान जाँचता है;
- touched files में भी पारे के बाहर हर आयत को सुरक्षित रखता है;
- पाँचों source files को memory में दोबारा compile करके runtime और expanded publication से byte-for-byte मिलाता है;
- सभी 2,582 canonical words, individual cards, हर visible owner और exact special cases जाँचता है;
- पढ़े गए source rows, मूल reading receipts, fixtures, metadata history और test inputs को seals से बाँधता है;
- builder logic को सुरक्षित रखता है; `MainActivity` का केवल ठीक ऊपर वर्णित छोटा बदलाव स्वीकार करता है;
- पुराने historical publication checks तथा उनका workflow routing सुरक्षित रखता है। नए shallow CI checkout में baseline commit को offline verification से पहले explicitly fetch और authenticate किया जाता है।

`test_review.py` में 16 gate tests हैं: एक सही baseline का positive test और 15 deliberate corruption controls। इनमें scope के बाहर बदलाव, गायब आयत, गलत अर्थ, अतिरिक्त negation highlight, shifted primary owner, गलत earlier-word target, neutral को झूठा owner देना, खराब explanation, बदला canonical Arabic, दोनों stale generated files, reference translation mutation, duplicate JSON keys, redirected evidence और गलत idiom range शामिल हैं।

पुनरुत्पादन के मुख्य commands:

```bash
python3 tools/build_easy_hindi.py
python3 tools/build_content.py
python3 tools/validate_easy_hindi.py
python3 tools/test_easy_hindi_validation.py
python3 docs/easy-hindi-reviews/juz-21-deep-review-2026-12-09/verify_review.py
python3 docs/easy-hindi-reviews/juz-21-deep-review-2026-12-09/test_review.py
```

पूरे native suite में inherited tests सहित **239 methods** हैं। Pinned Robolectric 4.16.1, Android API 35 और native graphics renderer का उपयोग होता है; `native-reader/run_all.py` हर method की exact coverage, zero skips/failures, अलग bounded JVM batches और before/after input hashes जाँचता है। पूर्ण native और Android packaging CI का सफल होना merge से पहले आवश्यक है। तेरह focused native tests सफल हैं: कोई failure, error या skip नहीं। इनमें पारा 21 के छह नए methods, पारा 21–22 का पूरा traversal, पारा 29 continuation, पूरा inherited literal method और पारा 24 के चार नए methods शामिल हैं। उनका receipt `native-focused-results.json` है; सभी stable execution inputs को preservation gate फिर जाँचता है। 110 मौजूदा Python tests, सभी 16 नए gate tests, पूरे authored-data validation और पारा 24/28/29 के live semantic gates भी सफल हैं। पूरे 239-method suite का अंतिम प्रमाण GitHub के `reader-taps` CI job में रहता है।

व्यापक native run में पुराने literal expectations की सटीकता सुधारी गई: 31:28 में «जान को» का «को» संज्ञा के साथ रहता है, पैदा करने वाली क्रिया के साथ नहीं; 33:17 में مِن केवल «से» चुनता है और «उस» अल्लाह वाले शब्द से जुड़ता है। स्वतंत्र rereading और पहले से लिखे adjacent-word cases से दोनों की पुष्टि की गई। हर पुराना test और exact-character equality सुरक्षित है; संबंधित पूरा inherited method भी तेरह focused tests में शामिल है।

पारा 20 वाले पुराने 235-method local run में 198 methods सफल होने के बाद नया accepted main आया। उस run को batch boundary पर रोककर स्पष्ट रूप से incomplete/superseded दर्ज किया गया; उसके logs और input checks सुरक्षित हैं, और उसे पूर्ण सफलता नहीं कहा गया है। अंतिम संयुक्त 239-method suite का प्रमाण ऊपर वर्णित exact published-head CI है।

काल की इसी सटीकता को पूरे पारे में दोबारा परखा गया। 32:20 सहित 12 आयतों (29:48, 29:55; 30:9, 30:55, 30:56; 31:15; 32:14, 32:17, 32:19, 32:20, 32:24, 32:25) में अलग كَان/كُنت द्वारा दिए गए लिखित past auxiliary का अतिरिक्त action-word highlight हटाया गया। साझा कर्ता और काम वाले संज्ञा-अर्थ सुरक्षित हैं। 29:48 में दोहराए गए दोनों «थे» उसी كُنتَ से जुड़े हैं। इन late corrections की शुरुआती चूक और अंतिम वास्तविक reread अलग receipt appendices में स्पष्ट दर्ज हैं; कोई पुरानी observation मिटाई नहीं गई। इन 12 सुधारों से पूरे हिंदी अनुच्छेद नहीं बदले।

यह दो स्वतंत्र AI semantic readings तथा वास्तविक native renderer gestures का रिकॉर्ड है। इसमें human scholarly certification या किसी भौतिक फ़ोन पर किए गए परीक्षण का दावा नहीं है।
