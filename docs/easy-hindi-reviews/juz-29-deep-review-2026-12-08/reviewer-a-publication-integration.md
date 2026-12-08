# Retaining earlier publication evidence during the Para 29 update

The new publication starts from accepted main `da72868e700a417f613155590fb3a2441bf17ccb`. Existing reading records, scope files, earlier publication transitions and predecessor archives remain unchanged. The new successor module does not claim that an old Android run executed the new checkout.

## Exact successor chain

`tools/para19_publication.py` now passes its exact successor digest and Git-blob identity to `tools/para29_publication.py`. The latter advances only the same path with the exact recorded predecessor. Unknown digests and mismatched Git blobs receive no successor credit. The original Para 19 transitions have not changed.

The new `tools/para29_previous_inputs.json.gz` archive is independently pinned by SHA-256. Its `replayFiles` contain only newly overwritten files from the immutable accepted main `7c424a436025a85fb3f4b3a94ca7425663fa7b84`; each is checked against that accepted tree's SHA-256 and Git blob before historical replay. Entries already retained by the Para 16, Para 20 or Para 19 archives are excluded, and archive merging rejects overlapping paths. This preserves the original Para 16 verifier's exact input snapshot without replacing any of its evidence.

The same new archive retains the complete native test source from the Para 29 predecessor. Its identity must match the exact predecessor tuple for `ReaderHitTest.java` in the new transition map.

## Native inventory and existing test bodies

All 169 prior top-level `@Test` bodies are byte-for-byte unchanged. Shared helper changes are the separately reviewed continuation parameterization and checks scoped to Para 29. The complete updated Java file has an exact successor identity.

Only these four new methods may accompany the 169 accepted methods:

- `juzTwentyNineDeepReviewLiteralTargetsAtBothWidths`
- `juzTwentyNineDeepReviewReverseTargetsAtBothWidthsAndLayouts`
- `juzTwentyNineDeepReviewWordMeaningsAtBothWidths`
- `juzTwentyNineSuppliedPredicateDoesNotSelectANeighbor`

The live Para 11, 12, 13 and Para 16 precision verifiers explicitly accept that fixed union. They still require the prior method inventories and reject missing or unexpected methods. The Para 16 precision scope still records its historical 169 methods; its live result separately reports the 173 current methods. The original Para 16 deep verifier remains unchanged and still requires 169 methods inside its authenticated historical snapshot.

The five new publication controls verify the exact live publication, reject an edited old assertion, reject an unknown or missing method, reject wrong predecessor identities, and reject an altered archive. These controls are structural checks; native Android execution results are recorded separately by the current run.

## Finalization and validation

The new transition map is frozen after the reviewed source, generated packs, manifests, builder, workflow, existing fixtures and test source stop changing. The local authoring helper allows only the explicit Para 29 content and reviewed integration paths. It never rewrites an old scope, archive, receipt or publication transition. Any later change to a frozen input must be investigated and separately reviewed before refreshing this new unpublished map.

Current validation commands are:

```sh
python3 tools/test_para29_publication.py
python3 docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/verify.py
python3 docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/test_review_gate.py
python3 docs/easy-hindi-reviews/juz-16-precision-review-2026-12-08/historical_review.py
```

The retained Para 11, 12 and 13 gates also run against the current checkout. Native tests, data tests, lint and packaging have their own current execution receipts. Historical reading credit and historical Android results are not refreshed by this publication adapter.
