from pathlib import Path
import urllib.request,json,hashlib,time
root=Path(__file__).resolve().parent
commit='ed78ab6e1a37f4f11583a0bd038f22ec91f3ff10'
base='https://api.github.com/repos/utmapp/WebKit/contents/Source/ThirdParty/ANGLE/include/'
out=root/'sysroot-iOS-TCI-arm64/include'
cache=root/'angle-headers'
lock=root/'angle-header-manifest.json'
if lock.exists() and cache.exists():
 import shutil
 for row in json.loads(lock.read_text()):
  source=cache/row['path']
  assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256']
  target=out/row['path'];target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
 print('Pinned ANGLE headers restored from verified cache.')
 raise SystemExit(0)
manifest=[]
for folder in ['EGL','GLES','GLES2','GLES3','KHR']:
 url=base+folder+'?ref='+commit
 data=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NetworkToolsAI-source-build'}),timeout=60))
 for item in data:
  if item['type']!='file' or not item['name'].endswith('.h'):continue
  p=out/folder/item['name'];p.parent.mkdir(parents=True,exist_ok=True)
  if not p.exists():p.write_bytes(urllib.request.urlopen(item['download_url'],timeout=60).read())
  manifest.append({'path':folder+'/'+item['name'],'url':item['download_url'],'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(root/'angle-header-manifest.json').write_text(json.dumps(manifest,indent=2));print(f'{len(manifest)} pinned ANGLE headers staged.')
