"""Exact Para 16 successors for historical whole-file review pins.

The independently scoped Para 16 verifier authenticates the original snapshot,
every changed row and every preserved input before accepting these identities.
Earlier audit receipts and their original digests remain unchanged.
Baseline: df9bf2f7464056d071d3d8cd7e30392a1a50b47b.
"""

ADDED_METHODS = {
    'juzSixteenReviewedLiteralTargetsAtBothWidths',
    'juzSixteenIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzSixteenReviewedWordMeaningsAtBothWidths',
    'juzSixteenOpeningWordsKeepTheirOwnIdentities',
}

TRANSITIONS = {
    '.github/workflows/verify-offline-content.yml': (
        '038cffeedad77c5b77af525c89dc8a3491d822f1af0e5b477a345eaa68839f60',
        '766480e582cec87be1bf06995d448c1814d7b3893cc384aa3df7b9d561042a60'),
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
        'a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2',
        '44b04a415d9be2483453e887e7388af6731b09875f5250141cc645238faaac8d'),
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
        'a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2',
        '44b04a415d9be2483453e887e7388af6731b09875f5250141cc645238faaac8d'),
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py': (
        '603a38470ccd5e68ddda25dd2fecd57cee436bf00790602a8a8593321b5e993f',
        '776879a6bfd5c2846e82edfb26e9b9f193fa49b9675b0ddff537b83362c34ee0'),
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py': (
        '9b53e26226ef5d62972c28358ba6b9822ad2af76713e6a332950c32d5d0b1032',
        '5a10f41fece05c4255c37d6544d0e4d8ac3265fab8a814d2f9dd5ed50eaee392'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        '13fa559f6b0d75404823835b4c3467f99154be01578384a11d9eea3c58744b27',
        '1ff253faf9fab9f90dc31ba6e82da5903728f4ef8a8be2c937c112e21e31673f'),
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
        '16ca45ffec06190d3816f3938c48499ad54090b22ff9cab3cc6cf73823bc3a8f',
        '4ea7a170c43ce5e3b4f4bf3954193ede13fa27684e55cdb3938ba740986001ca'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
