"""Exact successor hashes for the Para 14 follow-up to PR #145.

Old reading receipts keep their original inputs and digests. Other reviews
accept a successor only for the same path and exact predecessor bytes.
"""

from para15_publication import published_digest as para15_digest


TRANSITIONS = {
    'app/src/main/assets/easy-hindi/015.json': (
        '5b5ab16a09077962aaa7d244b864fdc2f0f143e5534c4c69696bc138af1d0159',
        '05a154a6aca4c74c62200858a024366fbbe24f8e8e091db572e43323f4a2946e'),
    'app/src/main/assets/easy-hindi/016.json': (
        'deb9972420995e14ff36baae63b72da174877c8faab841ef33872fed0a1fbb4e',
        'ac331b0273113d2b2470dae69216789905f6702be5b6b2b8f1aede59242a8bf6'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '323375a959b97bd8430e3f771245c31d8770ebad3a2fd7e80bd4632a3f4dea8a',
        '096af76fe91a76758d30b542388faa31a62d431ad652d9efb69ff86d84deed74'),
    'data/easy-hindi/015.json': (
        'a14ad8f3eda48e43edb23a85c8d5c23ac357ab85e4e22b434921759286157d22',
        'f489625e919fea186ed9deed03342096f9789cfed49d2ebb774051f5c3a8085c'),
    'data/easy-hindi/016.json': (
        '005fa54065b0fb6150b35225b64a5937968abb27db8a5c085a451ae66807f65f',
        '0662e28942c1414cefd35f9e0a73195dad78c03559e56af0a8f77b91fc4a828f'),
    'data/easy-hindi/manifest.json': (
        '323375a959b97bd8430e3f771245c31d8770ebad3a2fd7e80bd4632a3f4dea8a',
        '096af76fe91a76758d30b542388faa31a62d431ad652d9efb69ff86d84deed74'),
    'docs/easy-hindi-reviews/juz-12-deep-review-2026-12-08/retained_identity.py': (
        '0784480bf30347fe7e27558854a96c439f0e9d047b5de7bca7c2e29271d6cc5b',
        '1db5f34846e02588fb24003c534b373eac6d8aa5cd4e6fea51ceb4546ba83165'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/concurrent_upstream.py': (
        '1c9d2c8b97c4e29f1da8178c03dd6eeac7bc7a7055f55fa5057d6ad10e55057b',
        '3cdb809ec6dc32889272a7dfaa772c10cd3f47369c6472ea867df5262b5f843f'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/retained_identity.py': (
        'b675e0117b7307c9fd598d4aa8be30811e1fcd67c2cf3339654d69387adc321b',
        'ebd9261138b03067427c912df4f8d6ddf991047df4303fa661916b667875a76e'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py': (
        '5e4cad598f0585e81f1c1e3d672d6a99efc7f381f1724f112b1d9e6f372a03bf',
        '8f72558d3fe197494c16a0c0d13963eb8f9bec92ad8b5f5ab52d4d2ebaa558e3'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        'ac78c2fc57747849f19e254ab0dad3571b42050f8cc4775edc84e11aa6d80da3',
        '977011e913684933da29ff8fe45192ba9882e8c5fc3aeb85ab6399d6d2a2fefb'),
    'source-vault/easy-hindi/surah-015.json': (
        'f0efb4b23c80418e59d9419ebe13d69262f78a73261d3978fa1fd6b62e30b06b',
        '95f3f367427b99a12d697a92b468177e3d8b1dc65ae79d390739b28debe91022'),
    'source-vault/easy-hindi/surah-016.json': (
        '5cf0e105c1f155b6ca092f78f7f4e3f32ad9fc7f6faa4ae62291a271dbbaccf6',
        '92e4cfc97106293b29db56ea515fbd4a46d4cea8b7bf650ae65e0b4be7cbc458'),
    'tools/build_easy_hindi.py': (
        'af5f79c95f3b9ebc06877c36e691817b22e6f0c0b2552ab409962408111a9024',
        '8c00f1eef83236916969eb7fa0e6ebfcbadcb7af1b160c634127e483f9868a11'),
    'tools/test_easy_hindi_validation.py': (
        '8c5ca1a2d778cc95ce02dc83d6103c33ff02325e8310b4a272309725329f50c8',
        '19bb9ed9c95430ab4aacd8bbd6f8f46839ac2653fd8cd25162ad18815b32157b'),
    'tools/validate_easy_hindi.py': (
        'd8ed4b73467b3f878c866c065b5212ed8cb2e21ff4c71d39833895c43f8763eb',
        '0f5bc2e1503d9a57d781aabe5446b9675aa3cd73c551e5368b59558d2b7e931e'),
}


def published_digest(path, expected):
    expected = para15_digest(path, expected)
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
