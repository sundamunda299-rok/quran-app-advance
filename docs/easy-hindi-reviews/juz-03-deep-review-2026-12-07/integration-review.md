# पारा 3 + पारा 4: स्वतंत्र समेकन समीक्षा

**7 दिसंबर 2026 · संस्करण 1.3.43 · कोई नया semantic reading credit नहीं**

यह read-only engineering review पारा 3 के reviewed parent `9380392f3b253c67fa765c7de4f06bd29896fbdf` और पारा 4 वाले upstream `97c2e38a67c15c27caac096a4e285f2a966d9a04` के समेकन पर है। सामान्य आधार `878b7fbebbe5abc16e3e1d6bdad67063db713a90` है। इस समीक्षा में production data, gate code, पुराने pins या ऐतिहासिक receipts नहीं बदले गए।

## पुराने identity gates सुरक्षित हैं

नए upstream का [Para 6/7 verifier](../juz-06-07-fixes-2026-12-07/verify.py) और [overlay regression suite](../juz-06-07-fixes-2026-12-07/test_para6_overlay.py) पढ़े और अपरिवर्तित चलाए गए:

```text
python -B docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/verify.py
PASS

python -B docs/easy-hindi-reviews/juz-06-07-fixes-2026-12-07/test_para6_overlay.py
Ran 26 tests in 4.525s — OK
```

इस gate का नया Para 4 overlay केवल Surah 004 की तीन source/export/runtime फ़ाइलों और 4:1–23 के बदलावों को उलटकर पुराने सही bytes पुनः बनाता है। उसकी पुरानी श्रृंखला Surah 004–006 को जाँचती है। पारा 3 के 002/003 बदलाव इससे अलग हैं, इसलिए नया Para 3 overlay जोड़ने, कोई pin बदलने या अनुमत सीमा बढ़ाने की आवश्यकता नहीं है।

Para 4 की `integration-proof.json`, `para4-para6-integration-identity.json` और `retained-para6-identity.json.gz` को `origin/main` के Git objects से byte-for-byte मिलाया गया; तीनों समान हैं। पुराने proof में Surah 003 की पूरी फ़ाइल के hashes उस पुराने snapshot के प्रमाण हैं। उन्हें वर्तमान फ़ाइल के hashes से बदलना ऐतिहासिक प्रमाण को ग़लत बना देता; नए समेकन का अपना [प्रति-आयत proof](para3-para4-integration.json) है।

## संस्करण और पिछली audit history

Resolved builder के Python AST को दोनों parents के manifests से मिलाकर जाँचा गया:

- नया संस्करण **1.3.43** है और manifest में duplicate keys नहीं हैं।
- `latestAudit` पारा 3 parent के audit के बिल्कुल समान है।
- `priorJuzFourWordReviewAudit` upstream के `latestAudit` के बिल्कुल समान है।
- `priorParaFourIntegration` upstream का पूरा पिछला integration record सुरक्षित रखता है।
- `priorParaThreeReviewIntegration` पारा 3 parent का पिछला integration record सुरक्षित रखता है।
- upstream के **सभी `prior*` fields** अपने मूल values के साथ मौजूद हैं।
- नए integration record में `newSemanticReadingCredit` शून्य है।

समेकन का सटीक row नियम है: **2:253–286 और 3:1–92 पुराने reviewed पारा 3 head से; बाकी सभी आयतें नए upstream से।** इससे साझा Surah 003 में 3:93–200 सहित पूरी पारा 4 समीक्षा सुरक्षित रहती है। source, export और runtime की identities अलग-अलग दर्ज करना आवश्यक है; केवल पूर्ण फ़ाइल का नया hash अर्थ-संरक्षण का प्रमाण नहीं है।

## Workflow का संयुक्त व्यवहार

Auto-merged [workflow](../../../.github/workflows/verify-offline-content.yml) में दोनों नए audit folders push और pull-request filters में हैं। Google-first host dependency bootstrap, मूल endpoint fallback, bounded retries और SHA-256 authentication सुरक्षित हैं। Native reader का API 35 dependency SHA-512 check, Maven `-s …/ci-settings.xml`, bounded JVM runner और per-batch `maven.log` artifact भी मौजूद हैं। पारा 3 static gate, पुराने identity gates तथा Android packaging/Lint steps हटे नहीं हैं। यह workflow-code inspection है; upstream की पुरानी bootstrap execution receipts को नया run नहीं कहा गया है।

## परिणाम और बचा हुआ gate

इस जाँच में retained gates, metadata या workflow का कोई integration blocker नहीं मिला। मूल [147-method CI](prior-ci-147.json) पारा 3 parent पर सफल था। दोनों parents का संयुक्त reader harness **150 methods** रखता है। नए 27-method केंद्रित run और पूरे 150-method CI की स्थिति [मुख्य रिपोर्ट](README.md) में अलग दर्ज है; इस review के समय उन्हें पास नहीं माना गया। अंतिम merge के लिए नए संयुक्त head पर पूरा native suite, offline checks, Android Lint और APK/AAB build सफल होना आवश्यक है।
