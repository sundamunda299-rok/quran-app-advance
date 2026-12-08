"""Exact Para 18 successors for the retained Hindi review gates.

Only a recorded predecessor may advance to its reviewed successor. The Para 18
gate independently checks the baseline, every changed row and preserved content.
"""

ADDED_METHODS = {
    'juzEighteenReviewedLiteralTargetsAtBothWidths',
    'juzEighteenIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzEighteenContinuedVerbsOpenTheirExactArabicWord',
    'juzEighteenReviewedWordMeaningsAtBothWidths',
    'juzEighteenOpeningWordsKeepTheirOwnIdentities',
    'juzEighteenReviewedClausesKeepTheirBoundariesAndNotes',
}

# Exact reviewed predecessor and successor bytes; never inferred at verification.
TRANSITIONS = {
    '.github/workflows/verify-offline-content.yml': (
        '1bdef75f5047b6b77351cd0c379699c191ba4ae993b67d85d56568a20a789bb8',
        'acc5b33139d36a01504a2d9ee0262e4965888b71b0cb1279cd6cae622f813be3'),
    'app/src/main/assets/easy-hindi/023.json': (
        '3b59fb75fd8fcf9e91ec0460fcc7e0b507aff4356fdab7845efb0f250b6726b7',
        '237f56103ca9ab84be90366cf7057e54938c848b0f1558ae4fbb792402c7e1da'),
    'app/src/main/assets/easy-hindi/024.json': (
        '6418146f4660c78d6d6df98915b0e5517c323acdf5f7835e4b73fb5beb43aa59',
        '179470c8a03fc43791b0229f4d3f8e4a9223bfb578ae2bb99d6511767f10e6e1'),
    'app/src/main/assets/easy-hindi/025.json': (
        '775f773beb029b87f8006d03e975c93c977b078ccdf42c5700813867f360dcd7',
        'ac1a2d1682fa4d198c1ee10fe88be3780c79fd19a093650a2baeb4bcd2525b30'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64',
        'ddf95eb8a6a9783aa37eca1eebfbe4f1e88e162ce09396ff17028383bfb2169f'),
    'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java': (
        '3ffc4bd3065b3ad645a614b31d4e0f99c59a24c40c20424d2a9fe986b07d0ea2',
        '57d001edcdbed0e1c2bde883e1d8564fa7cf380db3da7bd5e53a0552a690befa'),
    'data/easy-hindi/023.json': (
        '223fc819577e525a6f82fd10fdfe0bb78b1d9db86a37fcdd0055ddac42c67fa2',
        '3a204f7b31103b55a47bbc2e49000f47092e96990face066f5194a2b15578f5e'),
    'data/easy-hindi/024.json': (
        'af845379115643dc089cfe668cb7e2735272a4be363de918604fa0d92aa0865d',
        'd17de6c0557c9569594263b4c5c14c0df851c8c2cd03153892075b4186100bca'),
    'data/easy-hindi/025.json': (
        'f117b019ed6e251740d6d3dfcef0f7bae21a46664cf28ef04c53d36dfc9d89d4',
        '15e24c74155305016c7101219e71420295fdec70832f4224c5220e9b12373858'),
    'data/easy-hindi/manifest.json': (
        '966204139c9159f4a6dd4be09e5fad81967527eacf7990b9ad0bb7933475ba64',
        'ddf95eb8a6a9783aa37eca1eebfbe4f1e88e162ce09396ff17028383bfb2169f'),
    'docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08/verify.py': (
        'b4e0dca9c7ad9654a5f598f833bec75f3c86494656a8a8bbb97934ca46b78c50',
        'b10bef12a7d033193157b4e205bf2ad1fdd0efb56ad17ffffff00142c661036f'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        'c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff',
        '91540959a2d33095f1d2e758fed2280a8729065288a84b6e9960865e44b4b5cd'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'ae36e1e3a88171f284640adc5268e2a7f1d9fffdc3384ee7a0b4205710c0f179',
        '885993e45793fdce682d1f9b8206811c132d436b4801251119674da1a7d913e5'),
    'source-vault/easy-hindi/surah-023.json': (
        '00d70cb0c51731764a0b6a4d14a40781ed82f42d76ba0181cda2c8a581e73543',
        '1e2a90e5e55101c039b69138d3534587f0ff8f46b87df5658c591b9dd7fa1a58'),
    'source-vault/easy-hindi/surah-024.json': (
        '70297fd1bbc9d1f91c3ebef3089988a8c578eae5d72aeaf6d8210c3ca2ce2e44',
        '3695d1e1d463ccf6699b45be0f196cdef6da0dd45ac50867d53c3368cb6536ae'),
    'source-vault/easy-hindi/surah-025.json': (
        'ea8d5a3d57c400dd7bee625fc8dc6335a40f5bd91262fcb0d74247fb31be2207',
        '0bada11c21210e5432ae720d6206c6def26094b77d2efab58165368d9b8718e3'),
    'tools/build_easy_hindi.py': (
        '42797af19515e241b73fa3641ccbed0817c77aaa90211d1f0e04ba436edad9df',
        '317d6cb50e98920806f8497eae46267a722cce51dbafc3b7cdbf94a9a5c70c94'),
    'tools/para16_publication.py': (
        'c706f6fa57df3a9a34a8ac226f5cd174eb44c83f0a4979103708ed3510be5061',
        'd1d48a9a36d3efc28c692aeb093d88c30de082715d5e0c639f70a1af11e884c8'),
    'tools/para17_publication.py': (
        'ac943d5382d532ae21d6a8d2d54e9c84faf4bc440cdc17cb816b1362ddefe39b',
        '49e23acf2c0c09211e1779373062451e944f1dea7ac1b4496eb2c839420b72ca'),
    'tools/test_easy_hindi_validation.py': (
        '8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453',
        '766d118bf4085c9d9430a173bdd8b85a57e6391fa97bd47cc3eb0172d2103eca'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
