"""Exact successor hashes for the Para 14 follow-up to PR #145.

Old reading receipts keep their original inputs and digests. Other reviews
accept a successor only for the same path and exact predecessor bytes.
"""

TRANSITIONS = {
    'app/src/main/assets/easy-hindi/015.json': (
        '5b5ab16a09077962aaa7d244b864fdc2f0f143e5534c4c69696bc138af1d0159',
        '05a154a6aca4c74c62200858a024366fbbe24f8e8e091db572e43323f4a2946e'),
    'app/src/main/assets/easy-hindi/016.json': (
        'deb9972420995e14ff36baae63b72da174877c8faab841ef33872fed0a1fbb4e',
        'ac331b0273113d2b2470dae69216789905f6702be5b6b2b8f1aede59242a8bf6'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '663d93beb129a2c6db9cbdfd588f3ef2c34e518c4d392da934e970887c8d0894',
        'b15471cc0dc08eb043113461726dc1a3f0df2ec2727d4ef57c8e1154d3a1c15d'),
    'data/easy-hindi/015.json': (
        'a14ad8f3eda48e43edb23a85c8d5c23ac357ab85e4e22b434921759286157d22',
        'f489625e919fea186ed9deed03342096f9789cfed49d2ebb774051f5c3a8085c'),
    'data/easy-hindi/016.json': (
        '005fa54065b0fb6150b35225b64a5937968abb27db8a5c085a451ae66807f65f',
        '0662e28942c1414cefd35f9e0a73195dad78c03559e56af0a8f77b91fc4a828f'),
    'data/easy-hindi/manifest.json': (
        '663d93beb129a2c6db9cbdfd588f3ef2c34e518c4d392da934e970887c8d0894',
        'b15471cc0dc08eb043113461726dc1a3f0df2ec2727d4ef57c8e1154d3a1c15d'),
    'docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08/verify.py': (
        '458ecdc063c966e94bc5120c616c6b501c662199c1e8b1221be324ab4d9afca2',
        '36c97a683ac46002b5eac8c99d0244ae8fe6a7cb05f7363b83de9a6ce73ca28d'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        '26da484c69a510e9c48e8857a18988943b1b51d4de10ad94b2b96f6c2fed3924',
        'ae36e1e3a88171f284640adc5268e2a7f1d9fffdc3384ee7a0b4205710c0f179'),
    'source-vault/easy-hindi/surah-015.json': (
        'f0efb4b23c80418e59d9419ebe13d69262f78a73261d3978fa1fd6b62e30b06b',
        '95f3f367427b99a12d697a92b468177e3d8b1dc65ae79d390739b28debe91022'),
    'source-vault/easy-hindi/surah-016.json': (
        '5cf0e105c1f155b6ca092f78f7f4e3f32ad9fc7f6faa4ae62291a271dbbaccf6',
        '92e4cfc97106293b29db56ea515fbd4a46d4cea8b7bf650ae65e0b4be7cbc458'),
    'tools/build_easy_hindi.py': (
        '1bcfe4d4d3389b2807537a8de7890e8eac9cd70f534981c8aa5e8da34da54fc9',
        'c26e334d07ff4f49b16d0367d7befecae82af6343acde6e49d5ceb24ec163bc1'),
    'tools/para16_publication.py': (
        '9d26a6222d34876b8ed79a30999643f04860b53659cf206b95b47061028f145f',
        'dcd205c28d371d9659ef36d357b2bdb4ea37d2abe50ad6bc3803a75a818296c9'),
    'tools/test_easy_hindi_validation.py': (
        '8c5ca1a2d778cc95ce02dc83d6103c33ff02325e8310b4a272309725329f50c8',
        '19bb9ed9c95430ab4aacd8bbd6f8f46839ac2653fd8cd25162ad18815b32157b'),
    'tools/validate_easy_hindi.py': (
        'd8ed4b73467b3f878c866c065b5212ed8cb2e21ff4c71d39833895c43f8763eb',
        '0f5bc2e1503d9a57d781aabe5446b9675aa3cd73c551e5368b59558d2b7e931e'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
