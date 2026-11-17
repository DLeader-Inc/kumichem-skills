"""Daily capability discovery and immutable per-run dependency snapshots."""
import hashlib,json,time
from pathlib import Path


def check(client,refresh=False):
    manifest=json.loads((Path(__file__).resolve().parents[1]/'package_manifest.json').read_text())
    cache=Path.home()/'.cache/kumichem/releases'/ (hashlib.sha256(client.url.encode()).hexdigest()+'.json')
    current=None
    if not refresh and cache.is_file():
        try:
            saved=json.loads(cache.read_text())
            if saved['api_url']==client.url and 0<=time.time()-saved['checked_epoch']<86400:current=saved['release']
        except (ValueError,KeyError,TypeError):pass
    if current is None:
        current=client.request('GET','/releases')
        if current.get('protocol_version')!=1 or not isinstance(current.get('tools'),dict):raise ValueError('Unsupported release discovery protocol')
        from client import write_json
        write_json(cache,{'api_url':client.url,'checked_epoch':time.time(),'release':current})
    required=manifest['requires']['tools'];problems=[]
    package=Path(__file__).resolve().parents[1]
    for relative,expected in manifest['files'].items():
        file=package/relative
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest()!=expected:
            raise ValueError('Installed Skill has local changes; preserve them in an overlay or restore the official package before a new run')
    for tool,minimum in required.items():
        minimum=str(minimum)+'.0.0' if isinstance(minimum,int) else minimum
        remote=current['tools'].get(tool)
        if not remote:
            problems.append(tool);continue
        actual=tuple(map(int,remote['version'].split('.')));needed=tuple(map(int,minimum.split('.')))
        if actual[0]!=needed[0] or actual<needed:problems.append(tool)
    if problems:raise ValueError('Skill update required for tool contracts: '+', '.join(problems)+'; run connect.py --check, then --update')
    template=manifest.get('template')
    if template:
        file=Path(__file__).resolve().parents[1]/template['path']
        if hashlib.sha256(file.read_bytes()).hexdigest()!=template['sha256']:raise ValueError('Template changed locally; preserve customizations in a separate overlay before starting a new run')
    lock={'api_url':client.url,'skill':manifest['skill'],'skill_version':manifest['version'],
        'package_manifest_sha256':hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest(),
        'release_sha256':current['sha256'],'template':template,
        'tools':{name:current['tools'][name] for name in required}}
    path=client.root/'versions.lock.json'
    if path.exists():
        saved=json.loads(path.read_text())
        if saved['api_url']!=client.url or saved['skill']!=lock['skill'] or saved['package_manifest_sha256']!=lock['package_manifest_sha256'] or saved['tools']!=lock['tools']:
            raise ValueError('Run dependency versions changed. Keep this run intact; start a new run or restore its pinned package/service before new submissions')
        lock=saved
    else:
        from client import write_json
        write_json(path,lock)
    packages=current.get('packages',[])
    latest=next((p for p in packages if p['name']==manifest['skill']),{})
    return {'compatible':True,'skill':manifest['skill'],'installed_version':manifest['version'],
        'latest_version':latest.get('version'),'update_available':bool(latest and latest.get('version')!=manifest['version']),
        'changes':current.get('changes',[]),'capabilities':{name:{key:current['tools'][name][key] for key in ('selectors','model_version','implementations') if key in current['tools'][name]} for name in required},'available_tools':list(current['tools']),'lock':str(path),'scientific_tasks_submitted':0}
