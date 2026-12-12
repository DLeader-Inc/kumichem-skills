#!/usr/bin/env python3
"""Install KumiChem skills with Python's standard library; secrets stay local.

Read this file before running it. It contacts only the origin in the downloaded
configuration, validates package hashes, and checks identity/usage without jobs.
Supported local hosts: Codex and Claude Code on macOS/Linux (or WSL).
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid
from zipfile import ZipFile

SKILLS = ('kumichem-aso-gapmer', 'kumichem-aso-activity', 'kumichem-rna-structure', 'kumichem-sequence-search', 'kumichem-sirna-candidates', 'kumichem-mrna-cds-optimize', 'kumichem-sirna-research', 'kumichem-mrna-research')

class SetupError(ValueError):
    pass

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise SetupError('Redirect refused. Use the original workspace address.')

def fetch(url, key=None):
    headers = {'Authorization': 'Bearer ' + key} if key else {}
    try:
        with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url, headers=headers), timeout=60) as response:
            return response.read(20_000_001)
    except urllib.error.HTTPError as error:
        raise SetupError('Connection HTTP %s. Check your workspace and key status.' % error.code) from None
    except (urllib.error.URLError, TimeoutError):
        raise SetupError('Connection unavailable. No scientific task was submitted.') from None

def read_config(file):
    file = Path(file).expanduser()
    if file.is_symlink() or not file.is_file():
        raise SetupError('Choose a regular downloaded credentials file, not a symlink.')
    if os.name != 'nt': file.chmod(0o600)
    try: config = json.loads(file.read_text())
    except (ValueError, UnicodeError): raise SetupError('Invalid credentials JSON.') from None
    if not isinstance(config, dict) or not isinstance(config.get('api_url'), str):
        raise SetupError('Invalid credentials format.')
    url = config.get('api_url', '').rstrip('/')
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != 'https' or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path != '/api':
        raise SetupError('Credentials must specify an HTTPS workspace URL ending in /api.')
    key = config.get('api_key', '')
    if not isinstance(key, str) or not key.startswith('kc_') or any(c.isspace() for c in key):
        raise SetupError('Credentials do not contain a valid personal API key.')
    return {'version': 1, 'api_url': url, 'api_key': key}

def unpack(data, name, target, expected):
    if len(data) > 20_000_000 or hashlib.sha256(data).hexdigest() != expected:
        raise SetupError('Package checksum mismatch: ' + name)
    with ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if sum(entry.file_size for entry in entries) > 60_000_000:
            raise SetupError('Package is too large.')
        paths = set()
        for entry in entries:
            p = PurePosixPath(entry.filename)
            mode = entry.external_attr >> 16
            if '\\' in entry.filename or p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0] != name or len(p.parts) < 2 or stat.S_ISLNK(mode) or entry.filename in paths:
                raise SetupError('Unsafe package path.')
            paths.add(entry.filename)
        manifest = json.loads(archive.read(name + '/package_manifest.json'))
        expected_files = set(manifest['files']) | {'package_manifest.json'}
        if paths != {name + '/' + path for path in expected_files}:
            raise SetupError('Unexpected package contents.')
        for relative, digest in manifest['files'].items():
            if hashlib.sha256(archive.read(name + '/' + relative)).hexdigest() != digest:
                raise SetupError('Skill file checksum mismatch.')
        for entry in entries:
            relative = PurePosixPath(entry.filename).parts[1:]
            file = target.joinpath(*relative)
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(archive.read(entry)); file.chmod(0o644)

def private_save(file, config):
    file = Path(file).expanduser()
    file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if file.is_symlink(): raise SetupError('Credentials destination must not be a symlink.')
    fd, temporary = tempfile.mkstemp(dir=file.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(config, stream, indent=2); stream.write('\n')
        os.replace(temporary, file)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)

def install(config, host, destination=None, replace=False):
    home = Path.home()
    destination = Path(destination).expanduser() if destination else home / ('.agents/skills' if host == 'codex' else '.claude/skills')
    require_website_destination(destination)
    # Public downloads have no Authorization header. Secrets are sent only to API checks.
    origin = config['api_url'][:-4]
    metadata = json.loads(fetch(origin + '/downloads/agent-packages.json'))
    identity = json.loads(fetch(config['api_url'] + '/identity', config['api_key']))
    usage = json.loads(fetch(config['api_url'] + '/usage', config['api_key']))
    tools = json.loads(fetch(config['api_url'] + '/tools', config['api_key']))
    if not identity.get('account_id') or not isinstance(tools.get('tools'), list):
        raise SetupError('Unexpected workspace response.')
    names=tuple(item['name'] for item in metadata['packages'])
    if len(names)!=len(set(names)) or any(not name.startswith('kumichem-') or '/' in name or '\\' in name for name in names):raise SetupError('Unsafe package metadata')
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.kumichem-install-', dir=destination) as temporary:
        staged = Path(temporary)
        for name in names:
            entry = next((p for p in metadata['packages'] if p['name'] == name), None)
            if not entry or entry.get('url') != '/downloads/' + name + '.zip':
                raise SetupError('Package is unavailable: ' + name)
            unpack(fetch(origin + entry['url']), name, staged / name, entry['sha256'])
            old = destination / name
            if old.is_symlink(): raise SetupError('Existing skill is a symlink; select a separate installation directory.')
            if old.exists() and not replace:
                existing = {str(p.relative_to(old)): p.read_bytes() for p in old.rglob('*') if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts}
                new = {str(p.relative_to(staged / name)): p.read_bytes() for p in (staged / name).rglob('*') if p.is_file()}
                if any(p.is_symlink() for p in old.rglob('*')) or existing != new:
                    raise SetupError('Existing skill differs: ' + name + '. Use --replace to keep a backup and update it, or choose --destination.')
        credentials = home / '.config/kumichem/credentials.json'
        if credentials.exists():
            if credentials.is_symlink() or credentials.stat().st_mode & 0o077:
                raise SetupError('Existing credentials must be a private regular file.')
            if json.loads(credentials.read_text()) != config and not replace:
                raise SetupError('Existing credentials differ. Use --replace to deliberately rotate the local key.')
        for name in names:
            old = destination / name
            if old.exists():
                if not replace: continue
                backup = destination.parent / '.kumichem-skill-backups' / uuid.uuid4().hex / name
                backup.parent.mkdir(parents=True, exist_ok=True)
                old.rename(backup)
            shutil.move(str(staged / name), old)
        private_save(credentials, config)
    return {'status': 'connected', 'host': host, 'skills_directory': str(destination), 'credentials_file': str(credentials), 'skills': list(names), 'available_credits': usage.get('available'), 'scientific_tasks_submitted': 0}

def destination_for(host,destination=None):
    return Path(destination).expanduser() if destination else Path.home()/('.agents/skills' if host=='codex' else '.claude/skills')

def require_website_destination(target):
    """An explicit update must not overwrite a git tree or plugin installation."""
    target=Path(target)
    for directory in (target,target.parent,target.parent.parent):
        lock=directory/'skills-lock.json'
        if lock.is_file():
            try:
                skills=json.loads(lock.read_text()).get('skills',{})
            except (OSError,ValueError):
                raise SetupError('Installer lock is unreadable; preserve the installation and use its original manager.') from None
            if not isinstance(skills,dict) or any(name.startswith('kumichem-') for name in skills):
                raise SetupError('Skills CLI-managed installation; update it through the original skills installer.')
    for directory in (target,target.parent,target.resolve(),target.resolve().parent):
        if (directory/'.git').exists() or any((directory/name).is_file() for name in
                ('plugin.json','.claude-plugin/plugin.json','.codex-plugin/plugin.json')):
            raise SetupError('Repository or plugin-managed installation; update it through its original manager.')
    if '.claude/plugins/cache' in target.as_posix() or '.codex/plugins/cache' in target.as_posix():
        raise SetupError('Plugin-managed installation; update it through the plugin manager.')


def check_updates(config,host,destination=None):
    target=destination_for(host,destination)
    origin=config['api_url'][:-4]
    latest=json.loads(fetch(origin+'/downloads/agent-packages.json'))
    release=json.loads(fetch(config['api_url']+'/releases'))
    if latest.get('version')!=1 or release.get('protocol_version')!=1:raise SetupError('Download the current connect.py installer; this update protocol is newer than this installer')
    rows=[]
    for item in latest['packages']:
        name=item['name']
        if not name.startswith('kumichem-') or '/' in name or '\\' in name:raise SetupError('Unsafe Skill name')
        folder=target/name;path=folder/'package_manifest.json'
        if not folder.exists():
            rows.append({'name':name,'status':'not_installed','latest_version':item.get('version')});continue
        if folder.is_symlink() or not path.is_file():raise SetupError('Unmanaged Skill: '+name)
        installed=json.loads(path.read_text())
        files=installed.get('files',{})
        if installed.get('format')=='kumichem-skills-v3' and name=='kumichem-skills-v3' and 'version' not in installed:
            # The previously shipped V3 archive used suite-prefixed file paths.
            # Verify its real contents before treating it as an automatic upgrade.
            prefix=name+'/'
            if not files or any(not key.startswith(prefix) for key in files):raise SetupError('Invalid previous V3 manifest')
            files={key[len(prefix):]:digest for key,digest in files.items()}
        if any(PurePosixPath(key).is_absolute() or '..' in PurePosixPath(key).parts or '\\' in key for key in files):raise SetupError('Unsafe installed manifest')
        clean=not any(p.is_symlink() for p in folder.rglob('*'))
        expected=set(files)|{'package_manifest.json'}
        actual={p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
        clean=clean and expected==actual and all((folder/file).is_file() and hashlib.sha256((folder/file).read_bytes()).hexdigest()==digest for file,digest in files.items())
        # Compare the manifest itself with the published manifest during staging,
        # even when an author forgot a semantic version bump.
        rows.append({'name':name,'status':'current' if item.get('manifest_sha256')==hashlib.sha256(json.dumps(installed,sort_keys=True).encode()).hexdigest() else 'update_available','installed_version':installed.get('version','legacy-v3'),'latest_version':item.get('version'),'locally_modified':not clean})
    published={item['name'] for item in latest['packages']}
    for folder in target.glob('kumichem-*'):
        if folder.is_dir() and folder.name not in published:
            rows.append({'name':folder.name,'status':'no_longer_published','action':'Inspect migrations; retained locally, not automatically removed'})
    return {'skills':rows,'release':release.get('release'),'changes':release.get('changes',[]),'migrations':release.get('migrations',[]),'scientific_tasks_submitted':0}


def update(config,host,destination=None,replace=False):
    require_website_destination(destination_for(host,destination))
    report=check_updates(config,host,destination)
    target=destination_for(host,destination);origin=config['api_url'][:-4]
    metadata=json.loads(fetch(origin+'/downloads/agent-packages.json'))
    changed=[];backups=[]
    target.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.kumichem-update-',dir=target) as temporary:
        staged=Path(temporary)
        for row in report['skills']:
            if row['status']=='no_longer_published':continue
            name=row['name'];entry=next(p for p in metadata['packages'] if p['name']==name)
            if entry.get('url')!='/downloads/'+name+'.zip':raise SetupError('Invalid package URL')
            unpack(fetch(origin+entry['url']),name,staged/name,entry['sha256'])
            old=target/name
            old_files={p.relative_to(old).as_posix():p.read_bytes() for p in old.rglob('*') if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts}
            new_files={p.relative_to(staged/name).as_posix():p.read_bytes() for p in (staged/name).rglob('*') if p.is_file()}
            if old_files==new_files:continue
            if row.get('locally_modified') and not replace:raise SetupError('Locally modified Skill: '+name+'; preserve your changes or explicitly use --replace')
            changed.append(name)
        # Download/validate EVERY changed package before changing any installation.
        try:
            for name in changed:
                backup=target.parent/'.kumichem-skill-backups'/uuid.uuid4().hex/name
                backup.parent.mkdir(parents=True,exist_ok=True)
                if (target/name).exists():
                    (target/name).rename(backup);backups.append((name,backup))
                else:
                    backups.append((name,None))
                shutil.move(str(staged/name),target/name)
        except OSError:
            for name,backup in reversed(backups):
                if (target/name).exists():shutil.rmtree(target/name)
                if backup is not None:backup.rename(target/name)
            raise SetupError('Update failed; previous Skills restored') from None
    return {**report,'status':'updated' if changed else 'current','updated':changed,'backups':[str(p) for _,p in backups if p is not None],'credentials_changed':False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, help='Path to downloaded kumichem-credentials.json; never a raw key')
    parser.add_argument('--host', choices=('codex', 'claude'), required=True)
    parser.add_argument('--destination', help='Optional explicit skills directory')
    parser.add_argument('--replace', action='store_true', help='Replace differing credentials/skills; keep previous skill directories as backups')
    mode=parser.add_mutually_exclusive_group();mode.add_argument('--check',action='store_true',help='List versions, new features and migrations without installing');mode.add_argument('--update',action='store_true',help='Update installed official Skills, preserve credentials and keep backups')
    args = parser.parse_args()
    try:
        config=read_config(args.config)
        result=check_updates(config,args.host,args.destination) if args.check else update(config,args.host,args.destination,args.replace) if args.update else install(config,args.host,args.destination,args.replace)
    except SetupError as error:
        print('Setup could not finish: ' + str(error))
        raise SystemExit(1) from None
    except (ValueError, OSError, KeyError):
        # No tracebacks or source data: even malformed private JSON can contain a key.
        print('Setup could not finish. Check the configuration, connection and existing installation. No scientific tasks were submitted.')
        raise SystemExit(1) from None
    print(json.dumps(result, indent=2))
    print('Restart the agent session to discover the installed skills. Keep the downloaded credentials private; remove the extra Downloads copy after setup.')

if __name__ == '__main__': main()
