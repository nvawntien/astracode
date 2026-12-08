"""Build the reviewed Grafana derivative; no runtime plugin download or publication."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def prepare(archive, context, lock=None, recipe=None):
    lock = lock or json.loads((ROOT / 'tools/observability/components.lock.json').read_text())
    recipe = recipe or (ROOT / 'build/observability/Dockerfile').read_bytes()
    if hashlib.sha256(recipe).hexdigest() != lock['derived_grafana']['recipe_sha256']:
        raise ValueError('Grafana recipe differs from reviewed lock')
    if hashlib.sha256(archive.read_bytes()).hexdigest() != lock['plugin']['sha256']:
        raise ValueError('Grafana plugin archive differs from reviewed lock')
    plugin = context / 'plugin'
    plugin.mkdir()
    with zipfile.ZipFile(archive) as source:
        for item in source.infolist():
            path = (plugin / item.filename).resolve()
            if (not path.is_relative_to(plugin.resolve())
                    or stat.S_ISLNK(item.external_attr >> 16)):
                raise ValueError('Unsupported plugin archive entry')
        source.extractall(plugin)
    selected = plugin / lock['plugin']['id']
    document = json.loads((selected / 'plugin.json').read_text())
    if (document['id'] != lock['plugin']['id']
            or document['info']['version'] != lock['plugin']['version']
            or document['dependencies']['grafanaDependency'] != lock['plugin']['grafana_dependency']
            or not (selected / 'MANIFEST.txt').is_file()):
        raise ValueError('Plugin metadata or signed manifest differs')
    for executable in selected.glob('*linux_amd64'):
        executable.chmod(0o755)
    for path in plugin.rglob('*'):
        os.utime(path, (0, 0))
    os.utime(plugin, (0, 0))
    (context / 'Dockerfile').write_bytes(recipe)
    return lock


def local(archive, output):
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='m014-grafana-') as temporary:
        context = Path(temporary)
        lock = prepare(archive, context)
        subprocess.run(['docker', 'buildx', 'build', '--platform', 'linux/amd64',
                        '--network=none', '--provenance=false',
                        '--build-arg', 'SOURCE_DATE_EPOCH=0',
                        '--metadata-file', str(output / 'build-metadata.json'),
                        '--tag', 'offline.invalid/astracode/grafana:fixture',
                        '--output', 'type=oci,dest=' + str(output / 'grafana.oci.tar'),
                        str(context)], check=True)
    with tarfile.open(output / 'grafana.oci.tar') as tree:
        descriptor = json.load(tree.extractfile('index.json'))['manifests'][0]
        while True:
            raw = tree.extractfile('blobs/sha256/' + descriptor['digest'][7:]).read()
            if 'sha256:' + hashlib.sha256(raw).hexdigest() != descriptor['digest']:
                raise ValueError('Derived image descriptor differs')
            manifest = json.loads(raw)
            if 'manifests' not in manifest:
                break
            choices = [d for d in manifest['manifests'] if d.get('platform', {}) == {'architecture': 'amd64', 'os': 'linux'}]
            if len(choices) != 1:
                raise ValueError('Exact Linux amd64 image required')
            descriptor = choices[0]
        result = dict(manifest_digest=descriptor['digest'],
                      local_image_config_digest=manifest['config']['digest'],
                      recipe_sha256=lock['derived_grafana']['recipe_sha256'],
                      plugin_sha256=lock['plugin']['sha256'], registry_publication=False)
    (output / 'identity.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--plugin-archive', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    local(args.plugin_archive.resolve(strict=True), args.output.resolve())
