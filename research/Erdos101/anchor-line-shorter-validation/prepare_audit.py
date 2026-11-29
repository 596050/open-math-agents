from pathlib import Path
import difflib
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess

root = Path(__file__).resolve().parents[2]
folder = Path(__file__).resolve().parent
target = 'Erdos101.erdos_101.R3.H2.R2.H2.R3.H1'
parent_id = target.rsplit('.', 1)[0]
main = (folder / 'Baseline.lean').read_text()
candidate = (folder / 'CandidateAnchor.lean').read_text()
parent = (folder / 'ParentR3.lean').read_text()
metadata = json.loads((folder / 'PriorMetadata.json').read_text())

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def blob(text):
    raw = text.encode()
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()

def save(name, obj):
    (folder / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')

spec = importlib.util.spec_from_file_location('prooflen', root / 'tools/prooflen.py')
prooflen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prooflen)
for filename, key in [('Baseline.lean', 'baseline_blob'), ('ParentR3.lean', 'parent_blob'),
                      ('Pending50722.lean', 'pending_blob')]:
    assert blob((folder / filename).read_text()) == metadata[key]

imports = lambda text: [line for line in text.splitlines() if line.startswith('import ')]
assert imports(main) == imports(candidate)
statement = lambda text: text[text.index('theorem h1_anchor_pencil'):text.index(':= by')]
assert statement(main) == statement(candidate)
final = lambda text: text[text.index('end Scratch101AnchorPencil'):]
assert final(main) == final(candidate)
credit = next(line for line in main.splitlines() if line.startswith('-- Credit:'))
assert credit in candidate

old_witness = main[main.index('    obtain ⟨hL_mem'):main.index('    exact Finset.mem_image.mpr')]
new_witness = candidate[candidate.index('  obtain ⟨hL_mem'):candidate.index('  exact ⟨(a, x)')]
assert prooflen.strip(old_witness) == prooflen.strip(new_witness)
old_pair = main[main.index('      ⟨(a, x)'):main.index('  calc ')]
new_pair = candidate[candidate.index('  exact ⟨(a, x)') + len('  exact '):candidate.index('\nend ')]
assert prooflen.strip(old_pair) == prooflen.strip(new_pair)
assert not re.search(r'\b(sorry|admit|axiom|unsafe|native_decide)\b', candidate)

h1 = parent[parent.index('def H1 : Prop :='):parent.index('/-- Clean-anchor deletion')].strip()
assert prooflen.strip(h1.split(':=', 1)[1]) == prooflen.strip(statement(candidate).split(':', 1)[1])
(folder / 'TargetH1.txt').write_text(h1 + '\n')
(folder / 'Candidate.diff').write_text(''.join(difflib.unified_diff(
    main.splitlines(True), candidate.splitlines(True), fromfile='Baseline.lean', tofile='CandidateAnchor.lean')))
lengths = {name: prooflen.length(folder / name) for name in
           ['Baseline.lean', 'Pending50722.lean', 'CandidateAnchor.lean']}
lengths['saved'] = lengths['Baseline.lean'] - lengths['CandidateAnchor.lean']
lengths['saved_percent'] = 100 * lengths['saved'] / lengths['Baseline.lean']
assert prooflen.shorter(lengths['Baseline.lean'], lengths['CandidateAnchor.lean'])
save('CandidateLengths.json', lengths)

save('SourceGuard.json', {
    'target': target, 'candidate_sha256': digest(candidate), 'candidate_git_blob': blob(candidate),
    'candidate_utf8_bytes': len(candidate.encode()), 'main_git_blob': blob(main),
    'parent_git_blob': blob(parent), 'pending_git_blob': metadata['pending_blob'],
    'imports_unchanged': True, 'helper_statement_unchanged': True,
    'helper_statement_equals_exact_H1': True, 'exact_H1_sha256': digest(h1),
    'final_OMA_solution_unchanged': True, 'original_credit_unchanged': True,
    'two_point_witness_code_unchanged_modulo_whitespace': True,
    'existential_pair_and_equality_unchanged_modulo_whitespace': True,
    'forbidden_constructs': [],
    'local_kernel_check': 'not attempted; exact geometry imports absent from the existing cache',
    'full_canonical_validation': 'requires official CI'
})

work = folder / 'lint-work'
(work / 'proofs').mkdir(parents=True, exist_ok=True)
(work / 'reductions').mkdir(exist_ok=True)
canonical = 'proofs/' + target + '.lean'
shutil.copyfile(folder / 'CandidateAnchor.lean', work / canonical)
shutil.copyfile(folder / 'ParentR3.lean', work / ('reductions/' + parent_id + '.lean'))
args = ['python3', '-I', str(root / 'tools/lint.py'), canonical, str(root / 'data/catalog.json')]
save('LintInvocation.json', {'args': args, 'cwd': str(work), 'compiler_invoked': False})
result = subprocess.run(args, cwd=work, text=True, capture_output=True)
(folder / 'LintResult.json').write_text(result.stdout)
(folder / 'Lint.log').write_text(result.stderr)
assert result.returncode == 0, (result.returncode, result.stdout, result.stderr)
print(json.dumps({'lengths': lengths, 'lint_exit_code': result.returncode,
                  'candidate_sha256': digest(candidate), 'candidate_git_blob': blob(candidate)}, indent=2))
