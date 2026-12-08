"""Exact Para 20 successors for the retained Hindi reviews."""

import gzip
import hashlib
import json
from para19_publication import historical_inputs as para19_inputs
from para19_publication import published_digest as para19_digest
from para19_publication import published_identity as para19_identity


# Accepted main: 3dd322ccb2c6f54fca1732102c8e862259aaf796
TRANSITIONS = {
    'app/src/main/assets/easy-hindi/027.json': (
        ('6de6d6e9dac9b02742d3cce8150344267acf576b1dfc6c20ecc30d1ae8ba46aa', '51057453d20f1dcb40039be89567aba70b5382ae'),
        ('29108013465b5946a7437add3703387f41884a5bfcb42f4533a142f02f7ba9cd', '8af92871f2c45496d798058e7eb81048f30a112a')),
    'app/src/main/assets/easy-hindi/028.json': (
        ('8b211040923c315a3f6528b317fb0bb317d3a0bc2d52bc3ef37979e3f238ce4d', '183adef9aaf1637d0a10cfef5924a131af2f61cb'),
        ('e9b30f6daa64768d0df9310cb9423d40e1921a39a4c7a0b09e56b1cd7d91f4d0', 'e577e4225598146dd03bca921f346c54394dfc53')),
    'app/src/main/assets/easy-hindi/029.json': (
        ('86fdc111731badbad6ce3355203c74160175dc12efc9cc1b028432132740529d', '7a31608b601e0e8b267392a37ade13e504302439'),
        ('f9f662e905b40427d4a47a7431fa99b178480e0e92d4fda8baa1c34074f80d0e', '1226b8cfc8b722a845f768c63ed8f9261a89b136')),
    'app/src/main/assets/easy-hindi/manifest.json': (
        ('8dc882212dff68380a0f647c6b1d12e1a0e72fc3bf2213261908c910076656aa', 'a38de86258b9b8f2f1cfe20dde32e09284dd34fa'),
        ('dacb82cd7138bc487c2003ab0b146a796114f8b4501ee65c7f8c4c3d972cdaaf', 'a865e1cf614ed9b829b9e8a27ad9a7b9ee4c12d5')),
    'data/easy-hindi/027.json': (
        ('714959c10d3476d50ffd02b0767091e8c73007a966da9068d51893edac35e218', 'c3e389ba5fc6ed2d9dcae5cf71a68889f1d13768'),
        ('cde4d00f40642d0356f56a446e6b13b15476bf2ce4f652880a3db070a4a2d173', 'a5cb277b25de1137e6d03475c83a7f8f779d169a')),
    'data/easy-hindi/028.json': (
        ('f7f6c4d6e8ced71434b2c438f3ecd5821efe81aaef219a9be9c6ff2003856627', '3576c2ffbf1d836187a33c029f3d1a975f64ecf4'),
        ('f0b805c17fba4f5d07da763ce4395131ac93386824f4de987a2e72de98266ae6', 'd8090a46c56d939868c1a0d8cc220f7c6b60d7c0')),
    'data/easy-hindi/029.json': (
        ('933145d27ce94f36a082120f718a2c55a499e82f0316c84bf6e43b2cf08a2269', '0a0e582aae3d4d04c5d2403e467b480d9b752035'),
        ('b34c1a38ec4564c35adebe77e4bf0cc0bc818e3dc5829626c2266b6f666ea49c', 'bcd5d4f68d83c22c2eb999fb55897a80cea241b9')),
    'data/easy-hindi/manifest.json': (
        ('8dc882212dff68380a0f647c6b1d12e1a0e72fc3bf2213261908c910076656aa', 'a38de86258b9b8f2f1cfe20dde32e09284dd34fa'),
        ('dacb82cd7138bc487c2003ab0b146a796114f8b4501ee65c7f8c4c3d972cdaaf', 'a865e1cf614ed9b829b9e8a27ad9a7b9ee4c12d5')),
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py': (
        ('c73c676a32a5ff77c376504be0b450b81afac282f7340557b826e35cb1210207', '95788d2725e41a4b8523bc06e086e62767bf64ec'),
        ('1f306f9eb48692251c06bbf1ba05bc73f9b5cbed9516cc4b49f272565dbcf64d', 'e1ba23a8005a18eabc0a7c6aca25c4fb9ae42b0c')),
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py': (
        ('5fbe8d76582659011a92cffc53d94aedc6da938e839b5b8f44025d854fc1820f', '6a97df0ad6c3ce1fdccdb448a0fe7e080bc76532'),
        ('e8097c3b5042978e47f88a2c86d539682fd8960217f4ea5f5414759599425e5c', '5679da9c512a559f62a7a275785812f1aaea1afb')),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        ('c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff', 'ef66db3c4bcf2f5c3f0d9e31e2e38879df7f5f08'),
        ('53130dde3683369481ea8b1889af5e6445d02b9f803696d85c98aea947a68783', '063a5243e4115274169c159006a87757c2cd91c9')),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        ('855a174ccd44a6bc22d06853db57b4ff2b69f3d77d636502f511e2a41cd58456', '79e700fb52aa3717f3e85dc7ad5e78b831d56f17'),
        ('a4bf604bc367989b3e1f4db08ce808a7fc2c5f1be276b5e1c7d6820fddc3ca71', '5e4e2cd82a484d6f133d0e293caa1e57d58ce02d')),
    'source-vault/easy-hindi/surah-027.json': (
        ('b2d6fa09b8fde9cb3b45f573d78fdbc012b65f2c9e792dcfc54969fefc463439', 'e045ca0de661c6fbec156f8b9c8402fbd1419567'),
        ('432ce51ff3acaf63ec721f54a5ba192411dfee8e2c2063626b50828ff936a058', '5e5333b0da2a8ae329fdc37faa07f23082c0caac')),
    'source-vault/easy-hindi/surah-028.json': (
        ('df53dd04e32d185dc3df4c9eb8adf9cd3efb03eb9354e438355edbc992eff17a', '1df2d7a05d5c07272c1bd198787a31a1d7165136'),
        ('90b91df1547f121a2cd8c9d14091040b8c53c5392a68bc73f580b0d80b324a93', '8666a281c35982ea2e947bf4ba195c1d8a577b16')),
    'source-vault/easy-hindi/surah-029.json': (
        ('aafd78ae640f08f07953e21a70cbbc60f56ab3e5eb643c318d22efb064e310dd', '4702af7cec4c982b8cd498f7f64fc07099862041'),
        ('ae2ebe3f05bf7e511f6ec280c1d490bacee4a4d46f2998b18b34ced685e8fc23', 'ab059f34f57c3c445fa9309f079f7756e19fe683')),
    'tools/build_easy_hindi.py': (
        ('203893078877411856834d1ccf94b932bca835bacf609ae7fdfc4417d2dbfc1b', '78c71b090eafe191e5bf3798ffc954b13699a1e2'),
        ('6323132961330736888222a4668e7fb400bcf1bbec6e0b9dc5c15d0bd30ccab1', 'b5bf441e928066f2ee4543bf06990194fc8871be')),
    'tools/test_easy_hindi_validation.py': (
        ('8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453', '69fec63cf3c69920a965569c4b180d2970a7b87a'),
        ('e37eafd8e33130d41ca952bb52a04b919df164133b1ba297afdb2cd2a8652dc7', '89cf3e33b2791837e0728f3b1421eccd557614ba')),
}

ARCHIVE_SHA256 = 'fca47f1d5c6da79d2e6c048b16b33400ad9faa0bfdc66de86de670c43a00f7a9'


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0][0]:
        expected = transition[1][0]
    expected = para19_digest(path, expected)
    from para22_publication import published_digest as successor
    return successor(path, expected)


def published_identity(path, digest, blob):
    transition = TRANSITIONS.get(path)
    if transition and (digest, blob) == transition[0]:
        digest, blob = transition[1]
    digest, blob = para19_identity(path, digest, blob)
    from para22_publication import published_identity as successor
    return successor(path, digest, blob)


def archived_predecessors(repo):
    raw = (repo / 'tools/para20-predecessors.json.gz').read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Para 20 predecessor archive changed')
    predecessors = {path: text.encode() for path, text in json.loads(gzip.decompress(raw)).items()}
    additions = para19_inputs(repo)
    if predecessors.keys() & additions.keys():
        raise ValueError('Overlapping Hindi publication archives')
    predecessors |= additions
    from para22_publication import archived_predecessors as successor
    additional = successor(repo)
    from para29_30_publication import merge_historical_inputs, historical_inputs as clause_note_inputs
    merged = merge_historical_inputs(predecessors, additional)
    app_predecessor = clause_note_inputs(repo)
    if merged.keys() & app_predecessor.keys():
        raise ValueError('Clause-note app archive must not replace an existing predecessor')
    from para18_29_publication import earlier_historical_inputs
    para18_predecessors = earlier_historical_inputs(repo)
    if (merged.keys() | app_predecessor.keys()) & para18_predecessors.keys():
        raise ValueError('Para18 earlier archive must not replace an existing predecessor')
    return merged | app_predecessor | para18_predecessors
