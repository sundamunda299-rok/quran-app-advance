"""Exact Para 22 successors; never accept an unknown predecessor identity."""
import gzip
import hashlib
import json

from para30_publication import historical_inputs as para30_inputs

ADDED_NATIVE_METHODS = {
    'juzTwentyTwoReviewedLiteralTargetsAtBothWidths',
    'juzTwentyTwoIndependentReverseTargetsAtBothWidthsAndLayouts',
    'juzTwentyTwoReviewedWordMeaningsAtBothWidths',
    'juzTwentyTwoSuppliedContextIgnoresTapsAndHoldsAtBothWidths',
    'juzTwentyTwoContinuedComparisonOpensItsSourceWordAtBothWidths',
}

TRANSITIONS = {
    ".github/workflows/verify-offline-content.yml": [
        [
            "f8b105c4282aa38f07a1f78bb7d8d17d35104b6cc9531123f7de676231c7c76a",
            "9d1dbbe55ef01e7e3539e6fa232db2dfacd2be15"
        ],
        [
            "43c31eaf0ec38ac768370bdb99b08d1127d8afb0cb0f48da9d19236147fce185",
            "0050b1162c6a268ca02f8029350e9f6c4b05dd0b"
        ]
    ],
    "app/src/main/assets/easy-hindi/033.json": [
        [
            "03373bcac5ccb3e414d11f525cc328889ce494b3258e46ed7b46b938e11f2598",
            "bc13c6f61b19700e114be0b72876f5fae0aa51b4"
        ],
        [
            "abb1f9a706f96994eae0f168ac7ddadc67d0dbd6d9d39bb276918e412e938e12",
            "206f5a6d4d0001c058278556ceee9ede72d15a94"
        ]
    ],
    "app/src/main/assets/easy-hindi/034.json": [
        [
            "4c6dfd8db189979c1420c5584083893ea7012b4255896036f328cc8d85077674",
            "80d203900633953a64677df22576b570713e0c42"
        ],
        [
            "f54c0a1fe75a02f35189fee32f3211961d06e2c90254b418b9a64cd8240576f7",
            "d8e15aa213a9a4eabc74d609d9da736bf8f8ca88"
        ]
    ],
    "app/src/main/assets/easy-hindi/035.json": [
        [
            "0df3b11623584bde2e840bd6bd0c6c1b8b1de795ea65f266469f195c65a3e717",
            "ad5e737eeb98fa4d560258ca140ccc557c0f05ea"
        ],
        [
            "b330ad37bbe4511b7cebb7c0a42f5e924c61768d9ea729ef04e39c704cb3e1ac",
            "cd2b8976c466a93e9222ae3fea006770ba1349a2"
        ]
    ],
    "app/src/main/assets/easy-hindi/036.json": [
        [
            "2e4ea9361c53d9ebbd68cf0256210179eb7007cc4d32e2b5daed8fce60016b1b",
            "c157f8efdf27e91a4a764f33a17172d830bf5f3c"
        ],
        [
            "44a212a3c2f35ac9cad533d2cc2d9f431ececf7c2dc75ed73f0c57680ec9c530",
            "af3d71636cec082fe99643a80befeda31b52d70b"
        ]
    ],
    "app/src/main/assets/easy-hindi/manifest.json": [
        [
            "de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4",
            "cb52882d210ade9d45505e62b799ac50384408fd"
        ],
        [
            "59aebc4dd57a0cf6e11c16bc7d4723d198869d88c357487bdad31e631463608d",
            "4e2708e173d746843e0043e55a9bef37d85c2a78"
        ]
    ],
    "data/easy-hindi/033.json": [
        [
            "1d8e05ecc3f880c804df4c58f0670ffeea8204fd2a8d8b09c218003a6d41c9d0",
            "91d9e57dfab7064356d7a262b70ddb8ce6a22010"
        ],
        [
            "90109d6bd6c4184df02f517bfbcb4f695e1ba71eae07f67e3384ee904e545a80",
            "2c6d73d7423b7a018f28e8bf258da756b48264e2"
        ]
    ],
    "data/easy-hindi/034.json": [
        [
            "3ffeea3594f3a1d32cec80aaead481b7f29bee5f514a137730272f334723924a",
            "4e1453423041f6cd2aaddee81ef2552fcff61455"
        ],
        [
            "0ca22628c3bdde481b94c883827411a2ec6caabf2c2edb1f26bb0bb381e7daef",
            "5c8f310c268336a29c6cf9eb73adae280aa55053"
        ]
    ],
    "data/easy-hindi/035.json": [
        [
            "54d01b798b91b5e25a0f3ddd1e4f4ff12a9eb60f1f50a5c33ecef89ecf93cd4b",
            "6f281a8fceaaa3213b5dcac21378214b95f56364"
        ],
        [
            "6a593161225c345823f1a89748a615ca5ce43c2d59e12c437e8fe88d1dbfcfdd",
            "f4d6ae8330043f225809a36e6ca96b0a95379a29"
        ]
    ],
    "data/easy-hindi/036.json": [
        [
            "d094f7ac2d58fa6704e49c4f46e382a3138736dcbe6df7cd78202325d979e551",
            "550aeed197a8289c9a64b45f83f11c10c85b908c"
        ],
        [
            "24d51004df79b0fefb0c4252bed2af4eda48f25a79f312046e1dc7bd8a7a6e67",
            "a3546dd00e1b0fe484bb8fca61e759e6b1837426"
        ]
    ],
    "data/easy-hindi/manifest.json": [
        [
            "de9c185cd60ea774550d696908aef51b9095ec5443badea0b194cc0a2dc0dab4",
            "cb52882d210ade9d45505e62b799ac50384408fd"
        ],
        [
            "59aebc4dd57a0cf6e11c16bc7d4723d198869d88c357487bdad31e631463608d",
            "4e2708e173d746843e0043e55a9bef37d85c2a78"
        ]
    ],
    "docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py": [
        [
            "1f306f9eb48692251c06bbf1ba05bc73f9b5cbed9516cc4b49f272565dbcf64d",
            "e1ba23a8005a18eabc0a7c6aca25c4fb9ae42b0c"
        ],
        [
            "03f890ddf5199b7f791baba8028ecb2a6a7f930b5c5b32168f360321fac5d25c",
            "351edf72d91a307cb0c1d48d845266c67c71acc0"
        ]
    ],
    "docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py": [
        [
            "e8097c3b5042978e47f88a2c86d539682fd8960217f4ea5f5414759599425e5c",
            "5679da9c512a559f62a7a275785812f1aaea1afb"
        ],
        [
            "bdce4fc479e1f2c7dfb47e6e80c0116b0d17a73c05f286a976cd4d0520f8d10e",
            "b62fddede75905c33a8960715876bf9ef6f097ce"
        ]
    ],
    "docs/easy-hindi-reviews/native-reader/ReaderHitTest.java": [
        [
            "90a5f74426ef7712347c3b923545979bd098eedefedd13bd2b5420f05d315b5e",
            "a72175a45074b2951f6e71fafaf80ef1742c4064"
        ],
        [
            "640f4afc5cf3a5e9270f80c3bbb24e5df2ed6f4d69aee71fa848011946fd7073",
            "718178828b4fb425262592e3b9cc3404184acf05"
        ]
    ],
    "source-vault/easy-hindi/surah-033.json": [
        [
            "8f3f7dadc1b4b3902e3e47e6c5df149e5d8c55c8eff9aa0ffb7ff5fac4d38db3",
            "2467f960c9655334d0988803e2e72f48626c53d8"
        ],
        [
            "d9e61f31a2e4113db3eea8acd09a333795f5e5769a16fdaf8d926b154c388b86",
            "a2ce60018f9b60c71cac68e9d16510aa1d4ec4e8"
        ]
    ],
    "source-vault/easy-hindi/surah-034.json": [
        [
            "79628ed6ca4033934148ebf027798b268d2718392e0e88b32bbea94703e6f0af",
            "6fe30a30cd8b3866d11ce3eb519544fe10943b01"
        ],
        [
            "d4e977ffc50ac8b60a8631bbb634e7a1c3ace45f6d044c08140f0db91902b8c1",
            "6c20d6d9121f7f8be1f383c0b6424e2b34afe5c1"
        ]
    ],
    "source-vault/easy-hindi/surah-035.json": [
        [
            "2646eed7081ed1b2fdc80aa8ab60488d6fe04a5458b122ee5dc7081b84daa397",
            "8dc8b746a3d85ceb04655f8c4b0e52ba04fd0e50"
        ],
        [
            "7a180dfc8bdf38a313b177d268db3211e7425cd156b2fd2612a606bff4b70ea9",
            "52683b967b741b05da40462b7442ee8ffde11652"
        ]
    ],
    "source-vault/easy-hindi/surah-036.json": [
        [
            "563046343d2e2c67778d62656475b68d85a54a6245f36214f8ef49b7d4ef3589",
            "b8ee735b5dd199e764e886c4c1d53b25a9689b61"
        ],
        [
            "428b7a8a414404265950886f861c1d45e83d1ff42b31cf712c8b8dea64c5c269",
            "19699a3d2c273072848fda40e4f079bc2653df5e"
        ]
    ],
    "tools/build_easy_hindi.py": [
        [
            "f6ba09350a011263c474f424939e627e158553825def0cca2c9a6b943ad20d10",
            "f189d30394143a7f3acd59088e0903a1d514311a"
        ],
        [
            "bccb565c8c20bb63d816eb1c8876734af3af46bc2452c4fc7a1d8bbe3238e7dc",
            "cc3d7a49954847d1fc653672616e490e167024ac"
        ]
    ],
    "tools/para16_publication.py": [
        [
            "fbfdac2503512de55ec888b60e319be5675b82b3cbc5f83ce28e72f0e0afa366",
            "2398ca44bb80065e09e96c88d831b8a2404b1b37"
        ],
        [
            "c20e5da8558fba27d68c57d2b0f8fcad89484257856b14278cf528c878019ea6",
            "f030b807ac038edaf65386def4112515e44409c4"
        ]
    ],
    "tools/para20_publication.py": [
        [
            "11befbd17a70ef49849ed8d94d8e5fb7cf665aa6aa06cea49081f07958e9396e",
            "71e84e1c3fa7ad26bb7235c87817c412fa8568b8"
        ],
        [
            "4f78242564f1c29f847f18a650f53ce1856777090b3b353a552d0273d8a71d8f",
            "d7a65c3f10059412a75cd66d48e46cc09eb8873d"
        ]
    ]
}
ARCHIVE_SHA256 = '4c232b5cbe1dea98f81533cec51584ef6b0ada3a7b7c56ba07734cdd8b8d2425'

def published_digest(path, expected):
    entry = TRANSITIONS.get(path)
    expected = entry[1][0] if entry and expected == entry[0][0] else expected
    from para22_29_publication import published_digest as merged_digest
    return merged_digest(path, expected)

def published_identity(path, digest, blob):
    entry = TRANSITIONS.get(path)
    digest, blob = tuple(entry[1]) if entry and (digest, blob) == tuple(entry[0]) else (digest, blob)
    from para22_29_publication import published_identity as merged_identity
    return merged_identity(path, digest, blob)

def archived_predecessors(repo):
    raw = (repo / 'tools/para22-predecessors.json.gz').read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('Para 22 predecessor archive changed')
    predecessors = {path: text.encode() for path, text in json.loads(gzip.decompress(raw)).items()}
    additions = para30_inputs(repo)
    if predecessors.keys() & additions.keys():
        raise ValueError('Overlapping Hindi publication archives')
    return predecessors | additions
