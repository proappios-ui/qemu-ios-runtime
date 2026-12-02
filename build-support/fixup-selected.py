#!/usr/bin/env python3
from pathlib import Path
import subprocess,os,sys
root=Path(__file__).resolve().parent
sysroot=root/'sysroot-iOS-TCI-arm64'
files=[]
for p in sorted((root/'reference/Frameworks').glob('*.framework')):
 lib=sysroot/'lib'/f'lib{p.stem}.dylib'
 if not lib.is_file():
  if '--partial' in sys.argv:continue
  raise RuntimeError(f'Missing source-built library: {lib}')
 files.append(str(lib))
subprocess.run(['/bin/bash',str(root/'UTM-5.0.9-2/scripts/fixup.sh'),'-p','ios-tci','-s',str(sysroot),'-m','15.0',*files],check=True)
# Remove build-machine search paths while preserving the runtime import names.
for p in (sysroot/'Frameworks').glob('*.framework'):
 binary=p/p.stem
 lines=subprocess.check_output(['otool','-l',str(binary)],text=True).splitlines()
 for i,line in enumerate(lines):
  if line.strip()=='cmd LC_RPATH':
   path=lines[i+2].strip().split('path ',1)[1].split(' (offset')[0]
   if path.startswith(str(root)):
    subprocess.run(['install_name_tool','-delete_rpath',path,str(binary)],check=True)
