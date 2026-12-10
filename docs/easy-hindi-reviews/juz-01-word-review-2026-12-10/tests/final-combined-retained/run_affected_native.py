#!/usr/bin/env python3
"""Record fresh affected native methods from the combined Para 1/Para 3 tree."""
import argparse,hashlib,importlib.util,json,shutil,subprocess,time
from datetime import datetime,timezone
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('--repo',type=Path,required=True)
parser.add_argument('--workdir',type=Path,required=True)
parser.add_argument('--results-dir',type=Path,required=True)
parser.add_argument('--maven',required=True)
parser.add_argument('--sdk',type=Path,required=True)
a=parser.parse_args();R=a.repo.resolve();W=a.workdir.resolve();O=a.results_dir.resolve()
assert not O.exists() or not any(O.iterdir());O.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('retained_runner',R/'docs/easy-hindi-reviews/native-reader/run_all.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
methods=['reviewedJuzOneLiteralTargetsKeepCompleteContext','reviewedParaOneAndTwoWordBoundariesAtBothWidths','productionTapAndLinkedSpansForEveryJuzOneWord','productionTapAndLinkedSpansForEveryJuzOneWordAtNarrowWidth','paraOneAndTwoReportedReverseTargetsKeepPrimaryAndSharedWords','groupDetailsKeepFullHindiSelectionAndExactArabicMembers','reviewedHindiDetailsAndRecallShareAuthoredMeaningsAndScopedSources','finalGlyphOfFirstFatihaWordSelectsTheWordAndWhitespaceDoesNot','openingBismillahAndAyahBodyKeepTheirExactIdentities','paraThreeFreshLiteralSelectionsAtBothWidths','paraThreeFreshReverseTargetsAtBothWidthsAndLayouts','paraThreeFreshWordCardsAtBothWidths','paraThreeFreshClausesKeepCompleteSentences','paraThreePublishedCardsMatchActualAndroidRuntime','productionTapsForEveryJuzThreeWord','reviewedJuzThreeLiteralTargetsKeepCompleteContext']
assert len(methods)==16 and len(set(methods))==16 and set(methods)<=set(r.discover_methods((R/r.TEST_PATH).read_text()))
before=r.input_hashes(R,W);(O/'inputs.json').write_text(json.dumps(before,indent=2)+'\n')
external={str(p):r.sha256(p) for p in [Path(__file__),Path(a.maven),W/'libs/monitor.aar',W/'libs/idling.aar',W/'libs/monitor.jar',W/'libs/idling.jar',a.sdk/'android-all-instrumented-15-robolectric-13954326-i7.jar']}
(O/'execution-inputs.json').write_text(json.dumps(external,indent=2)+'\n')
began=datetime.now(timezone.utc).isoformat();results=[]
for index,name in enumerate(methods,1):
 batch=O/f'{index:02}-{name}';batch.mkdir();reports=W/'target/surefire-reports'
 if reports.exists():shutil.rmtree(reports)
 command=[a.maven,'-B','-ntp','-Drobolectric.dependency.dir='+str(a.sdk),'-DargLine=-Xmx1400m','-DforkCount=1','-DreuseForks=false','-Dsurefire.rerunFailingTestsCount=0','-DfailIfNoTests=true','-Dsurefire.failIfNoSpecifiedTests=true','-Daaris.repo='+str(R),'-Dtest=ReaderHitTest#'+name,'test'];start=time.monotonic()
 with (batch/'maven.log').open('w') as log:p=subprocess.run(command,cwd=W,stdout=log,stderr=subprocess.STDOUT)
 if reports.exists():shutil.copytree(reports,batch/'surefire')
 xml=reports/'TEST-com.aaris.quran.ReaderHitTest.xml';tests=[];problems=[]
 try:
  if not xml.is_file() or len(list(reports.glob('TEST-*.xml')))!=1:raise ValueError('Exactly one ReaderHitTest XML required')
  tests=r.read_report(xml)
 except Exception as error:problems.append(type(error).__name__+': '+str(error))
 stable=before==r.input_hashes(R,W) and all(Path(k).exists() and r.sha256(Path(k))==v for k,v in external.items())
 passed=p.returncode==0 and stable and not problems and len(tests)==1 and tests[0]['name']==name and tests[0]['outcome']=='passed'
 row={'method':name,'exitCode':p.returncode,'seconds':round(time.monotonic()-start,3),'passed':passed,'inputHashesStable':stable,'tests':tests,'problems':problems};results.append(row);(batch/'receipt.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
 if not passed:break
success=len(results)==len(methods) and all(x['passed'] for x in results)
out={'scope':'Affected retained Para 1/2 identities and accepted Para 3 fresh review, complete traversal at both widths, and inherited inline targets','api':35,'engine':'Robolectric 4.16.1 native Android text/graphics','physicalDeviceTest':False,'fullRetainedSuite':False,'selectedMethods':methods,'executions':results,'passed':success,'inputHashesStable':before==r.input_hashes(R,W),'inputCount':len(before),'beganAtUtc':began,'endedAtUtc':datetime.now(timezone.utc).isoformat()}
(O/'results.json').write_text(json.dumps(out,indent=2)+'\n')
raise SystemExit(0 if success else 1)
