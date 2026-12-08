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
        'dacb82cd7138bc487c2003ab0b146a796114f8b4501ee65c7f8c4c3d972cdaaf',
        'd4c4f7231719ce06ca9844e2f69dd59ece9ea156ab3c4e2406637db48e42f644'),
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
        'dacb82cd7138bc487c2003ab0b146a796114f8b4501ee65c7f8c4c3d972cdaaf',
        'd4c4f7231719ce06ca9844e2f69dd59ece9ea156ab3c4e2406637db48e42f644'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        '53130dde3683369481ea8b1889af5e6445d02b9f803696d85c98aea947a68783',
        '793c052c4063a74cc44ce793db91e32a729d227ea221feed4f95367b57da2a14'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'a4bf604bc367989b3e1f4db08ce808a7fc2c5f1be276b5e1c7d6820fddc3ca71',
        '955d6d0c617ec89b2ae8b1999a2b948ae72bf6cd8378458967a26b5bf588b550'),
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
        '6323132961330736888222a4668e7fb400bcf1bbec6e0b9dc5c15d0bd30ccab1',
        'feb8a0d2a4c161c494d004e77149a630e388a2b91827de88bdc9a209e948bfad'),
    'tools/para16_publication.py': (
        'fbfdac2503512de55ec888b60e319be5675b82b3cbc5f83ce28e72f0e0afa366',
        '4f1a8e536b463fa11ab533b51cd2baa5c30226904e23ddf3acdaa637fc057c89'),
    'tools/test_easy_hindi_validation.py': (
        'e37eafd8e33130d41ca952bb52a04b919df164133b1ba297afdb2cd2a8652dc7',
        '2c329eca72edd24bf9b9f29fec70f399968d6a51636816552dc94f937a5386f8'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
