#!/usr/bin/env python3
"""Assemble a release with games open; activate its tested archive in maintenance."""
import argparse
import base64
import fcntl
import importlib.util
import re
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tarfile
import tempfile


BASE = Path('/opt/nosweatchess')
DATA = Path('/srv/nosweatchess')
ETC = Path('/etc/nosweatchess')
DEV = Path('/home/dash/no-sweat-lila')


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


def candidate_check(release, expected_main, receipt_name):
    checker = load_module('candidate', Path(__file__).with_name('verify-candidate.py'))
    return checker.verify(release, expected_main, receipt_name, checker.native.read_pin())


def verify_payload(payload, dev):
    release_info = json.loads((payload / 'RELEASE.json').read_text())
    if (release_info.get('branch') != 'main' or release_info.get('sourceVerified') is not True or
            not re.fullmatch(r'[0-9a-f]{40}', release_info.get('gitCommit', ''))):
        raise SystemExit('Release provenance must identify a verified, merged main commit')
    native_fork = load_module('native_fork', payload / 'deployment/lila/native-fork.py')
    native_pin = native_fork.read_pin(payload / 'deployment/lila/native-pin.json')
    native_fork.verify_release(dev / 'sources/lila', native_pin, release_info)
    native_fork.verify_version(dev / 'sources/lila/conf/version.conf',
                               dev / 'sources/lila/target/universal/stage/lib', native_pin['commit'])
    for repository, field in (('lila-ws', 'upstreamWs'),):
        actual = subprocess.check_output(['git', '-c', f'safe.directory={dev}/sources/{repository}',
            '-C', str(dev / 'sources' / repository), 'rev-parse', 'HEAD'], text=True).strip()
        if actual != release_info.get(field):
            raise SystemExit('Native upstream revision differs from the verified main release: ' + repository)
    for brand_source in ('design/quiet-signal/build.py', 'design/quiet-signal/render.mjs',
            'design/quiet-signal/quiet-signal.css', 'design/quiet-signal/board.svg',
            'design/logo-explorations/final/icon.svg', 'third-party/space-grotesk/OFL.txt'):
        if not (payload / brand_source).is_file():
            raise SystemExit('Release payload is missing Quiet Signal source: ' + brand_source)
    ws_source = load_module('ws_source', payload / 'deployment/lila/ws-source.py')
    ws_source.verify(dev / 'sources/lila-ws', payload / 'lila-ws-bind-address.patch')
    native_fork.verify_mute_archive(payload / 'mute-chess.tar', release_info['gitCommit'], {
        'deploy/public/gateway.mjs': payload / 'gateway.mjs',
        'deploy/public/public-surface.mjs': payload / 'deployment/public/public-surface.mjs',
    })
    analysis_checker = load_module('analysis_assets', payload / 'deployment/public/analysis-assets.py')
    analysis_checker.verify(payload / 'analysis/browser', dev / 'sources/lila/public/nosweat/analysis')
    lesson_checker = load_module('learning_import', payload / 'learning/import.py')
    lesson_checker.verify()
    gif_renderer = load_module('gif_renderer', payload / 'deployment/public/gif-renderer.py')
    gif_artifact = payload / 'gif-renderer'
    gif_receipt = gif_renderer.verify(gif_artifact)
    # Reject parse failures before creating a release or changing the active symlink.
    checker = Path('/opt/nosweatchess/tools/node')
    if not checker.exists():
        checker = Path('/opt/club-maia/node-v24.22.1-linux-x64/bin/node')
    for script in ('gateway.mjs', 'deployment/public/public-surface.mjs', 'lila-adapter/server.mjs', 'lila-adapter/policy.mjs', 'lila-adapter/personality.mjs', 'nosweat/nostr.js'):
        subprocess.run([str(checker), '--check', str(payload / script)], check=True)
    return release_info, native_fork, gif_renderer, gif_artifact, gif_receipt, checker


def assemble(payload, release, expected_main, receipt_name, dev=DEV):
    payload, release = Path(payload).resolve(), Path(release).absolute()
    # Validate the independent identity and receipt before creating any output.
    if not re.fullmatch(r'[0-9a-f]{40}', expected_main):
        raise ValueError('Expected main must be a full independently verified commit')
    if Path(receipt_name).name != receipt_name or not receipt_name.endswith('.json'):
        raise ValueError('Build receipt must be a JSON filename')
    info = json.loads((payload / 'RELEASE.json').read_text())
    raw = (payload / receipt_name).read_bytes()
    if (info.get('gitCommit') != expected_main or
            info.get('buildReceiptSha256') != hashlib.sha256(raw).hexdigest()):
        raise ValueError('Payload main/build receipt differs from the approved build')
    release_info, native_fork, gif_renderer, gif_artifact, gif_receipt, checker = verify_payload(payload, dev)
    release.mkdir()  # Never overwrite a previous candidate or the active release.
    release.chmod(0o755)
    (release / 'gif').mkdir()
    for name in gif_renderer.FILES:
        shutil.copyfile(gif_artifact / name, release / 'gif' / name)
        (release / 'gif' / name).chmod(0o755 if name == 'lila-gif' else 0o644)
    if gif_renderer.verify(release / 'gif') != gif_receipt:
        raise ValueError('Renderer changed during assembly')
    def ignore(directory, names):
        result = {x for x in names if x in {'.git', 'node_modules', '__pycache__', 'target', 'logs', '.bloop', '.bsp', '.metals', '.devenv', 'RUNNING_PID', 'instance.lock'} or x.startswith('._')}
        if Path(directory) == dev / 'sources/lila/conf':
            result.update({'application.conf', 'secrets.conf'})
        if Path(directory) == dev / 'sources/lila':
            result.update({'data', '.sbtopts', '.jvmopts'})
        return result

    shutil.copytree(dev / 'sources/lila', release / 'lila', ignore=ignore, symlinks=True)
    shutil.copytree(dev / 'sources/lila/target/universal/stage/lib', release / 'lila/lib')
    (release / 'lila/conf/version.conf').chmod(0o644)
    shutil.copytree(dev / 'sources/lila-ws/target/universal/stage/lib', release / 'ws/lib')
    shutil.copytree(payload / 'lila-adapter', release / 'lila-adapter')
    shutil.copytree(payload / 'nosweat', release / 'lila/public/nosweat', dirs_exist_ok=True)
    subprocess.run([str(checker), str(payload / 'lila-adapter/stage-catalog.mjs'),
                    str(release / 'lila')], check=True)
    subprocess.run([str(checker), str(payload / 'lila-adapter/stage-catalog.mjs'),
                    '--verify', str(release / 'lila')], check=True)
    shutil.copy(payload / 'gateway.mjs', release / 'gateway.mjs')
    shutil.copy(payload / 'deployment/public/public-surface.mjs', release / 'public-surface.mjs')
    shutil.copy(payload / 'RELEASE.json', release / 'RELEASE.json')
    (release / 'RELEASE.json').chmod(0o644)

    source_dir = release / 'corresponding-source'
    source_dir.mkdir()
    shutil.copy(release / 'gif/lila-gif-upstream.tar', source_dir / 'lila-gif-upstream.tar')
    shutil.copy(release / 'gif/lila-gif-moss.tar', source_dir / 'lila-gif-moss.tar')
    shutil.copy(release / 'gif/BUILD.json', source_dir / 'lila-gif-BUILD.json')
    for repository in ('lila', 'lila-ws'):
        archive_name = 'lila-native.tar' if repository == 'lila' else 'lila-ws-upstream.tar'
        with (source_dir / archive_name).open('wb') as output:
            subprocess.run(['git', '-c', f'safe.directory={dev}/sources/{repository}', '-C', str(dev / 'sources' / repository), 'archive', 'HEAD'], stdout=output, check=True)
    shutil.copyfile(payload / 'mute-chess.tar', source_dir / 'mute-chess.tar')
    for name in ('lila-ws-bind-address.patch', 'BUILD.md', 'THIRD_PARTY.md', 'LICENSE', 'RELEASE.json'):
        shutil.copy(payload / name, source_dir / name)
    shutil.copytree(payload / 'third-party', source_dir / 'third-party')
    for brand_directory in ('quiet-signal', 'logo-explorations/final'):
        shutil.copytree(payload / 'design' / brand_directory, source_dir / 'design' / brand_directory,
            ignore=shutil.ignore_patterns('node_modules', '__pycache__', '.venv*'))
    shutil.copytree(release / 'lila-adapter', source_dir / 'lila-adapter', ignore=shutil.ignore_patterns('node_modules'))
    shutil.copytree(payload / 'deployment', source_dir / 'deployment')
    shutil.copytree(payload / 'analysis', source_dir / 'analysis')
    shutil.copytree(payload / 'puzzles', source_dir / 'puzzles')
    shutil.copytree(payload / 'learning', source_dir / 'learning')
    shutil.copytree(payload / 'docs', source_dir / 'docs')
    shutil.copyfile(payload / receipt_name, source_dir / receipt_name)
    with tarfile.open(release / 'source.tar.gz', 'w:gz') as archive:
        archive.add(source_dir, arcname='mutechess-source')
    (release / 'source.tar.gz').chmod(0o644)

    report = candidate_check(release, expected_main, receipt_name)
    make_readonly(release)
    return report


def make_readonly(release, root_owned=False):
    for path in [release, *release.rglob('*')]:
        if root_owned:
            os.chown(path, 0, 0, follow_symlinks=False)
        if not path.is_symlink():
            path.chmod(0o555 if path.is_dir() or path.stat().st_mode & 0o111 else 0o444)


def prepare_directories(base, data, etc, service_accounts):
    for directory in (base / 'releases', base / 'tools', data, etc):
        directory.mkdir(parents=True, exist_ok=True)
    for name in ('mongo', 'redis'):
        directory = data / name
        directory.mkdir(exist_ok=True)
        directory.chmod(0o700)
        os.chown(directory, service_accounts[name].pw_uid, service_accounts[name].pw_gid)
    for name in ('backups', 'restore-check'):
        directory = data / name
        directory.mkdir(exist_ok=True)
        os.chown(directory, 0, 0)
        directory.chmod(0o700)
    etc.chmod(0o711)
    os.chown(etc, 0, 0)


def initialize_runtime(base, data, source_dir, dev, service_accounts):
    for tool in ('mongodb', 'redis'):
        if not (base / 'tools' / tool).exists():
            shutil.copytree(dev / 'tools' / tool, base / 'tools' / tool, symlinks=True)
    if not (base / 'tools/node').exists():
        shutil.copy('/opt/club-maia/node-v24.22.1-linux-x64/bin/node', base / 'tools/node')
        (base / 'tools/node').chmod(0o755)
    if not (base / 'venv/bin/python').exists():
        subprocess.run(['python3', '-m', 'venv', str(base / 'venv')], check=True)
        subprocess.run([str(base / 'venv/bin/pip'), 'install', 'pip==26.2.0'], check=True)
        subprocess.run([str(base / 'venv/bin/pip'), 'install', '-r', str(source_dir / 'lila-adapter/requirements.txt')], check=True)
    model = data / 'maia3-79m.onnx'
    if not model.exists():
        shutil.copy('/srv/club-maia/models/maia3-79m.onnx', model)
    model.chmod(0o640)
    os.chown(model, 0, service_accounts['adapter'].pw_gid)
    assert hashlib.sha256(model.read_bytes()).hexdigest() == '3454b03ae78baa64a87b345fdb1a457265d912caec531039b074f07eda0d8010'


def configure_host(etc, service_accounts, initialize):
    if not initialize:
        # Upgrade settings are external to the tested package. Do not replace
        # host-specific options, identity/payment credentials or runtime limits
        # with the fresh-install defaults below.
        return
    secret_file = etc / 'secrets.conf'
    if secret_file.exists():
        secret_values = dict(line.split(' = ', 1) for line in secret_file.read_text().splitlines() if line)
        adapter_token = json.loads(secret_values['nosweat.adapterToken'])
    else:
        if not initialize:
            raise ValueError('Existing installation secrets are required; use --initialize only for a new host')
        adapter_token = secrets.token_hex(32)
        secret_values = {key: json.dumps(secrets.token_urlsafe(48)) for key in (
            'play.http.secret.key', 'security.password_reset.secret', 'security.email_confirm.secret',
            'security.email_change.secret', 'security.login_token.secret', 'security.turnstile_cookie.secret', 'storm.secret')}
        secret_values['user.password.bpass.secret'] = json.dumps(base64.b64encode(secrets.token_bytes(32)).decode())
        secret_values['nosweat.adapterToken'] = json.dumps(adapter_token)
        secret_file.write_text(''.join(f'{key} = {value}\n' for key, value in secret_values.items()))
    application = '''include "base"
include "version"
include required(file("/etc/nosweatchess/secrets.conf"))
play.server.dir = "/opt/nosweatchess/current/lila"
play.server.http.address = "127.0.0.1"
play.server.http.port = 29663
mongodb.uri = "mongodb://127.0.0.1:27019/nosweat?appName=nosweatchess"
redis.uri = "redis://127.0.0.1:16380"
game.gifUrl = "http://127.0.0.1:6175"
net.domain = "mutechess.org"
net.prodDomain = "mutechess.org"
net.socket.domains = ["mutechess.org"]
net.base_url = "https://mutechess.org"
net.site.name = "Mute Chess"
net.crawlable = false
net.http.log = false
play.http.session.cookieName = "nosweat_session"
play.http.session.maxAge = 7 days
mailer.primary.mock = true
mailer.secondary.mock = true
nosweat.enabled = true
nosweat.adapterUrl = "http://127.0.0.1:29665"
'''
    (etc / 'application.conf').write_text(application)
    (etc / 'ws.conf').write_text('''include classpath("application.conf")
include required(file("/etc/nosweatchess/secrets.conf"))
http.host = "127.0.0.1"
http.port = 29664
http.ports = [29664]
http.use-nginx-forwarded-ip = true
mongo.uri = "mongodb://127.0.0.1:27019/nosweat?appName=nosweatchess-ws"
redis.uri = "redis://127.0.0.1:16380"
csrf.origin = "https://mutechess.org"
cookie.name = "nosweat_session"
netty.threads = 2
''')
    (etc / 'adapter.env').write_text(f'''ADAPTER_TOKEN={adapter_token}
LILA_ORIGIN=http://127.0.0.1:29663
PUBLIC_ORIGIN=https://mutechess.org
ADAPTER_PORT=29665
MAIA_MODEL=/srv/nosweatchess/maia3-79m.onnx
MAIA_PYTHON=/opt/nosweatchess/venv/bin/python
''')
    (etc / 'redis.conf').write_text('''bind 127.0.0.1
port 16380
protected-mode yes
dir /srv/nosweatchess/redis
appendonly yes
maxmemory 128mb
maxmemory-policy noeviction
''')
    (etc / 'logback.xml').write_text('''<configuration><appender name="STDOUT" class="ch.qos.logback.core.ConsoleAppender"><encoder><pattern>%date %-5level %logger{30} %message%n%xException{20}</pattern></encoder></appender><root level="INFO"><appender-ref ref="STDOUT"/></root></configuration>''')
    for name, role in (('secrets.conf', 'app'), ('application.conf', 'app'), ('ws.conf', 'ws'), ('redis.conf', 'redis')):
        path = etc / name
        path.chmod(0o640)
        os.chown(path, 0, service_accounts[role].pw_gid)
    (etc / 'logback.xml').chmod(0o644)
    os.chown(etc / 'logback.xml', 0, 0)
    for name in ('adapter.env', 'backup.key'):
        path = etc / name
        if path.exists():
            os.chown(path, 0, 0)
            path.chmod(0o600)


def switch_and_isolate(base, etc, release, source_dir, release_info, isolation):
    current = base / 'current'
    if current.exists() and not current.is_symlink():
        raise RuntimeError('Refusing to replace an unknown current directory')
    replacement = base / 'current.new'
    replacement.symlink_to(release)
    replacement.replace(current)

    # Keep account/filesystem/network policy in the same reviewed operations module.
    subprocess.run(['python3', '-B', str(source_dir / 'deployment/public/service-isolation.py')], check=True)
    isolation_info = etc / 'ISOLATION.json'
    isolation_info.write_text(json.dumps({'operations_commit': release_info['gitCommit'], 'application_revision': release_info['gitCommit']}, indent=2) + '\n')
    os.chown(isolation_info, 0, 0)
    isolation_info.chmod(0o600)
    subprocess.run(['nft', '-c', '-f', '/etc/nosweatchess/isolation.nft'], check=True)
    subprocess.run(['systemd-analyze', 'verify', *[
        '/etc/systemd/system/nosweatchess-' + role + '.service'
        for role in ('isolation', *isolation.ROLES)
    ]], check=True)
    subprocess.run(['systemctl', 'daemon-reload'], check=True)
    isolation.activate_policy()


def initial_puzzle_archive(source_dir):
    puzzle_archive = Path(os.environ.get('MUTE_PUZZLE_ARCHIVE', '')).resolve()
    puzzle_checker = load_module('puzzle_import', source_dir / 'puzzles/import.py')
    puzzle_checker.verify_archive(puzzle_archive, json.loads((source_dir / 'puzzles/full-catalog.json').read_text()))
    return puzzle_archive


def initialize_data(base, source_dir, dev, puzzle_archive):
    # Initial database imports remain explicit; ordinary upgrades do not seed data.
    subprocess.run(['systemctl', 'enable', '--now', 'nosweatchess-mongo', 'nosweatchess-redis'], check=True)
    # Seed only missing catalog puzzles after the isolated database is ready.
    for attempt in range(30):
        probe = subprocess.run([str(base / 'tools/node'), str(dev / 'tools/mongosh/node_modules/mongosh/bin/mongosh.js'), 'mongodb://127.0.0.1:27019/nosweat', '--quiet', '--eval', 'db.runCommand({ping:1}).ok'], capture_output=True)
        if probe.returncode == 0: break
        import time
        time.sleep(1)
    else: raise RuntimeError('Puzzle database did not become ready')
    env = {**os.environ, 'PATH': str(base / 'tools') + os.pathsep + os.environ.get('PATH', '')}
    subprocess.run(['python3', '-B', str(source_dir / 'puzzles/import.py'), 'mongodb://127.0.0.1:27019/nosweat',
        '--archive', str(puzzle_archive), '--work-dir', str(puzzle_archive.parent),
        '--chessops', str(dev / 'sources/lila/node_modules/.pnpm/chessops@0.15.1/node_modules/chessops'),
        '--mongosh', str(dev / 'tools/mongosh/node_modules/mongosh/bin/mongosh.js')], env=env, check=True)
    subprocess.run(['python3', '-B', str(source_dir / 'learning/import.py'), 'mongodb://127.0.0.1:27019/nosweat', '--mongosh', str(dev / 'tools/mongosh/node_modules/mongosh/bin/mongosh.js')], env=env, check=True)
    puzzle_cron = Path('/etc/cron.d/mutechess-puzzle-paths')
    shutil.copyfile(source_dir / 'puzzles/refresh.cron', puzzle_cron)
    os.chown(puzzle_cron, 0, 0)
    puzzle_cron.chmod(0o644)


def require_stopped():
    for role in ('gateway', 'app', 'ws', 'adapter', 'mongo', 'redis', 'gif'):
        if subprocess.run(['systemctl', 'is-active', '--quiet', 'nosweatchess-' + role]).returncode == 0:
            raise ValueError('Stop the public stack in a checked maintenance window before activation')


def unpack_candidate(archive, expected_sha256, destination):
    if not re.fullmatch(r'[0-9a-f]{64}', expected_sha256):
        raise ValueError('Use the archive SHA256 approved after staging')
    # Hash and extract the same open file, never a later replacement path.
    with Path(archive).open('rb') as raw:
        if hashlib.file_digest(raw, 'sha256').hexdigest() != expected_sha256:
            raise ValueError('Release archive differs from the staging-approved SHA256')
        raw.seek(0)
        with tarfile.open(fileobj=raw, mode='r:gz') as package:
            package.extractall(destination, filter='data')


def activate(archive, expected_sha256, expected_main, receipt_name, initialize=False):
    if os.geteuid() != 0:
        raise ValueError('Run activation as root')
    with open('/run/lock/nosweatchess-maintenance.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return activate_locked(archive, expected_sha256, expected_main, receipt_name, initialize)


def activate_locked(archive, expected_sha256, expected_main, receipt_name, initialize=False):
    # Validate the tested package before any configuration, account or service writes.
    with tempfile.TemporaryDirectory(prefix='mute-activate-') as scratch:
        unpacked = Path(scratch) / 'release'
        unpacked.mkdir()
        unpack_candidate(archive, expected_sha256, unpacked)
        report = candidate_check(unpacked, expected_main, receipt_name)
        source_dir = unpacked / 'corresponding-source'
        renderer = load_module('gif_renderer', source_dir / 'deployment/public/gif-renderer.py')
        renderer.verify(unpacked / 'gif')
        puzzle_archive = initial_puzzle_archive(source_dir) if initialize else None
        require_stopped()
        base, data, etc = BASE, DATA, ETC
        release = base / 'releases' / ('main-' + expected_main[:12] + '-' + expected_sha256[:8])
        if release.exists() or release.is_symlink():
            raise ValueError('This immutable release already exists; inspect it before reusing it')
        if not initialize:
            for path in (*[etc / name for name in ('secrets.conf', 'application.conf', 'ws.conf', 'adapter.env', 'redis.conf', 'logback.xml')],
                         base / 'tools/node', base / 'tools/mongodb/bin/mongod',
                         base / 'tools/redis/usr/bin/redis-server', base / 'venv/bin/python', data / 'maia3-79m.onnx'):
                if not path.is_file():
                    raise ValueError('Existing host runtime/settings missing: ' + str(path))
        isolation = load_module('service_isolation', source_dir / 'deployment/public/service-isolation.py')
        service_accounts = isolation.accounts()
        prepare_directories(base, data, etc, service_accounts)
        # Only copy the extracted archive, never native build outputs or UI sources.
        shutil.copytree(unpacked, release, symlinks=True)
        make_readonly(release, root_owned=True)
        source_dir = release / 'corresponding-source'
        if candidate_check(release, expected_main, receipt_name) != report:
            raise ValueError('Candidate changed during installation')
        if initialize:
            initialize_runtime(base, data, source_dir, DEV, service_accounts)
        old_umask = os.umask(0o077)
        try:
            configure_host(etc, service_accounts, initialize)
        finally:
            os.umask(old_umask)
        release_info = json.loads((release / 'RELEASE.json').read_text())
        switch_and_isolate(base, etc, release, source_dir, release_info, isolation)
        if initialize:
            initialize_data(base, source_dir, DEV, puzzle_archive)
        return {'release': str(release), 'archiveSha256': expected_sha256,
                'candidate': report, 'application_exposed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    assembly = modes.add_parser('assemble', help='Write a candidate only; no host/service changes')
    assembly.add_argument('payload', type=Path)
    assembly.add_argument('output', type=Path)
    activation = modes.add_parser('activate', help='Activate the staging-approved archive in maintenance')
    activation.add_argument('archive', type=Path)
    activation.add_argument('--sha256', required=True)
    activation.add_argument('--initialize', action='store_true', help='First installation only: provision runtimes and seed data')
    for mode in (assembly, activation):
        mode.add_argument('--expected-main', required=True)
        mode.add_argument('--build-receipt', required=True)
    args = parser.parse_args()
    result = (assemble(args.payload, args.output, args.expected_main, args.build_receipt)
              if args.mode == 'assemble' else
              activate(args.archive, args.sha256, args.expected_main, args.build_receipt, args.initialize))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
