"""Reviewed Para 19 successor hashes for the retained publication checks."""

# Predecessor: 7c424a436025a85fb3f4b3a94ca7425663fa7b84
TRANSITIONS = {
    'app/src/main/assets/easy-hindi/025.json': (
        '775f773beb029b87f8006d03e975c93c977b078ccdf42c5700813867f360dcd7',
        '029c8fd6e929979f23765da05b53c139271b9159b657bf75df41ff2db5b134ec'),
    'app/src/main/assets/easy-hindi/026.json': (
        '524509095f6ace5372dc58b62881ecdb062f0f31bd706f6c8c1ba0e76e222e5b',
        '7de4139b5d234fa439995260dc364b7db1a2e90b2ce370fcfbd46eba959ce875'),
    'app/src/main/assets/easy-hindi/027.json': (
        '6de6d6e9dac9b02742d3cce8150344267acf576b1dfc6c20ecc30d1ae8ba46aa',
        'ddc272c9e952ea5e5d552f3231cb8a33ed79bf6754d490f00b0c8340080355c9'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64',
        '08bbf29e20178d7af7a9603da5021db39b808a1cfe8bdd2f74e38ad98c1f18e9'),
    'data/easy-hindi/025.json': (
        'f117b019ed6e251740d6d3dfcef0f7bae21a46664cf28ef04c53d36dfc9d89d4',
        '93f1aa0197b31a610f13204008263b1abe81270ea428b92caefc5664fe978741'),
    'data/easy-hindi/026.json': (
        'c36339728633567352f184c75c4495095c5aad093ed50cc35cab7c589832c657',
        '299532efad67407cff2ec0ec069a786f1c0c1872f9a789a4dc3e9ed446b16d2f'),
    'data/easy-hindi/027.json': (
        '714959c10d3476d50ffd02b0767091e8c73007a966da9068d51893edac35e218',
        '02a0b178c63eef34c1c058e8f592a0e29b688c999c6572ae2958500d467c787b'),
    'data/easy-hindi/manifest.json': (
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64',
        '08bbf29e20178d7af7a9603da5021db39b808a1cfe8bdd2f74e38ad98c1f18e9'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        'c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff',
        'd3e262ef1c31d8192dfb6213d3d38fd28d66dcf2ec8cd939ed2f2970f37f2418'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'ae36e1e3a88171f284640adc5268e2a7f1d9fffdc3384ee7a0b4205710c0f179',
        'fea1d59049592756937ca0b18c11ba73aa2ff40fbc566ff97b330a0036bd8199'),
    'source-vault/easy-hindi/surah-025.json': (
        'ea8d5a3d57c400dd7bee625fc8dc6335a40f5bd91262fcb0d74247fb31be2207',
        '9d73b142c956cb7667e87422700f5a83c7af3efad1016002f18a1f4e401f407a'),
    'source-vault/easy-hindi/surah-026.json': (
        '9920b6a3a7b908f64ac1e453076d6634249a7d7053fbc900233592ad13ca33d4',
        'fcae69ef8ba18d4c20e5840172761666e6394452c809fafb07b7160d143900c5'),
    'source-vault/easy-hindi/surah-027.json': (
        'b2d6fa09b8fde9cb3b45f573d78fdbc012b65f2c9e792dcfc54969fefc463439',
        '0389139b0b111cc18648a16d0cfd604290581ded2e4b8193ca537d398a98bff9'),
    'tools/build_easy_hindi.py': (
        '42797af19515e241b73fa3641ccbed0817c77aaa90211d1f0e04ba436edad9df',
        '0802193141b6a718c01fc2174e55bea7cd1856c94c999993a12d2e6af50503eb'),
    'tools/para14_publication.py': (
        '83ccf87f40e361c32cd3faa54bf935a69be214d526107e381d3dd419a7b57c46',
        '9780988aeeada6ae2b7da67dc2b61dabfd59e0972a72c30baabc02d0ce33d882'),
    'tools/test_easy_hindi_validation.py': (
        '8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453',
        '3d1226c1b3366be1234f784ebd9b316cc27423309c382adec7603758b4f90184'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
