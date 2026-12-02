#!/usr/bin/env python3
"""Package the pinned dependency closure and genuine DWARF without touching the app."""
from pathlib import Path
import hashlib,json,plistlib,re,shutil,subprocess,sys
root=Path(__file__).resolve().parent
original=root/'reference'
references={x['framework']:x for x in json.loads((original/'reference.json').read_text())}
sysroot=root/'sysroot-iOS-TCI-arm64'
out=root/'candidate'

def run(*args):return subprocess.check_output(args,text=True,stderr=subprocess.STDOUT)
def uuid(p):
 return re.findall(r'UUID: ([0-9A-F-]+) \(([^)]+)\)',run('xcrun','dwarfdump','--uuid',str(p)))
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
manifest=[]
for framework in sorted((original/'Frameworks').glob('*.framework')):
 name=framework.stem
 # fixup.sh generates framework names from installed dylib sonames.
 src=sysroot/'Frameworks'/framework.name/name
 if not src.is_file():
  if '--partial' in sys.argv:continue
  raise RuntimeError(f'Missing rebuilt framework: {src}')
 dest=out/'Frameworks'/framework.name
 if dest.exists():shutil.rmtree(dest)
 shutil.copytree(framework,dest,ignore=shutil.ignore_patterns('_CodeSignature'))
 shutil.copy2(src,dest/name)
 dsym=out/'dSYMs'/f'{name}.framework.dSYM'
 dsym.parent.mkdir(parents=True,exist_ok=True)
 if dsym.exists():shutil.rmtree(dsym)
 subprocess.run(['xcrun','dsymutil',str(src),'-o',str(dsym)],check=True)
 dwarf=dsym/'Contents/Resources/DWARF'/name
 if not dwarf.exists():
  # dsymutil derives the DWARF executable name from its input.
  raise RuntimeError(f'Missing DWARF: {dwarf}')
 if not uuid(src) or uuid(src)!=uuid(dwarf):raise RuntimeError(f'UUID mismatch: {name}')
 debug=run('xcrun','dwarfdump','--debug-info','--recurse-depth=0',str(dwarf))
 if 'DW_TAG_compile_unit' not in debug:raise RuntimeError(f'No genuine DWARF: {name}')
 subprocess.run(['xcrun','dwarfdump','--verify',str(dwarf)],check=True,stdout=subprocess.DEVNULL)
 subprocess.run(['xcrun','strip','-S','-x',str(dest/name)],check=True)
 assert uuid(dest/name)==uuid(dwarf)
 oldexports=set(references[name]['exports'])
 exports=set(run('nm','-gjU',str(dest/name)).splitlines())
 manifest.append({'framework':name,'uuid':uuid(dest/name),'binary_sha256':sha(dest/name),'dwarf_sha256':sha(dwarf),'removed_exports':sorted(oldexports-exports),'original_uuid':references[name]['uuid']})
 print(f'PACKAGED {name}: {uuid(dwarf)}; {len(oldexports-exports)} old exports absent',flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
# Full dependency closure and bindings must resolve before this candidate is usable.
errors=[]
for item in manifest:
 name=item['framework'];binary=out/'Frameworks'/f'{name}.framework'/name
 for dep in run('otool','-L',str(binary)).splitlines()[1:]:
  dep=dep.strip().split(' (')[0]
  if dep.startswith(('/usr/lib/','/System/Library/')):continue
  m=re.fullmatch(r'@rpath/([^/]+)\.framework/\1',dep)
  if not m or not (out/'Frameworks'/f'{m[1]}.framework'/m[1]).is_file():errors.append(f'{name}: unresolved import {dep}')
 for symbol in ['_qemu_init','_qemu_main_loop','_qemu_cleanup'] if name=='qemu-aarch64-softmmu' else []:
  if symbol not in set(run('nm','-gjU',str(binary)).splitlines()):errors.append(f'{name}: missing {symbol}')
(out/'dependency-errors.json').write_text(json.dumps(errors,indent=2))
if errors:raise RuntimeError('\n'.join(errors))
print(f'{len(manifest)} framework/dSYM pairs and dependency paths verified.')
