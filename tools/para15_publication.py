"""Successor pins for earlier reviews that freeze files outside their own para.

Only an exact historical digest for the same path advances. Prior reading
receipts and the current runtime/data checks keep their original scope.
The baseline is main at 23160b24a604aee734f07bf6cd612562a80125a8.
"""

TRANSITIONS = {
    'app/src/main/assets/easy-hindi/017.json': (
        '0f04aafc1738d384cebf49a5417abe49701b6e0c5bee45288aa658b4428a09a4',
        'e68d6c428f43efe36cf15cde78cf995bc6531781831747ba45a6efb9f06fa11b'),
    'app/src/main/assets/easy-hindi/018.json': (
        'd5add1adfca0bf7c354401f3922a98108c85a6bac1eba4bc38c9127cf95cb8dc',
        '8ce7f2a7071af16d5c92d4cc4e65cb66d8219cebf16acc92976155e9f0ef6a48'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        'fe5660df39e4e98b6fdc792cc4b22e7199a35c6cbb22e83617af0637103e8802',
        'ecac97618dcf9ad55b889cc986bbfd5dcdf7ab8556e7f94ecec5f4644488ad47'),
    'data/easy-hindi/017.json': (
        '2382c9829d6f32c25a6d88e3fdc8a3a618084916e7ded86ed7d44413e3044e77',
        'a4f9e51e85e74a3f1752f4144fc41705e3284a5c723ace2f5538a784b478e8a7'),
    'data/easy-hindi/018.json': (
        '114d7d7fcdaafcad674669d640cdddf96d0e0a71816a0bb9df6793cb89466b51',
        '3d570733eabde2efdc7dce4d4b32f0a32d0df7c3174c58be42d0ee742c659d1e'),
    'data/easy-hindi/manifest.json': (
        'fe5660df39e4e98b6fdc792cc4b22e7199a35c6cbb22e83617af0637103e8802',
        'ecac97618dcf9ad55b889cc986bbfd5dcdf7ab8556e7f94ecec5f4644488ad47'),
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
        'aa084113c4c4742e62de0bde87642ba4d86bc122f32baa743380b4e35c5a4107'),
    'source-vault/easy-hindi/surah-017.json': (
        '9afab483b34820f82ed23e344d83062c224224b7816b07785715aeb73e5e087b',
        '138245441ce56a2c77000f4a2c19222f9c29897cc386e9f41bddbf400f7d52b5'),
    'source-vault/easy-hindi/surah-018.json': (
        '5a65616bdea2ec781a47c8efed4d5d21d38b27ef480d4ac4e98ed4105ba0c360',
        '2b8da97ccc94ff2bce34a9826d699279272ce0dd78e1aadb85f12f9c9af1f949'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
