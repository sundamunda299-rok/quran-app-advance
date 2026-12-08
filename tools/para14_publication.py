"""Exact successor hashes for the Para 14 and Para 20 follow-up reviews.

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


# Para 20 follows 7c424a436025a85fb3f4b3a94ca7425663fa7b84.
PARA20_TRANSITIONS = {
    'app/src/main/assets/easy-hindi/027.json': (
        '6de6d6e9dac9b02742d3cce8150344267acf576b1dfc6c20ecc30d1ae8ba46aa',
        '29108013465b5946a7437add3703387f41884a5bfcb42f4533a142f02f7ba9cd'),
    'app/src/main/assets/easy-hindi/028.json': (
        '8b211040923c315a3f6528b317fb0bb317d3a0bc2d52bc3ef37979e3f238ce4d',
        'e9b30f6daa64768d0df9310cb9423d40e1921a39a4c7a0b09e56b1cd7d91f4d0'),
    'app/src/main/assets/easy-hindi/029.json': (
        '86fdc111731badbad6ce3355203c74160175dc12efc9cc1b028432132740529d',
        'f9f662e905b40427d4a47a7431fa99b178480e0e92d4fda8baa1c34074f80d0e'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64',
        '9e9cd0b229b2f45a3072023fa9f82f8180cab3415900aca5d2fe3938eba9c492'),
    'data/easy-hindi/027.json': (
        '714959c10d3476d50ffd02b0767091e8c73007a966da9068d51893edac35e218',
        'cde4d00f40642d0356f56a446e6b13b15476bf2ce4f652880a3db070a4a2d173'),
    'data/easy-hindi/028.json': (
        'f7f6c4d6e8ced71434b2c438f3ecd5821efe81aaef219a9be9c6ff2003856627',
        'f0b805c17fba4f5d07da763ce4395131ac93386824f4de987a2e72de98266ae6'),
    'data/easy-hindi/029.json': (
        '933145d27ce94f36a082120f718a2c55a499e82f0316c84bf6e43b2cf08a2269',
        'b34c1a38ec4564c35adebe77e4bf0cc0bc818e3dc5829626c2266b6f666ea49c'),
    'data/easy-hindi/manifest.json': (
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64',
        '9e9cd0b229b2f45a3072023fa9f82f8180cab3415900aca5d2fe3938eba9c492'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        'c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff',
        '53130dde3683369481ea8b1889af5e6445d02b9f803696d85c98aea947a68783'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'ae36e1e3a88171f284640adc5268e2a7f1d9fffdc3384ee7a0b4205710c0f179',
        'a61deb21ede3cd4a4a992bb31c235c7ec540eff8ce8933e0ea3da219bf927533'),
    'source-vault/easy-hindi/surah-027.json': (
        'b2d6fa09b8fde9cb3b45f573d78fdbc012b65f2c9e792dcfc54969fefc463439',
        '432ce51ff3acaf63ec721f54a5ba192411dfee8e2c2063626b50828ff936a058'),
    'source-vault/easy-hindi/surah-028.json': (
        'df53dd04e32d185dc3df4c9eb8adf9cd3efb03eb9354e438355edbc992eff17a',
        '90b91df1547f121a2cd8c9d14091040b8c53c5392a68bc73f580b0d80b324a93'),
    'source-vault/easy-hindi/surah-029.json': (
        'aafd78ae640f08f07953e21a70cbbc60f56ab3e5eb643c318d22efb064e310dd',
        'ae2ebe3f05bf7e511f6ec280c1d490bacee4a4d46f2998b18b34ced685e8fc23'),
    'tools/build_easy_hindi.py': (
        '42797af19515e241b73fa3641ccbed0817c77aaa90211d1f0e04ba436edad9df',
        '433cce4e2578726d8e117c387b3e21e57ce84ea705cf45cc62f43d92ac956f6d'),
    'tools/test_easy_hindi_validation.py': (
        '8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453',
        'e37eafd8e33130d41ca952bb52a04b919df164133b1ba297afdb2cd2a8652dc7'),
}

def published_digest(path, expected):
    for publication in (TRANSITIONS, PARA20_TRANSITIONS):
        transition = publication.get(path)
        if transition and expected == transition[0]:
            expected = transition[1]
    return expected
