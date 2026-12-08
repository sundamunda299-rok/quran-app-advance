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
        '029c8fd6e929979f23765da05b53c139271b9159b657bf75df41ff2db5b134ec',
        '07f4bb87a788f407201495e28afc5617ae706607db411df585a8ab6ae1ac04de'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        'de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4',
        '3ef1ea99a2364b68e3a9289c2687d3a6a0904d22d76bb965b7a81fee04fa2002'),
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
        '93f1aa0197b31a610f13204008263b1abe81270ea428b92caefc5664fe978741',
        '3c3cae176d7cf0e029f64ac2c906a907ac6b7516a3be3c32d54822cb2c3331e9'),
    'data/easy-hindi/manifest.json': (
        'de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4',
        '3ef1ea99a2364b68e3a9289c2687d3a6a0904d22d76bb965b7a81fee04fa2002'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        '4ca28c0932471b661936a5e825515ea8948123abb462ac88a051cf2fc3589f83',
        '80d869badd499edd427c1063041e25d5810f2a0e8cad5ed689b683598d788f0a'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        '90a5f74426ef7712347c3b923545979bd098eedefedd13bd2b5420f05d315b5e',
        '495e8d6d51de85bc3ce163b1f9054e08577c4cc928d84d2dfb9536e00486f9b5'),
    'source-vault/easy-hindi/surah-023.json': (
        '00d70cb0c51731764a0b6a4d14a40781ed82f42d76ba0181cda2c8a581e73543',
        '1e2a90e5e55101c039b69138d3534587f0ff8f46b87df5658c591b9dd7fa1a58'),
    'source-vault/easy-hindi/surah-024.json': (
        '70297fd1bbc9d1f91c3ebef3089988a8c578eae5d72aeaf6d8210c3ca2ce2e44',
        '3695d1e1d463ccf6699b45be0f196cdef6da0dd45ac50867d53c3368cb6536ae'),
    'source-vault/easy-hindi/surah-025.json': (
        '9d73b142c956cb7667e87422700f5a83c7af3efad1016002f18a1f4e401f407a',
        'b7dc7f0dc9370b8a955fa6402cb5eac3c81d57ec5a49bb013d3cd5059a53a57a'),
    'tools/build_easy_hindi.py': (
        'f6ba09350a011263c474f424939e627e158553825def0cca2c9a6b943ad20d10',
        'f96f89e89b3973e84804efa0f4a4c419ee88d22907d27eb8db1c7aba38ae99a4'),
    'tools/para16_publication.py': (
        'fbfdac2503512de55ec888b60e319be5675b82b3cbc5f83ce28e72f0e0afa366',
        '4f1a8e536b463fa11ab533b51cd2baa5c30226904e23ddf3acdaa637fc057c89'),
    'tools/test_easy_hindi_validation.py': (
        '8d7efa428f0b52071ea4c6ae396fae5fbef35a544ceb41d61e0f7f25f15fe162',
        'ba097ad1faf2e072c74938aff31e8f7c2187eef41e9a6aa777935fb51a7707e1'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
