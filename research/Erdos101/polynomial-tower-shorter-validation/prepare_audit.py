from pathlib import Path
import difflib, hashlib, importlib.util, json, re, shutil, subprocess

root = Path(__file__).resolve().parents[2]
folder = Path(__file__).resolve().parent
target = 'Erdos101.erdos_101.R1.H2.R1.H2.R3.H1'
parent_id = target.rsplit('.', 1)[0]
original = (folder / 'Main3.lean').read_text()
candidate = (folder / 'CandidateTowerEval.lean').read_text()
parent = (folder / 'Parent101.lean').read_text()
digest = lambda s: hashlib.sha256(s.encode()).hexdigest()
blob = lambda s: hashlib.sha1(('blob ' + str(len(s.encode())) + '\0').encode() + s.encode()).hexdigest()
declaration = candidate[candidate.index('private lemma tower_eval'):candidate.index('private lemma tower_bounds')]
old_decl = original[original.index('private lemma tower_eval'):original.index('private lemma tower_bounds')]
equiv = candidate[candidate.index('private noncomputable def towerEquiv'):candidate.index('private lemma tower_eval')]
assert equiv == original[original.index('private noncomputable def towerEquiv'):original.index('private lemma tower_eval')]
assert original[original.index('private lemma tower_bounds'):] == candidate[candidate.index('private lemma tower_bounds'):]
assert original.splitlines()[:3] == candidate.splitlines()[:3]
assert old_decl[:old_decl.index(':= by')] == declaration[:declaration.index(':= by')]
assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b', candidate)
statement = parent[parent.index('def H1 : Prop :='):parent.index('/-- Disjoint-curve concurrent-quadruple')].strip()
(folder / 'TargetH1.txt').write_text(statement + '\n')
harness = '''import Mathlib.Algebra.MvPolynomial.Equiv
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FinCases

open MvPolynomial
open scoped Classical

''' + equiv + declaration + '\n#print axioms tower_eval\n'
(folder / 'TowerEvalCheck.lean').write_text(harness)
spec = importlib.util.spec_from_file_location('prooflen', root / 'tools/prooflen.py')
prooflen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prooflen)
lengths = {n: prooflen.length(folder / n) for n in ['Main3.lean','Pending43775.lean','CandidateTowerEval.lean']}
lengths['saved'] = lengths['Main3.lean'] - lengths['CandidateTowerEval.lean']
lengths['saved_percent'] = 100 * lengths['saved'] / lengths['Main3.lean']
(folder / 'CandidateLengths.json').write_text(json.dumps(lengths, indent=2) + '\n')
guard = {'candidate_sha256':digest(candidate),'candidate_git_blob':blob(candidate),
 'candidate_utf8_bytes':len(candidate.encode()),'main_git_blob':blob(original),
 'parent_git_blob':blob(parent),'pending_git_blob':blob((folder/'Pending43775.lean').read_text()),
 'imports_unchanged':True,'target':target,'exact_H1_sha256':digest(statement),
 'tower_equivalence_definition_unchanged':True,'tower_eval_statement_unchanged':True,
 'all_later_declarations_unchanged':True,'helper_copied_exactly_to_harness':True,
 'harness_sha256':digest(harness),'forbidden_constructs':[],
 'local_validation_scope':'The exact tower equivalence definition and changed helper declaration only; full canonical proof and imports remain for official CI.'}
(folder / 'SourceGuard.json').write_text(json.dumps(guard,indent=2)+'\n')
(folder / 'Candidate.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),candidate.splitlines(True),fromfile='main',tofile='candidate')))
work = folder / 'lint-work'
(work/'proofs').mkdir(parents=True,exist_ok=True)
(work/'reductions').mkdir(exist_ok=True)
canonical_path = 'proofs/' + target + '.lean'
shutil.copyfile(folder/'CandidateTowerEval.lean',work/canonical_path)
shutil.copyfile(folder/'Parent101.lean',work/('reductions/'+parent_id+'.lean'))
result = subprocess.run(['python3','-I',str(root/'tools/lint.py'),canonical_path,str(root/'data/catalog.json')],cwd=work,text=True,capture_output=True)
(folder/'LintResult.json').write_text(result.stdout)
assert result.returncode == 0,(result.stdout,result.stderr)
print(json.dumps({'guard':guard,'lengths':lengths,'lint_exit_code':result.returncode},indent=2))
