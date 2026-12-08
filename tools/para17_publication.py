"""Exact Para 17 publication identities for the retained Hindi review gates."""

# Baseline: ae1e0f0353ec198cfe7c187e5ac1bcc74e98a217
TRANSITIONS = {
    'app/src/main/assets/easy-hindi/021.json': (
        '3a81833b443d179849faeef25418701bab45657d4022eca8adca00b0c2d58f0c',
        '1e9e5604279d997fad65e84e6b16d90285280d402c62d0579262f4e696e6baeb'),
    'app/src/main/assets/easy-hindi/022.json': (
        '4652c31285767786c05edc7e03d77e596ade57dc19d01b2253e8c25eccf0095f',
        'c6caba672890d1ff7548a2be395c763a6b9efb433dbb889ad4ff7ab01b7b2e98'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '663d93beb129a2c6db9cbdfd588f3ef2c34e518c4d392da934e970887c8d0894',
        '062dee16abee1da371d4ae91fe9b36b23c0289faf610d0d263e976938f6d51fe'),
    'data/easy-hindi/021.json': (
        '7d57b855f6861864548ec451ab678621c22f58cfa8a53c0dc8b6a0cf5f7edaab',
        'a0ad8942a6bcacbc8ba801c5bd0d0e9e5b69ab2fdd8e2aa9a6ece5fd05c07aea'),
    'data/easy-hindi/022.json': (
        '53bd4edeb3a3ad8530ffa066f8e9daad9fab5ce3dc319e1ec5ad022e80c6b762',
        'bbcdc7ccbce14b10caa3d6377099bdf1d779349ae4ad57d760da5f7295827fec'),
    'data/easy-hindi/manifest.json': (
        '663d93beb129a2c6db9cbdfd588f3ef2c34e518c4d392da934e970887c8d0894',
        '062dee16abee1da371d4ae91fe9b36b23c0289faf610d0d263e976938f6d51fe'),
    'docs/easy-hindi-reviews/juz-16-deep-review-2026-12-08/verify.py': (
        '458ecdc063c966e94bc5120c616c6b501c662199c1e8b1221be324ab4d9afca2',
        'b4e0dca9c7ad9654a5f598f833bec75f3c86494656a8a8bbb97934ca46b78c50'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        '9d1410e1bb574da55aef24d770aadfc876670744a5dad3e94cc3f3355de0f9f2',
        'c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff'),
    'source-vault/easy-hindi/surah-021.json': (
        '69f9b2d5c3f052ab251bac7151e6f49a0640a4e3f836bbab22392171731496a4',
        'db912568e89666d1d461b2eb153a9aaf683c32dfca4416eb0f2a210e33ef227d'),
    'source-vault/easy-hindi/surah-022.json': (
        'f842defed3f027f0d38a2487252aacd6233466f15fb636eb86551c498f73644c',
        '8b24d2b1993f07738567fd5d047ba3b751d2620c1595f7c35c34b026d840345b'),
    'tools/build_easy_hindi.py': (
        '1bcfe4d4d3389b2807537a8de7890e8eac9cd70f534981c8aa5e8da34da54fc9',
        '3445499613b41e9c50d8ae93ef67cfcc19f827949c9cc105d5656d797a59116b'),
    'tools/para16_publication.py': (
        '9d26a6222d34876b8ed79a30999643f04860b53659cf206b95b47061028f145f',
        'c706f6fa57df3a9a34a8ac226f5cd174eb44c83f0a4979103708ed3510be5061'),
    'tools/test_easy_hindi_validation.py': (
        '8c5ca1a2d778cc95ce02dc83d6103c33ff02325e8310b4a272309725329f50c8',
        'a7ba5d580a8fec692728cb5ae83f1bb76f5ff3b53407851b2d78664128aec5a4'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        expected = transition[1]
    from para14_publication import published_digest as para14_digest
    from para18_publication import published_digest as para18_digest
    return para18_digest(path, para14_digest(path, expected))
