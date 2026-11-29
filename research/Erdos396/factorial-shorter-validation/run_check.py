from pathlib import Path
import os
import json
import subprocess
import time

root = Path(__file__).resolve().parents[2]
folder = Path(__file__).resolve().parent
lean = root / '.oma/elan/toolchains/leanprover--lean4---v4.33.1/bin/lean'
env = os.environ.copy()
env['LEAN_PATH'] = (root / '.oma/round4-nowrap/lean-path.txt').read_text().strip()
env['LEAN_NUM_THREADS'] = '1'
cmd = [str(lean), '-j1', '-M1536', '-DwarningAsError=true', str(folder / 'MinimalCheck.lean')]
metadata = {'cmd': cmd, 'cwd': str(root), 'LEAN_PATH': env['LEAN_PATH'], 'LEAN_NUM_THREADS': '1', 'timeout_seconds': 240}
(folder / 'check-command.json').write_text(json.dumps(metadata, indent=2) + '\n')
start = time.monotonic()
with (folder / 'MinimalCheck.log').open('w') as log:
    try:
        result = subprocess.run(cmd, cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=240)
        code = result.returncode
    except subprocess.TimeoutExpired:
        code = 124
metadata.update(exit_code=code, elapsed_seconds=round(time.monotonic()-start, 2))
(folder / 'CheckResult.json').write_text(json.dumps(metadata, indent=2) + '\n')
print(json.dumps({'exit_code': code, 'elapsed_seconds': metadata['elapsed_seconds']}))
print((folder / 'MinimalCheck.log').read_text())
