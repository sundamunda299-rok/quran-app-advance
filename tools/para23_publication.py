"""Exact Para 23 successors after the accepted Para 19 publication.

Previous publication receipts and predecessor archives remain unchanged. Only
these accepted SHA-256/Git-blob pairs may advance to the reviewed successors.
"""

import gzip
import hashlib
import json

from para20_publication import (
    archived_predecessors as para20_predecessors,
    published_digest as para20_digest,
    published_identity as para20_identity,
)

READING_BASELINE = '452e5d322be2a7f0f904bad8ca4215003c4c2fe7'
BASELINE = 'da72868e700a417f613155590fb3a2441bf17ccb'

TRANSITIONS = {
    '.github/workflows/verify-offline-content.yml': (
        ('f8b105c4282aa38f07a1f78bb7d8d17d35104b6cc9531123f7de676231c7c76a', '9d1dbbe55ef01e7e3539e6fa232db2dfacd2be15'),
        ('22ed490c81801805ecc764881f80487f7ac461ecfadeb4c7442a23016662a1ca', '2d42dc80430ed04f528cf1c17cd74b4bd0bd5789')),
    'app/src/main/assets/easy-hindi/036.json': (
        ('2e4ea9361c53d9ebbd68cf0256210179eb7007cc4d32e2b5daed8fce60016b1b', 'c157f8efdf27e91a4a764f33a17172d830bf5f3c'),
        ('64a28f1a4e788d3fb98fe60f2b310423272ed011ccb7e89211aeaa46d6967b07', 'e88e812ca50de8da2770e5b49594f4ae646022ad')),
    'app/src/main/assets/easy-hindi/037.json': (
        ('cb34555b80a60906869882463e25c2b416f35b5a91a622792f69b40d9e0fca8d', '78f814709879ed2780e837f13c3f91ae1734ddb9'),
        ('5e701614ebad9d3b2729eb4782395d826b4570bc69176b33da2fc2a9fcd8f4c5', '0fb1256cf06a2e03d0e3e928d95d6965198b8660')),
    'app/src/main/assets/easy-hindi/038.json': (
        ('0d4ff5aa99aadb1db92988f5a9e106477a2a545e22dd5117976dd0218b215b42', '4aca4fc459c1812c4ccbdae60c8a28de38e4b09d'),
        ('89a6f0a1288016fa7fa608c40ccc1a25ff0715d2f38fc0eba8513d980a95bb86', '8093762f05f8192bd011ada27c4b8ea0f9037c25')),
    'app/src/main/assets/easy-hindi/039.json': (
        ('c65e652f2fab965f37c633717f98859858c5ae143ee2c250dfce79383ada3086', 'befb17419f0c3ba8e938df664768d3a50afd6f51'),
        ('f067384f6eaf70bf8b7731718c833e11bfba294be13b35d461d1097f9784db2c', '52ae02b040976b88925e026a6534fe8278175f94')),
    'app/src/main/assets/easy-hindi/manifest.json': (
        ('de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4', 'cb52882d210ade9d45505e62b799ac50384408fd'),
        ('ec488e2a70fc4ccb3f486a1d2d77ce6f8b813624d4c21f216d8688a98dc13b01', '5a40b45e2b08cc6ed91e3d0d7f1c8413635fe7b3')),
    'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java': (
        ('3ffc4bd3065b3ad645a614b31d4e0f99c59a24c40c20424d2a9fe986b07d0ea2', '600e64e0548edbd262e746a18cfa3b507bc24b75'),
        ('cfe5c15c0067614f2281db95ad454da54b782918ff2e13872637e51597900b49', '3d5a7e7c7770209c274e9da8bd04d93a57bc59dc')),
    'data/easy-hindi/036.json': (
        ('d094f7ac2d58fa6704e49c4f46e382a3138736dcbe6df7cd78202325d979e551', '550aeed197a8289c9a64b45f83f11c10c85b908c'),
        ('f8ef4973f47b0c04326f63f7b2fc6fd084886202d4ba062c9971d7984b33d246', 'df87f2742766acbab623ee8c548431345febb920')),
    'data/easy-hindi/037.json': (
        ('0d0928d44b40bd46832420d35bc8afd77757d9c54bb937d8965b03ad7d16a6f6', '2066513ad7004708fed761e42cc648a0db6469fe'),
        ('9ef7f44a02b2a72861f2869d786eb630ce26b94cae7f10691d1c6f639fa7fb68', '2ac935d6c14340693b470f2ce31971c2aec6c69c')),
    'data/easy-hindi/038.json': (
        ('e3281b231f4a47d475e5538d0b0321eddb9a9fe06864dc5cdcf20229306581ed', '08e21578a07148b4f9b8416ea5a138f952b92faa'),
        ('86a106dde42af3e55f4de078b0b9dbf325d6bb013079c72878f43fef13a03632', '947a93098c9dd071fdbab2fb42d499284a72a442')),
    'data/easy-hindi/039.json': (
        ('bd88134bcde3539fbed3dd7c99864823e002e237fd1075fa9f94b92db956b977', '465878d2275496518e1cb17b993fb21250cb8843'),
        ('8b05f9a17f17e95c4de2a28074da0d91c3c7dec42271b8c5a1eba4ee2e4536c4', '00475ac1deed5ebc8210134e7e6e8ec8846bfbc3')),
    'data/easy-hindi/manifest.json': (
        ('de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4', 'cb52882d210ade9d45505e62b799ac50384408fd'),
        ('ec488e2a70fc4ccb3f486a1d2d77ce6f8b813624d4c21f216d8688a98dc13b01', '5a40b45e2b08cc6ed91e3d0d7f1c8413635fe7b3')),
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py': (
        ('1f306f9eb48692251c06bbf1ba05bc73f9b5cbed9516cc4b49f272565dbcf64d', 'e1ba23a8005a18eabc0a7c6aca25c4fb9ae42b0c'),
        ('62b5aeb92845ae76e1dbc466825f64664805f5544b6909e70003d4c27018992e', '4a7f453cec597ebad4fc720e9fba8b7ebde74b14')),
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py': (
        ('e8097c3b5042978e47f88a2c86d539682fd8960217f4ea5f5414759599425e5c', '5679da9c512a559f62a7a275785812f1aaea1afb'),
        ('e240953546b2129857b6d2bfdd7959196b14322043293c18f0d55b7aeb6bd6ae', 'cd6067762c13029a272e6afcbb3448f7dbbb28bc')),
    'docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json': (
        ('f3b6b5a1c02e983d45450f033e0adebb0585710d25b65e0ee4542a02f6b735f6', 'b478ccf600568b503b7a2f399ee30848ff3a3b09'),
        ('20afe55050802618d8f8fbbfc2d5cfab7685d04a7e5d4800ac867eccda0d35b6', '952a4b834282df7059fde4fdce6654c10bd1a425')),
    'docs/easy-hindi-reviews/juz-23-24-review/note-cases.json': (
        ('6c308e7675e9d0e8a17f65debee584cef5d6e80ca4c4e186b578bf8ba97ccd0b', 'ae9c8b83a55314246031d6a954e6653f6c718095'),
        ('11de85fbd5e0ee65e6a45bc3a94608a0a2cbd4bc457ec4a648657a3cae6c92fe', '9cb97b41557317892ae32084b182d3f827fecf0c')),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        ('90a5f74426ef7712347c3b923545979bd098eedefedd13bd2b5420f05d315b5e', 'a72175a45074b2951f6e71fafaf80ef1742c4064'),
        ('8e7f8a21864706effb93f54121bfb6117f52e6d33859159b1a3bbd188247e77a', '5aad915e3d13d0ad15f7fa022c5ad9e8ff47ec0b')),
    'source-vault/easy-hindi/surah-036.json': (
        ('563046343d2e2c67778d62656475b68d85a54a6245f36214f8ef49b7d4ef3589', 'b8ee735b5dd199e764e886c4c1d53b25a9689b61'),
        ('d138b780ac57b9101d1edfc768d9f1dffeef251f7a137aee19e17fc0a6528576', 'c3de119692963284cb17d602fe5760826bc27eb9')),
    'source-vault/easy-hindi/surah-037.json': (
        ('f07fdce692505040785fcaad3d61c37e8422f310515bb8ecc64f8c3a0def5a75', '5baececdc111135ede7d893161282287891c1c42'),
        ('1cba45c3f592dc026a7b668bf8ec915c1184d7fb4d8a182bb41a5e5d470f615f', 'c570609b0e4d1d2c8c7e7adf71b35e68c764af1a')),
    'source-vault/easy-hindi/surah-038.json': (
        ('6047aed0cbde3ddae95c0ea57fcab3ea9f9520ab04078a38c075c4da0df91091', '63a33e6d12e441afb403ada253c74f034be54fbb'),
        ('027c19805f98d58ec1a469576164bc7b8e57f3927d95c81925769220a7824a95', 'a541d5f4140e4b708b635ad82a5e9e8eec0225b1')),
    'source-vault/easy-hindi/surah-039.json': (
        ('380068f6f4792c5a26d033c780445a42bacff54df11372963e3e7ff5dd53e595', '0b0e9d1134f1e8246ee703a922f761c56490c126'),
        ('249ca82be215aeaa856cc3ef60f6a643411592f49d877be19924bf17c154835b', 'f4195fa3e0e2e69e058811df10255d76c84e2971')),
    'tools/build_easy_hindi.py': (
        ('f6ba09350a011263c474f424939e627e158553825def0cca2c9a6b943ad20d10', 'f189d30394143a7f3acd59088e0903a1d514311a'),
        ('f72ff00868be53d7314395aca3b4d1f6cc6d89f16095379dfbbd804cfaddf25a', '40a4e3270299beaa2e4e57f2e7520eba347bdeab')),
}

ARCHIVE_SHA256 = '87fa4bb0ae027bfc08ff3d14b02b562d7ebcb294e006c53435330c81f8e520ab'
ARCHIVED_PATHS = frozenset((
    'app/src/main/assets/easy-hindi/036.json',
    'app/src/main/assets/easy-hindi/037.json',
    'app/src/main/assets/easy-hindi/038.json',
    'app/src/main/assets/easy-hindi/039.json',
    'app/src/main/java/com/aaris/quran/LinkedAyahTranslation.java',
    'data/easy-hindi/036.json',
    'data/easy-hindi/037.json',
    'data/easy-hindi/038.json',
    'data/easy-hindi/039.json',
    'docs/easy-hindi-reviews/juz-23-24-review/literal-cases.json',
    'docs/easy-hindi-reviews/juz-23-24-review/note-cases.json',
    'source-vault/easy-hindi/surah-036.json',
    'source-vault/easy-hindi/surah-037.json',
    'source-vault/easy-hindi/surah-038.json',
    'source-vault/easy-hindi/surah-039.json',
))


def published_digest(path, expected):
    # Keep this original publication receipt's exact parent-to-Para-23 edge.
    # Para 22 was independently published from the same parent; the integration
    # adapter authenticates both branches before advancing either to the merge.
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0][0]:
        return transition[1][0]
    # The accepted Para 20 adapter already chains through the Para 19 publication.
    expected = para20_digest(path, expected)
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0][0]:
        return transition[1][0]
    return expected


def published_identity(path, digest, blob):
    transition = TRANSITIONS.get(path)
    if transition and (digest, blob) == transition[0]:
        return transition[1]
    digest, blob = para20_identity(path, digest, blob)
    transition = TRANSITIONS.get(path)
    if transition and (digest, blob) == transition[0]:
        return transition[1]
    return digest, blob


def archived_predecessors(repo):
    retained = para20_predecessors(repo)
    raw = (repo / 'tools/para23-predecessors.json.gz').read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Para 23 predecessor archive changed')
    archived = json.loads(gzip.decompress(raw))
    if set(archived) != ARCHIVED_PATHS:
        raise ValueError('Para 23 predecessor path inventory changed')
    for path, text in archived.items():
        before = text.encode()
        digest = hashlib.sha256(before).hexdigest()
        blob = hashlib.sha1(b'blob ' + str(len(before)).encode() + b'\0' + before).hexdigest()
        if (digest, blob) != TRANSITIONS[path][0]:
            raise ValueError('Para 23 predecessor differs from accepted Git object: ' + path)
        if path in retained and retained[path] != before:
            raise ValueError('Concurrent publication archives disagree: ' + path)
        retained[path] = before
    return retained
