"""Exact successor hashes for the Para 14 follow-up to PR #145.

Old reading receipts keep their original inputs and digests. Other reviews
accept a successor only for the same path and exact predecessor bytes.
"""

TRANSITIONS = {
    'app/src/main/assets/easy-hindi/015.json': (
        '5b5ab16a09077962aaa7d244b864fdc2f0f143e5534c4c69696bc138af1d0159',
        '05a154a6aca4c74c62200858a024366fbbe24f8e8e091db572e43323f4a2946e'),
    'app/src/main/assets/easy-hindi/016.json': (
        'deb9972420995e14ff36baae63b72da174877c8faab841ef33872fed0a1fbb4e',
        'ac331b0273113d2b2470dae69216789905f6702be5b6b2b8f1aede59242a8bf6'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '062dee16abee1da371d4ae91fe9b36b23c0289faf610d0d263e976938f6d51fe',
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64'),
    'data/easy-hindi/015.json': (
        'a14ad8f3eda48e43edb23a85c8d5c23ac357ab85e4e22b434921759286157d22',
        'f489625e919fea186ed9deed03342096f9789cfed49d2ebb774051f5c3a8085c'),
    'data/easy-hindi/016.json': (
        '005fa54065b0fb6150b35225b64a5937968abb27db8a5c085a451ae66807f65f',
        '0662e28942c1414cefd35f9e0a73195dad78c03559e56af0a8f77b91fc4a828f'),
    'data/easy-hindi/manifest.json': (
        '062dee16abee1da371d4ae91fe9b36b23c0289faf610d0d263e976938f6d51fe',
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        '26da484c69a510e9c48e8857a18988943b1b51d4de10ad94b2b96f6c2fed3924',
        'ae36e1e3a88171f284640adc5268e2a7f1d9fffdc3384ee7a0b4205710c0f179'),
    'source-vault/easy-hindi/surah-015.json': (
        'f0efb4b23c80418e59d9419ebe13d69262f78a73261d3978fa1fd6b62e30b06b',
        '95f3f367427b99a12d697a92b468177e3d8b1dc65ae79d390739b28debe91022'),
    'source-vault/easy-hindi/surah-016.json': (
        '5cf0e105c1f155b6ca092f78f7f4e3f32ad9fc7f6faa4ae62291a271dbbaccf6',
        '92e4cfc97106293b29db56ea515fbd4a46d4cea8b7bf650ae65e0b4be7cbc458'),
    'tools/build_easy_hindi.py': (
        '3445499613b41e9c50d8ae93ef67cfcc19f827949c9cc105d5656d797a59116b',
        '42797af19515e241b73fa3641ccbed0817c77aaa90211d1f0e04ba436edad9df'),
    'tools/para17_publication.py': (
        'da041a4752c181ea458baa89f1fe8b5d67773cea6129a4470a45000afc58c483',
        'ac943d5382d532ae21d6a8d2d54e9c84faf4bc440cdc17cb816b1362ddefe39b'),
    'tools/test_easy_hindi_validation.py': (
        'a7ba5d580a8fec692728cb5ae83f1bb76f5ff3b53407851b2d78664128aec5a4',
        '8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453'),
    'tools/validate_easy_hindi.py': (
        'd8ed4b73467b3f878c866c065b5212ed8cb2e21ff4c71d39833895c43f8763eb',
        '0f5bc2e1503d9a57d781aabe5446b9675aa3cd73c551e5368b59558d2b7e931e'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        expected = transition[1]
    from para19_publication import published_digest as para19_digest
    return para19_digest(path, expected)
