"""Exact Para16 successors after the retained Para13 publication.

The original Para13 archives, scope and reading/publication receipts remain
unchanged. The Para16 verifier authenticates this baseline, every changed
file and every outside-Para16 content row before accepting these identities.
Baseline: 0fbb5720d13e34e6971e7b9830facc9f908377b1.
"""

PARA16_ADDED_METHODS = {
    'juzSixteenIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzSixteenOpeningWordsKeepTheirOwnIdentities',
    'juzSixteenReviewedLiteralTargetsAtBothWidths',
    'juzSixteenReviewedWordMeaningsAtBothWidths',
}

# Earlier gates retain their original method sets and explicitly add all named
# successors. No prior method is removed or hidden by a minimum-count check.
from para18_publication import ADDED_METHODS as PARA18_ADDED_METHODS
ADDED_METHODS = PARA16_ADDED_METHODS | PARA18_ADDED_METHODS

PARA13_ADDED_METHODS = {
    'paraThirteenOpeningWordsKeepTheirOwnIdentities',
    'paraThirteenWordReviewIndependentReverseTargetsAtBothWidths',
    'paraThirteenWordReviewIndividualMeaningsAndNotesAtBothWidths',
    'paraThirteenWordReviewLiteralSelectionsAtBothWidths',
}

# All earlier method inventories remain intact; the new review adds these five
# named checks, and the live Para 22 gate pins their complete source bytes.
from para22_publication import ADDED_NATIVE_METHODS
ADDED_METHODS = ADDED_METHODS | ADDED_NATIVE_METHODS

TRANSITIONS = {
    '.github/workflows/verify-offline-content.yml': (
        '790c2f4f75d6c520f97edf317baa58366f00ffc957012c4cd7cf3873a7403cf0',
        '1bdef75f5047b6b77351cd0c379699c191ba4ae993b67d85d56568a20a789bb8'),
    'app/src/main/assets/easy-hindi/018.json': (
        'c10e0019c3e40e9e6cb994577d673d08d56acc86d334675d7ba8d09e04f6a1be',
        '34af4df0f78541f40abdf124615f5893c245c2c27abfb6940fc8d70767979a2d'),
    'app/src/main/assets/easy-hindi/019.json': (
        'a320fe4f1910d6aa49520790cd080bf0754e8caba587e349905ebf77633b5690',
        '9991bcc4358cf5df3b183aa7c50699ed8bd7fdaead392a9c261bae5e492d1a9f'),
    'app/src/main/assets/easy-hindi/020.json': (
        '7f0806b31b47df5ccd9e10dcfc68d4bd4ef1d1fbf4853c7b812894c02865c3af',
        '553e051ecdf878f1a0d9b5c0aa75befa8cf19d7923d034d911f299c1cc171df8'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '323375a959b97bd8430e3f771245c31d8770ebad3a2fd7e80bd4632a3f4dea8a',
        '663d93beb129a2c6db9cbdfd588f3ef2c34e518c4d392da934e970887c8d0894'),
    'data/easy-hindi/018.json': (
        '71c3f65fe340e645ae68786b681e2cd41b6a8eb06b6f838f5c845e34d71b745a',
        'f2622d6e9fbc3da95399d5aeaff5a9d821bae3a2d4b413dee383849bc9aeee95'),
    'data/easy-hindi/019.json': (
        'cff5e9f70981d1c7def66d36796a181b240fe85b46d81a87bf534a8be830be60',
        '3ae974d29e26304c71160ab98210cb94d2402f8ad0efd07b0167437b28b507e1'),
    'data/easy-hindi/020.json': (
        '35c7c226edc2b9c4516b1fc657bc8dc718f7cf0961d234fe28487e8e570d8778',
        '69a78059ce3ba6d41d365b61af603c0bfea94b9faf1bdc8d5f8387d227e97537'),
    'data/easy-hindi/manifest.json': (
        '323375a959b97bd8430e3f771245c31d8770ebad3a2fd7e80bd4632a3f4dea8a',
        '663d93beb129a2c6db9cbdfd588f3ef2c34e518c4d392da934e970887c8d0894'),
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py': (
        'c41efb3d373ca636b530ba6912d8d7b8117e328ed1741f2269ecc2b3a4b1e17e',
        'ebf7248dd71a212d20224fc438819ea57b10300fc1fdbc441ff4e193c27bceaa'),
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py': (
        '5367a99d63407e4451431aa051be83130da59df86ec927ff0b9ed6e60ec12b97',
        '028150d65566110923d70f61493868b9562c28aacbfb9313d31c23d9c4b497d7'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/concurrent_upstream.py': (
        '1c9d2c8b97c4e29f1da8178c03dd6eeac7bc7a7055f55fa5057d6ad10e55057b',
        'bf88d9460d2a7eeca28ccdd827f4a0a7236825b6fff37de863a044de390e26b8'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/retained_identity.py': (
        'b675e0117b7307c9fd598d4aa8be30811e1fcd67c2cf3339654d69387adc321b',
        '54ca2a9d0243ecee2cff75b138ce24c23e0ebeb47e9c8bdab8e609a6f5013be6'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py': (
        '5e4cad598f0585e81f1c1e3d672d6a99efc7f381f1724f112b1d9e6f372a03bf',
        '510db3095f031e41938edd2921d9ca08f6dd2657ee2423fe9f1a2013811f89fe'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'ac78c2fc57747849f19e254ab0dad3571b42050f8cc4775edc84e11aa6d80da3',
        '26da484c69a510e9c48e8857a18988943b1b51d4de10ad94b2b96f6c2fed3924'),
    'source-vault/easy-hindi/surah-018.json': (
        '1ef69b5e2ba30713d6c69eb01c33b7d3d5aae7a6d276ebbb437dc0aa97b85041',
        '669f4a8ae5000f7da9ec36769874e03984aa0f2c35426195745e9ae826e6b444'),
    'source-vault/easy-hindi/surah-019.json': (
        'cc7df819799c4017169d4481fea2ec149d65fe77accee0a288a1e287bc0c1e38',
        '6cfa251c411a1006d7d23d921059c60babd84ea9dce330fe449098ce6b3e2cd9'),
    'source-vault/easy-hindi/surah-020.json': (
        'fe1d749af83c6f7b6010cc14344852b03b66670052a76eb457afe46d8fc6de82',
        '2b6f22b1b2865ab94237c0b4868a54f612f40551a562656d7fdcfccf27e393e9'),
    'tools/build_easy_hindi.py': (
        'af5f79c95f3b9ebc06877c36e691817b22e6f0c0b2552ab409962408111a9024',
        '1bcfe4d4d3389b2807537a8de7890e8eac9cd70f534981c8aa5e8da34da54fc9'),
    'tools/para15_publication.py': (
        '836ecddc425228a197df15ba212922941aaeb301f8524ebbce6665a4b057c54b',
        '171573cebb6cb326beff6374f562f2effd2ff8ea02ea0bde4595d9de54a85053'),
}


_precision_successor = None


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        expected = transition[1]
    from para17_publication import published_digest as para17_digest
    expected = para17_digest(path, expected)
    # Preserve every original publication transition. The next review advances
    # only the exact post-Para17/Para14 accepted-main predecessor through a pinned map.
    global _precision_successor
    if _precision_successor is None:
        import importlib.util
        from pathlib import Path
        path_to_helper = (Path(__file__).resolve().parents[1]
                          / 'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py')
        specification = importlib.util.spec_from_file_location('para16_precision_successor', path_to_helper)
        _precision_successor = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(_precision_successor)
    from para18_publication import published_digest as para18_digest
    from para23_29_integration import advance_digest as combined_digest
    from para23_25_integration import advance_digest as latest_digest
    return latest_digest(path, combined_digest(path, para18_digest(path, _precision_successor.published_digest(path, expected))))
