"""Create deterministic suite/plugin and individual archives from public files."""
import hashlib
import json
from pathlib import Path
import zipfile

from validate import ROOT, validate


def archive(path, files):
    path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,source in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16;z.writestr(info,source.read_bytes())
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(root=ROOT,destination=None):
    root=Path(root);validate(root)
    destination=Path(destination or root/'dist');destination.mkdir(parents=True,exist_ok=True)
    release=json.loads((root/'release.json').read_text());packages=[];sums={}
    for entry in release['skills']:
        name=entry['name'];folder=root/'skills'/name;m=json.loads((folder/'package_manifest.json').read_text())
        files={name+'/'+rel:folder/rel for rel in [*m['files'],'package_manifest.json']}
        filename=name+'.zip';digest=archive(destination/filename,files);sums[filename]=digest
        packages.append({'name':name,'version':m['version'],'url':'/downloads/'+filename,'sha256':digest,
            'manifest_sha256':hashlib.sha256(json.dumps(m,sort_keys=True).encode()).hexdigest(),
            'requires':m.get('requires'),'template':m.get('template'),'licensing':m['licensing']})
    plugin={}
    for directory in ['skills','assets','LICENSES','.claude-plugin','.agents/plugins']:
        for p in (root/directory).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':plugin[p.relative_to(root).as_posix()]=p
    for rel in ['plugin.json','README.md','README.zh-CN.md','LICENSE','NOTICE.md','PRIVACY.md','SETUP.md','licensing.json','release.json','connect.py','docs/examples.md']:
        plugin[rel]=root/rel
    filename='kumichem-skills-'+release['version']+'.zip'
    sums[filename]=archive(destination/filename,plugin)
    (destination/'agent-packages.json').write_text(json.dumps({'version':1,'packages':packages},indent=2)+'\n')
    sums['agent-packages.json']=hashlib.sha256((destination/'agent-packages.json').read_bytes()).hexdigest()
    (destination/'SHA256SUMS').write_text(''.join(digest+'  '+name+'\n' for name,digest in sorted(sums.items())))
    return {'version':release['version'],'packages':len(packages),'plugin_files':len(plugin),'plugin_zip':filename,'sha256':sums[filename]}


if __name__=='__main__':print(json.dumps(build()))
