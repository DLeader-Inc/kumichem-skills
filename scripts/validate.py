"""Validate the public distribution without accounts, dependencies or paid calls."""
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = {'kumichem-aso-gapmer','kumichem-sirna-research','kumichem-mrna-research'}


def validate(root=ROOT):
    root=Path(root); release=json.loads((root/'release.json').read_text())
    licenses=json.loads((root/'licensing.json').read_text())
    assert release['version']=='2.10.0'
    assert len(release['skills'])==26
    count=0
    for entry in release['skills']:
        folder=root/'skills'/entry['name'];m=json.loads((folder/'package_manifest.json').read_text())
        assert m['version']==entry.get('version', release['version']) and m['skill']==entry['name']
        actual={p.relative_to(folder).as_posix() for p in folder.rglob('*')
                if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
        assert actual==set(m['files'])|{'package_manifest.json'}, entry['name']
        assert (folder/'LICENSE').is_file()
        for rel,expected in m['files'].items():
            p=PurePosixPath(rel)
            assert not p.is_absolute() and '..' not in p.parts
            file=folder/rel
            assert not file.is_symlink() and file.resolve().is_relative_to(folder.resolve())
            assert hashlib.sha256(file.read_bytes()).hexdigest()==expected, str(file)
            assigned=m['licensing']['overrides'].get(rel,m['licensing']['default'])
            public_path=file.relative_to(root).as_posix()
            assert licenses['overrides'].get(public_path,licenses['default'])==assigned
            if file.suffix=='.py':
                assert assigned=='MIT'
                ast.parse(file.read_text(),filename=public_path)
        template=m.get('template')
        if template:assert m['files'][template['path']]==template['sha256']
        front=re.match(r'\A---\n(.*?)\n---', (folder/'SKILL.md').read_text(), re.S).group(1)
        expected='CC-BY-NC-4.0' if entry['name'] in WORKFLOWS else 'MIT'
        assert 'license: '+expected in front
        count+=len(actual)
    # Only allow the deliberate public export; ignore local Git/build/test caches.
    keys=re.compile(r'\b(?:sk-proj-|sk-ant-|gh[pousr]_)[A-Za-z0-9_-]{20,}|\bkc_[A-Za-z0-9_-]{32,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')
    for p in root.rglob('*'):
        rel=p.relative_to(root)
        if any(part in {'.git','dist','__pycache__','.pytest_cache','.venv'} for part in rel.parts):continue
        assert not p.is_symlink(), str(rel)
        if not p.is_file():continue
        assert p.name not in {'.env','credentials.json','api_state.json','versions.lock.json'}
        assert p.suffix not in {'.bson','.sqlite','.pt','.pth','.ckpt','.safetensors'}
        if p.suffix in {'.py','.md','.json','.yaml','.yml','.txt'}:
            text=p.read_text()
            assert not keys.search(text), 'Credential-shaped literal in '+str(rel)
            assert not re.search(r'/home/(?:z|ubuntu)/',text), 'Private host path in '+str(rel)
    portable=json.loads((root/'plugin.json').read_text())
    claude=json.loads((root/'.claude-plugin/plugin.json').read_text())
    assert portable['version']==claude['version']==release['version']
    assert portable['extensions']['com.openai']['requires_local_executor'] is True
    assert portable['license']==claude['license']=='MIT AND CC-BY-NC-4.0'
    assert count<512
    return {'status':'passed','version':release['version'],'skills':len(release['skills']),
            'skill_files':count,'licenses':'file-scoped MIT / CC-BY-NC-4.0',
            'credentials_or_scientific_calls_required':False}


if __name__=='__main__':print(json.dumps(validate()))
