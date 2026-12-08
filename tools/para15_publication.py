"""Successor pins for earlier reviews that freeze files outside their own para.

Only an exact historical digest for the same path advances. Prior reading
receipts and the current runtime/data checks keep their original scope.
The baseline is main at 23160b24a604aee734f07bf6cd612562a80125a8.
"""

TRANSITIONS = {
    'app/src/main/assets/easy-hindi/017.json': (
        '0f04aafc1738d384cebf49a5417abe49701b6e0c5bee45288aa658b4428a09a4',
        '7a3674a3edd2694dfb82eef88616e44945d6b0dc3981b5006a496883c01e6263'),
    'app/src/main/assets/easy-hindi/018.json': (
        'd5add1adfca0bf7c354401f3922a98108c85a6bac1eba4bc38c9127cf95cb8dc',
        'c10e0019c3e40e9e6cb994577d673d08d56acc86d334675d7ba8d09e04f6a1be'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        'fe5660df39e4e98b6fdc792cc4b22e7199a35c6cbb22e83617af0637103e8802',
        'a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2'),
    'data/easy-hindi/017.json': (
        '2382c9829d6f32c25a6d88e3fdc8a3a618084916e7ded86ed7d44413e3044e77',
        '7753dd2c59912df73c2472002aa51aac6ca4c73b45d4c02438d3297713b7cb4d'),
    'data/easy-hindi/018.json': (
        '114d7d7fcdaafcad674669d640cdddf96d0e0a71816a0bb9df6793cb89466b51',
        '71c3f65fe340e645ae68786b681e2cd41b6a8eb06b6f838f5c845e34d71b745a'),
    'data/easy-hindi/manifest.json': (
        'fe5660df39e4e98b6fdc792cc4b22e7199a35c6cbb22e83617af0637103e8802',
        'a18d18c5782aa221cc2ddfc55f680e051830124919995e4462ef0fb7dc6537b2'),
    'docs/easy-hindi-reviews/juz-02-word-review-2026-12-07/verify.py': (
        '00d7f14e498a7e7cf3d67a9340a776183327b5b3e24092f5214156316b62336f',
        '731dbe14f554c3c505213d7dfb4981513a7ff47fa9838fc0ff3e21a52c736df8'),
    'docs/easy-hindi-reviews/juz-11-word-review-2026-12-07/verify.py': (
        '946172f24b06a30cdca11f5c7e882ad6a9de81ddfc7af7d95a98bb758c5c09ec',
        '603a38470ccd5e68ddda25dd2fecd57cee436bf00790602a8a8593321b5e993f'),
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/retained_identity.py': (
        'ecfc448bf055d4f23358c500b4fb5954d2ed5d3e3b023561a0697ae3dba8202e',
        '5b77f79aad5d72439d1e08d95cdf1cebbe3b1cf5eab5cb6c673b0762852a79fe'),
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/verify.py': (
        '370b5ab38a97087b2c4efde5db79ccd85e86ce8d581df69125afeed93a701037',
        '9b53e26226ef5d62972c28358ba6b9822ad2af76713e6a332950c32d5d0b1032'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'ede5946ba94ee010c146ea12ba847af86aeaec29000eccad4e6000efe10620b5',
        '13fa559f6b0d75404823835b4c3467f99154be01578384a11d9eea3c58744b27'),
    'source-vault/easy-hindi/surah-017.json': (
        '9afab483b34820f82ed23e344d83062c224224b7816b07785715aeb73e5e087b',
        '47c726aa260ab7f531d5778ddef8dd6f4d601b923328db03d20dec1005111aa1'),
    'source-vault/easy-hindi/surah-018.json': (
        '5a65616bdea2ec781a47c8efed4d5d21d38b27ef480d4ac4e98ed4105ba0c360',
        '1ef69b5e2ba30713d6c69eb01c33b7d3d5aae7a6d276ebbb437dc0aa97b85041'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        expected = transition[1]
    # The later Para 16 publication has its own exact, scope-checked successor
    # pins. Keep every historical predecessor intact when following that chain.
    from para16_publication import published_digest as para16_digest
    return para16_digest(path, expected)
