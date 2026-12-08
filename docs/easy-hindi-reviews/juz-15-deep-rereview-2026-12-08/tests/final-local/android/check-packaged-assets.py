#!/usr/bin/env python3
"""Compare frozen final app assets to three already-built artifacts, read-only.

Run only after audit_integration explicitly confirms that all 29 data gates have
finished and generated assets are frozen. Streams use fixed 256 KiB chunks;
comparison reads uncompressed ZIP member bytes and source files side by side.
Only the requested output file, outside the repository, is written.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import time
import zipfile

REPO = Path('/workspace/scratch/749105721ee8/quran-app-advance')
EVIDENCE = REPO.parent / 'final-android-gates-combined'
CHUNK = 256 * 1024


def digest_stream(stream):
    digest, size = hashlib.sha256(), 0
    while True:
        chunk = stream.read(CHUNK)
        if not chunk:
            break
        digest.update(chunk)
        size += len(chunk)
    return {'sha256': digest.hexdigest(), 'bytes': size}


def digest_file(path):
    with path.open('rb') as stream:
        return digest_stream(stream)


def stat_identity(path):
    stat = path.stat()
    return [stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns]


def compare_streams(source, packaged):
    source_hash, packaged_hash = hashlib.sha256(), hashlib.sha256()
    source_size, packaged_size, first_difference = 0, 0, None
    while True:
        left, right = source.read(CHUNK), packaged.read(CHUNK)
        if not left and not right:
            break
        if left != right and first_difference is None:
            within = next((index for index, pair in enumerate(zip(left, right)) if pair[0] != pair[1]),
                          min(len(left), len(right)))
            first_difference = min(source_size, packaged_size) + within
        source_hash.update(left)
        packaged_hash.update(right)
        source_size += len(left)
        packaged_size += len(right)
    return {
        'exactByteMatch': first_difference is None,
        'sourceSha256': source_hash.hexdigest(), 'packagedSha256': packaged_hash.hexdigest(),
        'sourceBytes': source_size, 'packagedBytes': packaged_size,
        'firstDifferenceOffset': first_difference,
    }


def asset_paths(root):
    return {path.relative_to(root).as_posix(): path
            for path in sorted(root.rglob('*')) if path.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-gates-receipt', type=Path, required=True)
    parser.add_argument('--completion-signal', required=True,
                        help='The actual audit_integration completion signal, recorded verbatim.')
    parser.add_argument('--build-evidence', type=Path, default=EVIDENCE,
                        help='Directory containing the completed four-phase build summary and manifest.')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    evidence = args.build_evidence.resolve()
    output = (args.output or evidence / 'final-packaged-asset-parity.json').resolve()
    if output.is_relative_to(REPO):
        raise ValueError('Evidence output must remain outside the repository')
    if not args.data_gates_receipt.is_file():
        raise ValueError('Completed data-gate receipt is required before comparison')
    # Receipt content is recorded without guessing its schema. The caller must
    # inspect all 29 passing phase results and wait for the explicit agent signal.
    data_receipt_identity = digest_file(args.data_gates_receipt)
    started = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic()
    summary = json.loads((evidence / 'summary.json').read_text())
    expected_manifest_sha = summary['inputManifestSha256']
    manifest_path = evidence / 'input-manifest.json'
    manifest_identity = digest_file(manifest_path)
    if manifest_identity['sha256'] != expected_manifest_sha:
        raise ValueError('The original 203-file build manifest changed')
    expected_inputs = json.loads(manifest_path.read_text())
    if len(expected_inputs) != 203:
        raise ValueError('The original build input identity/count differs')

    assets_root = REPO / 'app/src/main/assets'
    files = asset_paths(assets_root)
    source_stats = {name: stat_identity(path) for name, path in files.items()}
    source_assets = {name: digest_file(path) for name, path in files.items()}
    asset_byte_count = sum(item['bytes'] for item in source_assets.values())
    outcomes = []
    for entry in summary['artifacts']:
        artifact = Path(entry['path'])
        prefix = 'base/assets/' if artifact.suffix == '.aab' else 'assets/'
        record = {
            'path': str(artifact), 'assetPrefix': prefix,
            'expectedArchiveSha256': entry['sha256'], 'expectedArchiveBytes': entry['bytes'],
            'sourceAssetFileCount': len(files), 'sourceAssetUncompressedBytes': asset_byte_count,
            'missingAssets': [], 'unexpectedAssets': [], 'duplicateAssetEntries': [],
            'mismatches': [], 'comparedAssets': {}, 'readErrors': [],
        }
        if not artifact.is_file():
            record.update(missingArchive=True, exactAssetParity=False)
            outcomes.append(record)
            continue
        archive_before = stat_identity(artifact)
        record.update(digest_file(artifact))
        record['archiveMatchesRecordedBuild'] = (record['sha256'] == entry['sha256']
                                                and record['bytes'] == entry['bytes'])
        with zipfile.ZipFile(artifact, 'r') as archive:
            infos = [info for info in archive.infolist()
                     if info.filename.startswith(prefix) and not info.is_dir()]
            counts = Counter(info.filename[len(prefix):] for info in infos)
            members = {info.filename[len(prefix):]: info for info in infos}
            record['packagedAssetEntryCount'] = len(infos)
            record['packagedUniqueAssetFileCount'] = len(members)
            record['duplicateAssetEntries'] = sorted(name for name, count in counts.items() if count != 1)
            record['missingAssets'] = sorted(set(files) - set(members))
            record['unexpectedAssets'] = sorted(set(members) - set(files))
            for name in sorted(set(files) & set(members)):
                try:
                    with files[name].open('rb') as source, archive.open(members[name], 'r') as packaged:
                        result = compare_streams(source, packaged)
                    result['sourceStillMatchesInitialSnapshot'] = (
                        result['sourceSha256'] == source_assets[name]['sha256']
                        and result['sourceBytes'] == source_assets[name]['bytes'])
                    record['comparedAssets'][name] = result
                    if not result['exactByteMatch'] or not result['sourceStillMatchesInitialSnapshot']:
                        record['mismatches'].append({'path': name, **result})
                except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
                    record['readErrors'].append({'path': name, 'error': str(exc)})
        record['archiveUnchangedDuringCheck'] = stat_identity(artifact) == archive_before
        record['comparedAssetCount'] = len(record['comparedAssets'])
        record['matchingAssetCount'] = sum(value['exactByteMatch']
                                          and value['sourceStillMatchesInitialSnapshot']
                                          for value in record['comparedAssets'].values())
        record['exactAssetParity'] = (
            not any(record[key] for key in ('missingAssets', 'unexpectedAssets',
                                           'duplicateAssetEntries', 'mismatches', 'readErrors'))
            and record['comparedAssetCount'] == len(files)
            and record['archiveUnchangedDuringCheck'])
        outcomes.append(record)
        print(json.dumps({'artifact': artifact.name, 'assetCount': len(files),
                          'exactAssetParity': record['exactAssetParity'],
                          'mismatches': len(record['mismatches']),
                          'missing': len(record['missingAssets'])}), flush=True)

    manifest_current, manifest_missing, manifest_mismatch, manifest_unstable = {}, [], [], []
    for name, expected in expected_inputs.items():
        path = REPO / name
        if not path.is_file():
            manifest_missing.append(name)
            continue
        before = stat_identity(path)
        value = digest_file(path)
        manifest_current[name] = value['sha256']
        if stat_identity(path) != before:
            manifest_unstable.append(name)
        if value['sha256'] != expected:
            manifest_mismatch.append({'path': name, 'expectedSha256': expected,
                                      'currentSha256': value['sha256']})
    final_paths = asset_paths(assets_root)
    changed_assets = sorted(name for name, path in final_paths.items()
                            if name not in source_stats or stat_identity(path) != source_stats[name])
    removed_assets = sorted(set(files) - set(final_paths))
    manifest_current_sha = hashlib.sha256(json.dumps(manifest_current, sort_keys=True,
                                                    separators=(',', ':')).encode()).hexdigest()
    manifest_parity = (not manifest_missing and not manifest_mismatch and not manifest_unstable
                       and manifest_current_sha == expected_manifest_sha)
    all_assets_exact = (len(outcomes) == 3 and all(item.get('exactAssetParity') for item in outcomes)
                        and not changed_assets and not removed_assets)
    archives_unchanged = all(item.get('archiveMatchesRecordedBuild', False) for item in outcomes)
    result = {
        'schemaVersion': 1, 'reviewer': '/root/independent_para15_review',
        'purpose': 'Confirm that all final regenerated app assets and recorded production inputs match the already successful builds.',
        'startedUtc': started, 'finishedUtc': datetime.now(timezone.utc).isoformat(),
        'elapsedSeconds': round(time.monotonic() - clock, 3),
        'dataGateCompletionSignal': args.completion_signal,
        'dataGateReceipt': {'path': str(args.data_gates_receipt), **data_receipt_identity},
        'readOnlyRepositoryCheck': True, 'repositoryFilesWritten': [],
        'streamChunkBytes': CHUNK, 'maximumResidentMemoryKiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'comparisonMethod': 'Direct equality of every 256KiB-or-smaller uncompressed member/source chunk, plus SHA256 and byte counts; no extraction and no whole-archive reads.',
        'sourceAssetRoot': str(assets_root), 'sourceAssetFileCount': len(files),
        'sourceAssetUncompressedBytes': asset_byte_count, 'sourceAssets': source_assets,
        'assetsAddedOrChangedDuringCheck': changed_assets, 'assetsRemovedDuringCheck': removed_assets,
        'artifacts': outcomes,
        'productionInputManifest': {
            'path': str(manifest_path), 'recordedSha256': expected_manifest_sha,
            'currentManifestSha256': manifest_current_sha, 'expectedFileCount': 203,
            'checkedFileCount': len(manifest_current), 'missing': manifest_missing,
            'mismatches': manifest_mismatch, 'changedDuringCheck': manifest_unstable,
            'exactParity': manifest_parity,
        },
        'allFinalAssetsExactlyMatchAllThreeArtifacts': all_assets_exact,
        'allThreeArchivesExactlyMatchRecordedBuilds': archives_unchanged,
        'all203ProductionInputsMatchRecordedBuilds': manifest_parity,
        'allChecksPassed': all_assets_exact and archives_unchanged and manifest_parity,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'output': str(output), 'outputSha256': digest_file(output)['sha256'],
                      'allChecksPassed': result['allChecksPassed'], 'assetFileCount': len(files),
                      'elapsedSeconds': result['elapsedSeconds'],
                      'maximumResidentMemoryKiB': result['maximumResidentMemoryKiB']}, indent=2))
    return 0 if result['allChecksPassed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
