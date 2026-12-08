"""Reviewed Para 19 successors and the accepted inputs needed for replay."""
import gzip
import hashlib
import json


# Predecessor: 3dd322ccb2c6f54fca1732102c8e862259aaf796
ARCHIVE_SHA256 = '3fe3c34916f62c5a444806cabf9d3ede3852d749cf89e4cfa9932ab746bd72b5'
TRANSITIONS = {
    'app/src/main/assets/easy-hindi/025.json': (
        '775f773beb029b87f8006d03e975c93c977b078ccdf42c5700813867f360dcd7',
        '029c8fd6e929979f23765da05b53c139271b9159b657bf75df41ff2db5b134ec'),
    'app/src/main/assets/easy-hindi/026.json': (
        '524509095f6ace5372dc58b62881ecdb062f0f31bd706f6c8c1ba0e76e222e5b',
        '7de4139b5d234fa439995260dc364b7db1a2e90b2ce370fcfbd46eba959ce875'),
    'app/src/main/assets/easy-hindi/027.json': (
        '6de6d6e9dac9b02742d3cce8150344267acf576b1dfc6c20ecc30d1ae8ba46aa',
        'ddc272c9e952ea5e5d552f3231cb8a33ed79bf6754d490f00b0c8340080355c9'),
    'app/src/main/assets/easy-hindi/manifest.json': (
        '8dc882212dff68380a0f647c6b1d12e1a0e72fc3bf2213261908c910076656aa',
        '6fb4919c078e1b3d9c724c18a2c06103f2a12d24aa91e85669d71ee857744b08'),
    'data/easy-hindi/025.json': (
        'f117b019ed6e251740d6d3dfcef0f7bae21a46664cf28ef04c53d36dfc9d89d4',
        '93f1aa0197b31a610f13204008263b1abe81270ea428b92caefc5664fe978741'),
    'data/easy-hindi/026.json': (
        'c36339728633567352f184c75c4495095c5aad093ed50cc35cab7c589832c657',
        '299532efad67407cff2ec0ec069a786f1c0c1872f9a789a4dc3e9ed446b16d2f'),
    'data/easy-hindi/027.json': (
        '714959c10d3476d50ffd02b0767091e8c73007a966da9068d51893edac35e218',
        '02a0b178c63eef34c1c058e8f592a0e29b688c999c6572ae2958500d467c787b'),
    'data/easy-hindi/manifest.json': (
        '8dc882212dff68380a0f647c6b1d12e1a0e72fc3bf2213261908c910076656aa',
        '6fb4919c078e1b3d9c724c18a2c06103f2a12d24aa91e85669d71ee857744b08'),
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py': (
        'c73c676a32a5ff77c376504be0b450b81afac282f7340557b826e35cb1210207',
        'e54715c546b43141b9f9b961befedc0cfa8db91cb8d5e2ae2643f4995df8a517'),
    'docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py': (
        '5fbe8d76582659011a92cffc53d94aedc6da938e839b5b8f44025d854fc1820f',
        'e7581bfbbda509e202af9c5ecf3b6b93d5f4e13a2dbc0ed49a728593c3eb921b'),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        'c7d7323d7a0e8a9f3403f7f88727f173590513e424622d533e62b74aa01824ff',
        'd3e262ef1c31d8192dfb6213d3d38fd28d66dcf2ec8cd939ed2f2970f37f2418'),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        '855a174ccd44a6bc22d06853db57b4ff2b69f3d77d636502f511e2a41cd58456',
        '50ba0ae0c96e2a0740a742a30f8805fd3fb3c236c3044473489662f567dc445a'),
    'source-vault/easy-hindi/surah-025.json': (
        'ea8d5a3d57c400dd7bee625fc8dc6335a40f5bd91262fcb0d74247fb31be2207',
        '9d73b142c956cb7667e87422700f5a83c7af3efad1016002f18a1f4e401f407a'),
    'source-vault/easy-hindi/surah-026.json': (
        '9920b6a3a7b908f64ac1e453076d6634249a7d7053fbc900233592ad13ca33d4',
        'fcae69ef8ba18d4c20e5840172761666e6394452c809fafb07b7160d143900c5'),
    'source-vault/easy-hindi/surah-027.json': (
        'b2d6fa09b8fde9cb3b45f573d78fdbc012b65f2c9e792dcfc54969fefc463439',
        '0389139b0b111cc18648a16d0cfd604290581ded2e4b8193ca537d398a98bff9'),
    'tools/build_easy_hindi.py': (
        '203893078877411856834d1ccf94b932bca835bacf609ae7fdfc4417d2dbfc1b',
        '437f5a59ba91cc83a51f484ba9d6a6e9b66e7420645fd9405f9b8a78bef8b7f3'),
    'tools/para16_publication.py': (
        'fbfdac2503512de55ec888b60e319be5675b82b3cbc5f83ce28e72f0e0afa366',
        '78828e9e1f970dc438315b3c6b318a3655b7b64f1526be7a72b9a70cc2293e20'),
    'tools/test_easy_hindi_validation.py': (
        '8ba63dd126492e1fcd0abe61e6d65036319acb3b8d214fc6af5f9f4a795f3453',
        '3d1226c1b3366be1234f784ebd9b316cc27423309c382adec7603758b4f90184'),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0]:
        return transition[1]
    return expected


def historical_inputs(repo):
    """Read the accepted file bytes replaced by this review for historical replay."""
    archive = (repo / 'tools/para19_previous_inputs.json.gz').read_bytes()
    if hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Immutable Para 19 predecessor archive changed')
    return {path: contents.encode() for path, contents in json.loads(gzip.decompress(archive)).items()}
