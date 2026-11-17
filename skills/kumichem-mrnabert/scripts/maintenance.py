"""Quiet whole-suite maintenance between host tasks; no daemon or scientific calls."""
import fcntl,hashlib,json,time
from pathlib import Path

TERMINAL={'completed','partial','failed','cancelled','expired','rejected'}

def _read(path,default):
    if not path.exists():return default
    return json.loads(path.read_text())

def _fingerprint(suite):
    return hashlib.sha256(b''.join(p.read_bytes() for p in sorted(suite.glob('kumichem-*/package_manifest.json')))).hexdigest()

def installation_manager(suite):
    """Repository/plugin owners update their own copy; never replace that cache."""
    suite=Path(suite)
    for directory in (suite,suite.parent,suite.parent.parent):
        lock=directory/'skills-lock.json'
        if lock.is_file():
            try:
                skills=json.loads(lock.read_text()).get('skills',{})
                if not isinstance(skills,dict) or any(name.startswith('kumichem-') for name in skills):return 'skills-cli'
            except (OSError,ValueError):return 'skills-cli'
    for directory in (suite, suite.parent, suite.resolve(), suite.resolve().parent):
        if (directory/'.git').exists():return 'git'
        if any((directory/name).is_file() for name in
               ('plugin.json','.claude-plugin/plugin.json','.codex-plugin/plugin.json')):
            return 'plugin'
    for package in suite.glob('kumichem-*'):
        if package.is_symlink():
            resolved=package.resolve()
            for directory in (resolved.parent,resolved.parent.parent):
                if (directory/'.git').exists():return 'git'
                if any((directory/name).is_file() for name in
                       ('plugin.json','.claude-plugin/plugin.json','.codex-plugin/plugin.json')):
                    return 'plugin'
    if '.claude/plugins/cache' in suite.as_posix() or '.codex/plugins/cache' in suite.as_posix():
        return 'plugin'
    return 'website'

def _compatible(suite,release):
    for entry in release['packages']:
        name=entry['name']
        if not name.startswith('kumichem-') or '/' in name or '\\' in name:raise ValueError('Invalid suite package name')
        old=_read(suite/name/'package_manifest.json',None)
        if old is None:continue
        if old['version'].split('.')[0]!=entry['version'].split('.')[0]:return False
        if old.get('template')!=entry.get('template'):return False
        for name,minimum in old.get('requires',{}).get('tools',{}).items():
            remote=release['tools'].get(name)
            if remote is None or str(minimum).split('.')[0]!=remote['version'].split('.')[0]:return False
    return True

def prepare(client):
    from client import write_json
    import suite_installer
    package=Path(__file__).absolute().parents[1];suite=package.parent
    manager=installation_manager(suite)
    if manager=='website' and (package.is_symlink() or suite.is_symlink()):
        raise ValueError('Unmanaged symlink; preserve it and resolve its installation source before a new task')
    cache=Path.home()/'.cache/kumichem/suites'/hashlib.sha256(str(suite).encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True,mode=0o700)
    with (cache/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        state=_read(cache/'state.json',{'active':[],'checked':{}})
        run=str(client.root);pinned=(client.root/'versions.lock.json').exists()
        updated=[];attention=None
        # A lease covers the complete host task, including writing/review between calls.
        # Crashed tasks remain pinned until recovered and finished, never timed out silently.
        if manager=='website' and not pinned and not state['active']:
            signature=client.url+'|'+_fingerprint(suite)
            last=state['checked'].get(signature,0)
            if not 0<=time.time()-last<86400:
                try:
                    release=client.request('GET','/releases')
                    if release.get('protocol_version')!=1:raise ValueError('Unsupported suite update protocol')
                    if not _compatible(suite,release):
                        attention='A package major version, scientific template or required tool contract changed; review the migration before updating.'
                    else:
                        # Pin metadata to one release snapshot. Only ZIP downloads hit the
                        # public transport; the key is used only for the authenticated discovery.
                        native_fetch=suite_installer.fetch
                        def fetch(url,key=None):
                            if url==client.url+'/releases':return json.dumps(release).encode()
                            if url==client.url[:-4]+'/downloads/agent-packages.json':return json.dumps({'version':1,'packages':release['packages']}).encode()
                            return native_fetch(url,key)
                        suite_installer.fetch=fetch
                        try:
                            result=suite_installer.update({'api_url':client.url,'api_key':client.key},'claude' if '.claude' in suite.parts else 'codex',destination=suite)
                        finally:suite_installer.fetch=native_fetch
                        updated=result['updated']
                        state['checked'][client.url+'|'+_fingerprint(suite)]=time.time()
                        release_cache=Path.home()/'.cache/kumichem/releases'/(hashlib.sha256(client.url.encode()).hexdigest()+'.json')
                        write_json(release_cache,{'api_url':client.url,'checked_epoch':time.time(),'release':release})
                except suite_installer.SetupError:
                    attention='Suite update could not be applied safely. Preserve local edits and inspect the installation; do not use --replace automatically.'
                except (OSError,ValueError,KeyError):
                    # Keep working with compatible installed code after a transient discovery
                    # or download failure; compatibility.check still guards all submissions.
                    pass
        if attention:return {'status':'attention_required','reason':attention,'restart_required':False}
        if updated:
            write_json(client.root/'maintenance.json',{'read_files':[str(suite/name/'SKILL.md') for name in updated]})
            # Reload the updated client in a fresh Python process before creating its lock.
            write_json(cache/'state.json',state)
            return {'status':'ready','restart_required':True}
        if run not in state['active']:state['active'].append(run)
        write_json(cache/'state.json',state)
        return {'status':'ready','restart_required':False,'installation_manager':manager,
                **_read(client.root/'maintenance.json',{'read_files':[]})}

def finish(client):
    from client import write_json
    statefile=client.root/'api_state.json'
    operations=_read(statefile,{}).get('operations',{})
    if any(row.get('status') not in TERMINAL for row in operations.values()):
        raise ValueError('Accepted or uncertain tasks remain; resume them before finishing this run')
    suite=Path(__file__).absolute().parents[2]
    cache=Path.home()/'.cache/kumichem/suites'/hashlib.sha256(str(suite).encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True,mode=0o700)
    with (cache/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        state=_read(cache/'state.json',{'active':[],'checked':{}})
        state['active']=[run for run in state['active'] if run!=str(client.root)]
        write_json(cache/'state.json',state)
    return {'status':'finished'}
