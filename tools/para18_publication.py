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
        'f8b105c4282aa38f07a1f78bb7d8d17d35104b6cc9531123f7de676231c7c76a',
        'b26a33c516a8c5898b26af6d030705b903073f6a071516eda7c2f2eedf09faea'),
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
        '8dc882212dff68380a0f647c6b1d12e1a0e72fc3bf2213261908c910076656aa',
        '06fc8329bf85980d0f2cfd549165d682383dcb4a1b273d3c37b69d7ef1e114b6'),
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
        '8dc882212dff68380a0f647c6b1d12e1a0e72fc3bf2213261908c910076656aa',
        '06fc8329bf85980d0f2cfd549165d682383dcb4a1b273d3c37b69d7ef1e114b6'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        'c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff',
        '91540959a2d33095f1d2e758fed2280a8729065288a84b6e9960865e44b4b5cd'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        '855a174ccd44a6bc22d06853db57b4ff2b69f3d77d636502f511e2a41cd58456',
        'fe535dc1737f65fbabdde438cdf7c22886dd938630a403439913612020d3f516'),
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
        '203893078877411856834d1ccf94b932bca835bacf609ae7fdfc4417d2dbfc1b',
        'b3ce5c402be6ee67e4b9fa5a4f0664b05362879203ded7c09a82fab2648b6c8a'),
    'tools/para16_publication.py': (
        'fbfdac2503512de55ec888b60e319be5675b82b3cbc5f83ce28e72f0e0afa366',
        '4f1a8e536b463fa11ab533b51cd2baa5c30226904e23ddf3acdaa637fc057c89'),
    'tools/test_easy_hindi_validation.py': (
        '8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453',
        '766d118bf4085c9d9430a173bdd8b85a57e6391fa97bd47cc3eb0172d2103eca'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
