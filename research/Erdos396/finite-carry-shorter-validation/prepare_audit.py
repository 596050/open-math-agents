from pathlib import Path
import difflib, hashlib, importlib.util, json, math, re, shutil, subprocess

root = Path(__file__).resolve().parents[2]
folder = Path(__file__).resolve().parent
target_id = 'Erdos396.erdos_396.R1.H2.R3.H2.R1.H1'
parent_id = target_id.rsplit('.', 1)[0]
namespace = 'OMA.R_Erdos396_erdos_396_R1_H2_R3_H2_R1'
candidate = (folder / 'CandidateFiniteCarry.lean').read_text()
main = (folder / 'Main396.lean').read_text()
parent = (folder / 'Parent396.lean').read_text()
reused = (folder / 'ReusedCertificate39134.lean').read_text()
digest = lambda s: hashlib.sha256(s.encode()).hexdigest()
blob = lambda s: hashlib.sha1(('blob ' + str(len(s.encode())) + '\0').encode() + s.encode()).hexdigest()
assert digest(candidate) == '49b3fe2ab7d30100f983f20b0fd22e10f41f636606cda917a03d8a2bc50a0531'
assert candidate.splitlines()[:2] == main.splitlines()[:2]

certificate = reused[reused.index('private def witness'):reused.index('theorem OMA.solution')]
assert certificate == candidate[candidate.index('private def witness'):candidate.index('private theorem full_carries')]
table = candidate[candidate.index('private def factors'):candidate.index('private def carries')]
pairs = [(int(p), int(e)) for p, e in re.findall(r'\((\d+), (\d+)\)', table)]
original = [(int(p), int(e), int(prod), int(n)) for p, e, prod, n in
    re.findall(r'rec17396_carry_cert\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', main)]
assert len(pairs) == len(original) == 74
assert pairs == [(p, e) for p, e, _, _ in original]
witness = 20021368432952099
product = math.prod(witness - i for i in range(17))
assert all(n == witness and prod == product for _, _, prod, n in original)
assert product == math.prod(p ** e for p, e in pairs)

start = parent.index('def H1 : Prop :=')
end = parent.index('/-- The refined carry comparisons for `k ≥ 17`')
target = parent[start:end].strip()
assert 'theorem OMA.solution : ' + namespace + '.H1' in candidate
assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b', candidate)

new = candidate[candidate.index('private theorem full_carries'):]
hyp = '(witnessDivides : witness.descFactorial 17 ∣ witness.centralBinom)'
conditional = new.replace('private theorem full_carries (p : ℕ)',
    'private theorem full_carries ' + hyp + ' (p : ℕ)', 1)
conditional = conditional.replace('theorem OMA.solution :',
    'theorem OMA.conditional_solution ' + hyp + ' :', 1)
assert conditional.count('(full_carries p hp)') == 2
conditional = conditional.replace('(full_carries p hp)', '(full_carries witnessDivides p hp)')
restored = conditional.replace('private theorem full_carries ' + hyp + ' (p : ℕ)',
    'private theorem full_carries (p : ℕ)', 1).replace(
    'theorem OMA.conditional_solution ' + hyp + ' :', 'theorem OMA.solution :', 1).replace(
    '(full_carries witnessDivides p hp)', '(full_carries p hp)')
assert restored == new
imports = '''import Mathlib.Data.Nat.Factorial.BigOperators
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Data.Nat.Choose.Central
import Mathlib.Data.Nat.Choose.Factorization
'''
witness_def = candidate[candidate.index('private def witness'):candidate.index('private def factors')].strip()
harness = imports + '\nnamespace ' + namespace + '\n\n' + target + '\n\nend ' + namespace
harness += '\n\nopen Finset\n\n' + witness_def + '\n\n' + conditional
harness += '\n#print axioms full_carries\n#print axioms OMA.conditional_solution\n'
(folder / 'ConditionalBridgeCheck.lean').write_text(harness)

spec = importlib.util.spec_from_file_location('prooflen', root / 'tools/prooflen.py')
prooflen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prooflen)
lengths = {name: prooflen.length(folder / name) for name in
    ['Main396.lean', 'Pending49269.lean', 'CandidateFiniteCarry.lean']}
lengths.update(main_saved=lengths['Main396.lean'] - lengths['CandidateFiniteCarry.lean'],
    main_saved_percent=100*(1-lengths['CandidateFiniteCarry.lean']/lengths['Main396.lean']),
    pending_saved=lengths['Pending49269.lean'] - lengths['CandidateFiniteCarry.lean'],
    pending_saved_percent=100*(1-lengths['CandidateFiniteCarry.lean']/lengths['Pending49269.lean']))
(folder / 'CandidateLengths.json').write_text(json.dumps(lengths, indent=2) + '\n')
guard = dict(candidate_sha256=digest(candidate), candidate_git_blob=blob(candidate),
    candidate_utf8_bytes=len(candidate.encode()), canonical_imports_unchanged=True,
    main_git_blob=blob(main), parent_git_blob=blob(parent),
    target_id=target_id, target_sha256=digest(target), exact_target_copied=True,
    certificate_39134_byte_exact=True, certificate_sha256=digest(certificate),
    witness_unchanged=True, all_74_prime_power_pairs_unchanged=True,
    finite_product_equal_to_original=True, candidate_forbidden_constructs=[],
    harness_sha256=digest(harness), conditional_bridge_bodies_exact=True,
    harness_changes=['Add explicit witnessDivides premise to full_carries.',
        'Rename solution to conditional_solution and add the same premise.',
        'Supply that premise at the two full_carries call sites.',
        'Use four narrow Mathlib imports and the exact copied parent H1.'],
    local_kernel_check='Not run; root may run the conditional bridge harness separately.')
guard_path = folder / 'SourceGuard.json'
if guard_path.exists():
    prior_guard = json.loads(guard_path.read_text())
    if prior_guard.get('candidate_sha256') == guard['candidate_sha256'] and prior_guard.get('harness_sha256') == guard['harness_sha256']:
        for key in ['local_kernel_check', 'conditional_kernel_validation', 'full_canonical_validation']:
            if key in prior_guard:
                guard[key] = prior_guard[key]
guard_path.write_text(json.dumps(guard, indent=2) + '\n')
(folder / 'Candidate.diff').write_text(''.join(difflib.unified_diff(main.splitlines(True),
    candidate.splitlines(True), fromfile='main', tofile='candidate')))

work = folder / 'lint-work'
(work / 'proofs').mkdir(parents=True, exist_ok=True)
(work / 'reductions').mkdir(exist_ok=True)
proof_path = 'proofs/' + target_id + '.lean'
shutil.copyfile(folder / 'CandidateFiniteCarry.lean', work / proof_path)
shutil.copyfile(folder / 'Parent396.lean', work / ('reductions/' + parent_id + '.lean'))
result = subprocess.run(['python3', '-I', str(root / 'tools/lint.py'), proof_path,
    str(root / 'data/catalog.json')], cwd=work, text=True, capture_output=True)
(folder / 'LintResult.json').write_text(result.stdout)
assert result.returncode == 0, (result.stdout, result.stderr)
print(json.dumps({'guard': guard, 'lengths': lengths, 'lint_exit_code': result.returncode}, indent=2))
