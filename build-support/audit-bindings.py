#!/usr/bin/env python3
from pathlib import Path
import subprocess,re,json
root=Path(__file__).resolve().parent
new=root/'candidate/Frameworks'
def run(*x):return subprocess.check_output(x,text=True)
exports={p.stem:set(run('nm','-gjU',str(p/p.stem)).splitlines()) for p in new.glob('*.framework')}
errors=[];checked=0
inputs=[(x['framework']+' (original)',x['imports']) for x in json.loads((root/'reference/reference.json').read_text())]
inputs += [(p.stem+' (rebuilt)',run('nm','-m','-u',str(p/p.stem)).splitlines()) for p in new.glob('*.framework')]
for binary,lines in inputs:
 for line in lines:
  m=re.search(r'external (\S+) \(from ([^)]+)\)',line)
  if not m:continue
  symbol,dep=m.groups()
  if dep not in exports:continue
  checked+=1
  if symbol not in exports[dep] and 'weak external' not in line:
   errors.append({'binary':binary,'dependency':dep,'symbol':symbol})
report={'checked_bindings':checked,'unresolved_strong_bindings':errors}
(root/'candidate/binding-audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if errors:raise SystemExit(1)
