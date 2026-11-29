from pathlib import Path
import datetime, hashlib, json, os, subprocess, time

root = Path(__file__).resolve().parents[2]
folder = Path(__file__).resolve().parent
harness = folder/'TowerEvalCheck.lean'
sha = hashlib.sha256(harness.read_bytes()).hexdigest()
prior = json.loads((root/'.oma/round30-shorter/BridgeCheck2-command.json').read_text())
command = [str(root/'.oma/elan/toolchains/leanprover--lean4---v4.33.1/bin/lean'),'-j1','-M2048','-DwarningAsError=true',str(harness)]
record = {'command':command,'cwd':str(root),'LEAN_PATH':prior['LEAN_PATH'],
 'LEAN_NUM_THREADS':'1','timeout_seconds':240,'harness_sha256':sha,
 'started_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'scope':'Exact changed tower_eval helper and unchanged towerEquiv definition; canonical target/import chain is not compiled.'}
(folder/'Check-command.json').write_text(json.dumps(record,indent=2)+'\n')
env = dict(os.environ,LEAN_PATH=record['LEAN_PATH'],LEAN_NUM_THREADS='1')
start = time.monotonic()
try:
 result = subprocess.run(command,cwd=root,env=env,text=True,capture_output=True,timeout=240)
 output = result.stdout + result.stderr
 record['exit_code'] = result.returncode
except subprocess.TimeoutExpired as e:
 output = (e.stdout or b'') + (e.stderr or b'')
 if isinstance(output,bytes): output = output.decode(errors='replace')
 record['exit_code'] = 124
 record['timeout_expired'] = True
record['elapsed_seconds'] = round(time.monotonic()-start,3)
record['finished_at_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
record['source_unchanged'] = hashlib.sha256(harness.read_bytes()).hexdigest()==sha
(folder/'Check.log').write_text(output)
(folder/'CheckResult.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
print(output)
