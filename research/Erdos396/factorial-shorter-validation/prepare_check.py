from pathlib import Path
import hashlib
import importlib.util
import json
import difflib
import subprocess
import shutil

folder = Path(__file__).resolve().parent
root = folder.parents[1]
prior = json.loads((folder / 'PriorAudit.json').read_text())
original = (folder / 'OriginalFactorial.lean').read_text()
parent = (folder / 'ParentR3.lean').read_text()
digest = lambda s: hashlib.sha256(s.encode()).hexdigest()
assert digest(original) == prior['main_sha256']
start = original.index('lemma descFactorial_ne_zero_of_le')
stop = original.index('lemma factorization_descFactorial_eq_sum')
candidate = original[:start] + original[stop:]
start = candidate.index(' := by\n', candidate.index('lemma factorization_descFactorial_eq_sum')) + len(' := by\n')
stop = candidate.index('/-- Kummer', start)
candidate = candidate[:start] + prior['proposal']['factorization_descFactorial_eq_sum_body'] + '\n\n' + candidate[stop:]
old_arg = '(descFactorial_ne_zero_of_le (by omega))'
assert candidate.count(old_arg) == 1
candidate = candidate.replace(old_arg, '(' + prior['proposal']['main_nonzero_argument'] + ')')
proposal_sha = digest(candidate)
assert proposal_sha == prior['proposal']['sha256'], (proposal_sha, prior['proposal']['sha256'])
candidate = candidate.replace('-- Credit: @edzhuang\n', '-- Credit: @edzhuang\n'
    '-- Library consolidation; @DPS0340\'s PR #42620 already used the direct\n'
    '-- product-factorization route. The carry and large-prime arguments are unchanged.\n', 1)
(folder / 'CandidateFactorial.lean').write_text(candidate)

first_import, body = candidate.split('\n', 1)
expected_import = 'import OMAReductions.R_Erdos396_erdos_396_R1_H2_R3'
assert first_import == expected_import
namespace = 'OMA.R_Erdos396_erdos_396_R1_H2_R3'
target = parent[parent.index('def H1 : Prop :='):parent.index('/-- The arithmetic core')].rstrip()
assert f'theorem OMA.solution : {namespace}.H1 := by' in body
imports = '''import Mathlib.Data.Nat.Factorial.BigOperators
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Data.Nat.Choose.Central
import Mathlib.Data.Nat.Choose.Factorization
'''
helper_namespace = 'OMA.P_Erdos396_R1_H2_R3_H1'
harness = imports + '\nnamespace ' + namespace + '\n\n' + target + '\n\nend ' + namespace + '\n' + body
for name in ['factorization_descFactorial_eq_sum', 'carries', 'not_dvd_other']:
    harness += '\n#print axioms ' + helper_namespace + '.' + name + '\n'
harness += '\n#print axioms OMA.solution\n'
(folder / 'MinimalCheck.lean').write_text(harness)
unchanged = original[original.index('/-- Kummer'):original.index('end OMA.P_Erdos396_R1_H2_R3_H1')]
assert unchanged in candidate
guard = {'candidate_sha256': digest(candidate), 'proposal_before_credit_sha256': proposal_sha,
    'target_sha256': digest(target), 'target_exact': target in parent,
    'unchanged_carries_and_uniqueness': unchanged in candidate,
    'candidate_body_exact': body in harness, 'harness_sha256': digest(harness),
    'validation_scope': 'Exact copied parent H1 and complete unchanged candidate body, with narrow existing Mathlib imports; canonical ancestor imports deferred to official CI.'}
(folder / 'SourceGuard.json').write_text(json.dumps(guard, indent=2) + '\n')
(folder / 'Candidate.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True), fromfile='main', tofile='candidate')))
spec = importlib.util.spec_from_file_location('prooflen', root / 'tools/prooflen.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
lengths = {name: module.length(folder / name) for name in ['OriginalFactorial.lean', 'CandidateFactorial.lean', 'Pending45070.lean', 'Pending42620.lean']}
(folder / 'Lengths.json').write_text(json.dumps(lengths, indent=2) + '\n')

work = folder / 'lint-work'
(work / 'proofs').mkdir(parents=True, exist_ok=True)
(work / 'reductions').mkdir(exist_ok=True)
proof_path = 'proofs/' + prior['target'] + '.lean'
shutil.copyfile(folder / 'CandidateFactorial.lean', work / proof_path)
shutil.copyfile(folder / 'ParentR3.lean', work / 'reductions/Erdos396.erdos_396.R1.H2.R3.lean')
result = subprocess.run(['python3', '-I', str(root / 'tools/lint.py'), proof_path, str(root / 'data/catalog.json')], cwd=work, text=True, capture_output=True)
(folder / 'LintResult.json').write_text(result.stdout)
assert result.returncode == 0, (result.stdout, result.stderr)
print(json.dumps({'guard': guard, 'lengths': lengths, 'lint_exit_code': result.returncode}, indent=2))
