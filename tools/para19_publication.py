"""Reviewed Para 19 successors and the accepted inputs needed for replay."""
import gzip
import hashlib
import json

from para30_publication import historical_inputs as para30_inputs
from para30_publication import published_digest as para30_digest
from para30_publication import published_identity as para30_identity


# Predecessor: 452e5d322be2a7f0f904bad8ca4215003c4c2fe7
ARCHIVE_SHA256 = '45ffccbe58be6f8f4076cc220476e06c0975a69b07482b777267891c9e4cbc06'
TRANSITIONS = {
    'app/src/main/assets/easy-hindi/025.json': (
        ('775f773beb029b87f8006d03e975c93c977b078ccdf42c5700813867f360dcd7', '7e843579aa26ab72a7ae33168a9e377bb65908f5'),
        ('029c8fd6e929979f23765da05b53c139271b9159b657bf75df41ff2db5b134ec', 'e3e5859d1b6b07d2d8cf1e72f0977c67c1f57f88')),
    'app/src/main/assets/easy-hindi/026.json': (
        ('524509095f6ace5372dc58b62881ecdb062f0f31bd706f6c8c1ba0e76e222e5b', 'e635bb9bedc6b81b65530d400a6fc8c43f53e866'),
        ('7de4139b5d234fa439995260dc364b7db1a2e90b2ce370fcfbd46eba959ce875', '041af569dc4a6685a323aeca98ff886e85cc908c')),
    'app/src/main/assets/easy-hindi/027.json': (
        ('29108013465b5946a7437add3703387f41884a5bfcb42f4533a142f02f7ba9cd', '8af92871f2c45496d798058e7eb81048f30a112a'),
        ('24f2b112a502e76712412a889ce0cad4578a6b04338830269e7708541db9e953', '6ae6d3e1b8536035585b9e05279ff1fbffeade31')),
    'app/src/main/assets/easy-hindi/manifest.json': (
        ('dacb82cd7138bc487c2003ab0b146a796114f8b4501ee65c7f8c4c3d972cdaaf', 'a865e1cf614ed9b829b9e8a27ad9a7b9ee4c12d5'),
        ('de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4', 'cb52882d210ade9d45505e62b799ac50384408fd')),
    'data/easy-hindi/025.json': (
        ('f117b019ed6e251740d6d3dfcef0f7bae21a46664cf28ef04c53d36dfc9d89d4', '6a3b8c9e64d3c6d1243b755bb704316957f05b72'),
        ('93f1aa0197b31a610f13204008263b1abe81270ea428b92caefc5664fe978741', '80df95ffd058def1dffd6cba8fbf907d67a68911')),
    'data/easy-hindi/026.json': (
        ('c36339728633567352f184c75c4495095c5aad093ed50cc35cab7c589832c657', '01f9abbaba72c92ec0b17f730792b8a41d386a06'),
        ('299532efad67407cff2ec0ec069a786f1c0c1872f9a789a4dc3e9ed446b16d2f', '16e1be9809a0be82e0a46e0e9516a7e02c71623a')),
    'data/easy-hindi/027.json': (
        ('cde4d00f40642d0356f56a446e6b13b15476bf2ce4f652880a3db070a4a2d173', 'a5cb277b25de1137e6d03475c83a7f8f779d169a'),
        ('836eff4c0bd474bd410280b877e83c9a6e10294709a1eb8bfa5b3711109c3a3f', '17670e8ea9668c3a2a22a60375fa624c3ae1c0a6')),
    'data/easy-hindi/manifest.json': (
        ('dacb82cd7138bc487c2003ab0b146a796114f8b4501ee65c7f8c4c3d972cdaaf', 'a865e1cf614ed9b829b9e8a27ad9a7b9ee4c12d5'),
        ('de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4', 'cb52882d210ade9d45505e62b799ac50384408fd')),
    'docs/easy-hindi-reviews/juz-17-20-literal-cases.json': (
        ('53130dde3683369481ea8b1889af5e6445d02b9f803696d85c98aea947a68783', '063a5243e4115274169c159006a87757c2cd91c9'),
        ('4ca28c0932471b661936a5e825515ea8948123abb462ac88a051cf2fc3589f83', 'dca08dcd273c72731ff5f7d545e6e8937c7988d2')),
    'docs/easy-hindi-reviews/native-reader/ReaderHitTest.java': (
        ('a4bf604bc367989b3e1f4db08ce808a7fc2c5f1be276b5e1c7d6820fddc3ca71', '5e4e2cd82a484d6f133d0e293caa1e57d58ce02d'),
        ('90a5f74426ef7712347c3b923545979bd098eedefedd13bd2b5420f05d315b5e', 'a72175a45074b2951f6e71fafaf80ef1742c4064')),
    'source-vault/easy-hindi/surah-025.json': (
        ('ea8d5a3d57c400dd7bee625fc8dc6335a40f5bd91262fcb0d74247fb31be2207', 'ce1ad673f8643db5b342ec0a3dca0cecebd01972'),
        ('9d73b142c956cb7667e87422700f5a83c7af3efad1016002f18a1f4e401f407a', '88087f3a04c4957c7068d903331c136e7fd84e34')),
    'source-vault/easy-hindi/surah-026.json': (
        ('9920b6a3a7b908f64ac1e453076d6634249a7d7053fbc900233592ad13ca33d4', 'c6814d1ffd47030de744745f9353aa78e477c179'),
        ('fcae69ef8ba18d4c20e5840172761666e6394452c809fafb07b7160d143900c5', '53f5bcc2d8b7aa2cfc3700ced2ad205029f98d25')),
    'source-vault/easy-hindi/surah-027.json': (
        ('432ce51ff3acaf63ec721f54a5ba192411dfee8e2c2063626b50828ff936a058', '5e5333b0da2a8ae329fdc37faa07f23082c0caac'),
        ('1e4bff2f70747b15dbcf149a7f9f15d44a50ed57f8eeceba260cdf6287176b9c', '2b18608905012db2432b7c6ee4ba16b67a5fe1d1')),
    'tools/build_easy_hindi.py': (
        ('6323132961330736888222a4668e7fb400bcf1bbec6e0b9dc5c15d0bd30ccab1', 'b5bf441e928066f2ee4543bf06990194fc8871be'),
        ('f6ba09350a011263c474f424939e627e158553825def0cca2c9a6b943ad20d10', 'f189d30394143a7f3acd59088e0903a1d514311a')),
    'tools/para20_publication.py': (
        ('9c5ed66c539cdaf360a7c194890fdbe3a9130b779c831ba4de8e7c62f9ce8439', 'a3d5cbc547df850e64e4480b288cde509d289c76'),
        ('11befbd17a70ef49849ed8d94d8e5fb7cf665aa6aa06cea49081f07958e9396e', '71e84e1c3fa7ad26bb7235c87817c412fa8568b8')),
    'tools/test_easy_hindi_validation.py': (
        ('e37eafd8e33130d41ca952bb52a04b919df164133b1ba297afdb2cd2a8652dc7', '89cf3e33b2791837e0728f3b1421eccd557614ba'),
        ('8d7efa428f0b52071ea4c6ae396fae5fbef35a544ceb41d61e0f7f25f15fe162', 'de369e5495aadb71c6c5fc1018ad081c9c0e845e')),
}


def published_digest(path, expected):
    transition = TRANSITIONS.get(path)
    if transition and expected == transition[0][0]:
        expected = transition[1][0]
    return para30_digest(path, expected)


def published_identity(path, digest, blob):
    transition = TRANSITIONS.get(path)
    if transition and (digest, blob) == transition[0]:
        digest, blob = transition[1]
    return para30_identity(path, digest, blob)


def historical_inputs(repo):
    """Read the accepted file bytes replaced by this review for historical replay."""
    archive = (repo / 'tools/para19_previous_inputs.json.gz').read_bytes()
    if hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Immutable Para 19 predecessor archive changed')
    predecessors = {path: contents.encode() for path, contents in json.loads(gzip.decompress(archive)).items()}
    additions = para30_inputs(repo)
    if predecessors.keys() & additions.keys():
        raise ValueError('Overlapping Hindi publication archives')
    return predecessors | additions
