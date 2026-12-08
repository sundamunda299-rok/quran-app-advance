"""Exact Para 17 publication identities for the retained Hindi review gates."""

# Baseline: 0fbb5720d13e34e6971e7b9830facc9f908377b1
TRANSITIONS = {
    'app/src/main/assets/easy-hindi/021.json': (
        '3a81833b443d179849faeef25418701bab45657d4022eca8adca00b0c2d58f0c',
        '1e9e5604279d997fad65e84e6b16d90285280d402c62d0579262f4e696e6baeb'),
    'app/src/main/assets/easy-hindi/022.json': (
        '4652c31285767786c05edc7e03d77e596ade57dc19d01b2253e8c25eccf0095f',
        'c6caba672890d1ff7548a2be395c763a6b9efb433dbb889ad4ff7ab01b7b2e98'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '323375a959b97bd8430e3f771245c31d8770ebad3a2fd7e80bd4632a3f4dea8a',
        '37131744a02d32a796fc7781cdebd9d125b9f421ee28078e810232b05ed91fae'),
    'data/easy-hindi/021.json': (
        '7d57b855f6861864548ec451ab678621c22f58cfa8a53c0dc8b6a0cf5f7edaab',
        'a0ad8942a6bcacbc8ba801c5bd0d0e9e5b69ab2fdd8e2aa9a6ece5fd05c07aea'),
    'data/easy-hindi/022.json': (
        '53bd4edeb3a3ad8530ffa066f8e9daad9fab5ce3dc319e1ec5ad022e80c6b762',
        'bbcdc7ccbce14b10caa3d6377099bdf1d779349ae4ad57d760da5f7295827fec'),
    'data/easy-hindi/manifest.json': (
        '323375a959b97bd8430e3f771245c31d8770ebad3a2fd7e80bd4632a3f4dea8a',
        '37131744a02d32a796fc7781cdebd9d125b9f421ee28078e810232b05ed91fae'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/concurrent_upstream.py': (
        '1c9d2c8b97c4e29f1da8178c03dd6eeac7bc7a7055f55fa5057d6ad10e55057b',
        '22cf8110df8f148ae7b44929a1a0254902cacaa7b212748c9d5f2e94dc4d3382'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/retained_identity.py': (
        'b675e0117b7307c9fd598d4aa8be30811e1fcd67c2cf3339654d69387adc321b',
        '045b189b1da20125498d7771be76aec99751bb380c4543c88fca16292b54394a'),
    'docs/easy-hindi-reviews/juz-13-deep-review-2026-12-08/verify.py': (
        '5e4cad598f0585e81f1c1e3d672d6a99efc7f381f1724f112b1d9e6f372a03bf',
        '7641cdbc427309ccefefec6aa5110d29be21b2fc7907ba7ecef52f016bcc7324'),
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
        'af5f79c95f3b9ebc06877c36e691817b22e6f0c0b2552ab409962408111a9024',
        '1ffda5468edc1e70507e09a5644b424bb43d573dd82f2cf0c35b4465e289cc68'),
    'tools/para15_publication.py': (
        '836ecddc425228a197df15ba212922941aaeb301f8524ebbce6665a4b057c54b',
        'd4b12e0be8820619c43d7752361dde20b4dd0a0ff590e843e177a8ea4d5f1ef5'),
    'tools/test_easy_hindi_validation.py': (
        '8c5ca1a2d778cc95ce02dc83d6103c33ff02325e8310b4a272309725329f50c8',
        'a7ba5d580a8fec692728cb5ae83f1bb76f5ff3b53407851b2d78664128aec5a4'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected
