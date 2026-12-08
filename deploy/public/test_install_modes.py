"""Small filesystem fixtures; no root operations, network or real services."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import test_candidate_version as fixtures

spec = importlib.util.spec_from_file_location('installer', Path(__file__).with_name('install.py'))
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallModesTests(unittest.TestCase):
    write = fixtures.CandidateVersionTests.write
    jar = fixtures.CandidateVersionTests.jar
    save = fixtures.CandidateVersionTests.save

    def setUp(self):
        fixtures.CandidateVersionTests.setUp(self)
        self.root = self.root.resolve()
        self.candidate = self.root
        self.host = self.root / 'host'
        self.base, self.data, self.etc = [self.host / n for n in ('opt', 'data', 'etc')]
        for path in (self.etc / 'secrets.conf', self.base / 'tools/node',
                     self.base / 'tools/mongodb/bin/mongod', self.base / 'tools/redis/usr/bin/redis-server',
                     self.base / 'venv/bin/python', self.data / 'maia3-79m.onnx'):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('nosweat.adapterToken = "unchanged-secret"\n' if path.name == 'secrets.conf' else 'fixture')
        self.base.mkdir(exist_ok=True)
        self.old = self.base / 'old-release'
        self.old.mkdir()
        (self.base / 'current').symlink_to(self.old)
        # More than the JAR: activation must retain every tested asset/source byte.
        self.write('lila/public/site.css', 'tested css')
        self.write('gateway.mjs', '// tested gateway')
        self.write('gif/lila-gif', 'fixture renderer')
        self.isolation = SimpleNamespace(ROLES=('gateway', 'app', 'ws', 'adapter', 'mongo', 'redis', 'gif'),
                                         accounts=lambda: self.accounts, activate_policy=lambda: None)
        self.accounts = {n: SimpleNamespace(pw_uid=501, pw_gid=501) for n in self.isolation.ROLES}
        for name, text in [('application.conf', 'custom app settings'), ('ws.conf', 'http.ports = [29664]'),
                           ('adapter.env', 'CUSTOM_PAYMENT_SECRET=preserve\nLILA_ORIGIN=http://127.0.0.1:29663\n'),
                           ('redis.conf', 'custom memory limits'), ('logback.xml', 'custom logging')]:
            (self.etc / name).write_text(text)
        self.renderer = SimpleNamespace(verify=lambda p: {'fixture': True})
        self.calls = []
        self.active = None
        self.addCleanup(self.restore_permissions)
        self.start_patch(installer, 'BASE', self.base)
        self.start_patch(installer, 'DATA', self.data)
        self.start_patch(installer, 'ETC', self.etc)
        self.start_patch(installer, 'candidate_check', lambda p, m, r: fixtures.candidate.verify(p, m, r, self.pin))
        self.start_patch(installer, 'load_module', lambda name, path: self.renderer if name == 'gif_renderer' else self.isolation)
        self.start_patch(installer.os, 'chown', lambda *args, **kw: None)
        self.start_patch(installer.subprocess, 'run', self.run_command)

    def start_patch(self, obj, name, replacement):
        p = patch.object(obj, name, replacement)
        p.start()
        self.addCleanup(p.stop)

    def restore_permissions(self):
        for p in self.root.rglob('*'):
            if p.is_dir() and not p.is_symlink():
                p.chmod(0o755)

    def run_command(self, args, **kw):
        self.calls.append([str(x) for x in args])
        if 'stdout' in kw:
            kw['stdout'].write(b'fixture source archive')
        active = args[:3] == ['systemctl', 'is-active', '--quiet'] and args[3] == self.active
        return SimpleNamespace(returncode=0 if active else (3 if args[:2] == ['systemctl', 'is-active'] else 0))

    def seal(self):
        archive = self.root / 'tested.tar.gz'
        names = ('RELEASE.json', 'corresponding-source', 'lila', 'ws', 'lila-adapter', 'gif', 'gateway.mjs')
        with tarfile.open(archive, 'w:gz') as package:
            for name in names:
                package.add(self.candidate / name, arcname=name)
        return archive, hashlib.sha256(archive.read_bytes()).hexdigest()

    def activate(self, archive=None, digest=None):
        if archive is None:
            archive, digest = self.seal()
        return installer.activate_locked(archive, digest, self.main, 'BUILD.json')

    def snapshot(self, root):
        return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}

    def test_activate_uses_only_tested_archive_without_build_tree_and_preserves_secrets(self):
        archive, digest = self.seal()
        before = archive.read_bytes()
        settings = self.snapshot(self.etc)
        with tempfile.TemporaryDirectory() as extracted:
            installer.unpack_candidate(archive, digest, extracted)
            tested = self.snapshot(Path(extracted))
        # Build source/payload are deliberately unavailable during activation.
        with patch.object(installer, 'DEV', self.root / 'does-not-exist'), \
             patch.object(installer, 'initialize_runtime', side_effect=AssertionError('upgrade provisions runtime')), \
             patch.object(installer, 'initialize_data', side_effect=AssertionError('upgrade seeds database')):
            result = self.activate(archive, digest)
        installed = Path(result['release'])
        self.assertEqual(self.snapshot(installed), tested)
        self.assertEqual(archive.read_bytes(), before)
        self.assertEqual((self.base / 'current').resolve(), installed)
        self.assertEqual((self.etc / 'secrets.conf').read_text(), 'nosweat.adapterToken = "unchanged-secret"\n')
        self.assertEqual({k: v for k, v in self.snapshot(self.etc).items() if k != 'ISOLATION.json'}, settings)
        self.assertIn('http.ports = [29664]', (self.etc / 'ws.conf').read_text())
        self.assertNotIn('\n    LILA_ORIGIN', (self.etc / 'adapter.env').read_text())
        self.assertFalse((installed / 'lila/lib/org.lichess.lila-4.0.jar').stat().st_mode & 0o222)
        self.assertTrue(any(c[:2] == ['nft', '-c'] for c in self.calls))
        self.assertFalse(any(c[0] in ('git', 'npm', 'pnpm') or 'stage-catalog.mjs' in ' '.join(c) for c in self.calls))
        self.assertTrue(any(c[:2] == ['python3', '-B'] for c in self.calls))

    def test_initial_configuration_retains_templates_and_existing_secret(self):
        installer.configure_host(self.etc, self.accounts, True)
        self.assertEqual((self.etc / 'secrets.conf').read_text(), 'nosweat.adapterToken = "unchanged-secret"\n')
        self.assertIn('http.port = 29664\nhttp.ports = [29664]', (self.etc / 'ws.conf').read_text())
        self.assertIn('\nLILA_ORIGIN=http://127.0.0.1:29663\n', (self.etc / 'adapter.env').read_text())

    def test_every_running_public_role_blocks_activation_without_host_writes(self):
        archive, digest = self.seal()
        before = self.snapshot(self.host)
        for role in self.isolation.ROLES:
            with self.subTest(role=role):
                self.active = 'nosweatchess-' + role
                with self.assertRaisesRegex(ValueError, 'Stop the public stack'):
                    self.activate(archive, digest)
                self.assertEqual(self.snapshot(self.host), before)
                self.assertEqual((self.base / 'current').resolve(), self.old)

    def test_wrong_archive_digest_and_stale_version_never_reach_host_changes(self):
        archive, digest = self.seal()
        with patch.object(installer, 'require_stopped', side_effect=AssertionError('host touched')):
            with self.assertRaisesRegex(ValueError, 'staging-approved SHA256'):
                self.activate(archive, '0' * 64)
            self.jar(self.version.replace('b' * 40, 'e' * 40))
            archive, digest = self.seal()
            with self.assertRaisesRegex(ValueError, 'JAR version differs'):
                self.activate(archive, digest)

    def test_missing_host_runtime_or_existing_release_does_not_change_current(self):
        (self.base / 'tools/node').unlink()
        with self.assertRaisesRegex(ValueError, 'runtime/settings missing'):
            self.activate()
        self.assertEqual((self.base / 'current').resolve(), self.old)
        (self.base / 'tools/node').write_text('fixture')
        archive, digest = self.seal()
        result = self.activate(archive, digest)
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.activate(archive, digest)
        self.assertEqual((self.base / 'current').resolve(), Path(result['release']))

    def test_archive_cannot_escape_release_directory(self):
        archive = self.root / 'unsafe.tar.gz'
        for kind in ('path', 'symlink'):
            with self.subTest(kind=kind):
                with tarfile.open(archive, 'w:gz') as t:
                    member = tarfile.TarInfo('../escaped' if kind == 'path' else 'escape')
                    if kind == 'symlink':
                        member.type, member.linkname = tarfile.SYMTYPE, '/etc/passwd'
                    t.addfile(member, io.BytesIO(b''))
                with self.assertRaises(tarfile.FilterError):
                    installer.unpack_candidate(archive, hashlib.sha256(archive.read_bytes()).hexdigest(), self.root / 'unpack')
        self.assertFalse((self.root.parent / 'escaped').exists())

    def test_assembly_needs_no_root_and_changes_only_new_output(self):
        payload, dev, output = [self.root / p for p in ('payload', 'dev', 'output')]
        payload.mkdir()
        for name in ('lila-adapter', 'third-party', 'deployment', 'analysis', 'puzzles', 'learning', 'docs',
                     'design/quiet-signal', 'design/logo-explorations/final', 'nosweat', 'gif-renderer'):
            (payload / name).mkdir(parents=True)
        for name in ('RELEASE.json',):
            shutil.copy(self.root / name, payload / name)
        shutil.copy(self.root / 'corresponding-source/BUILD.json', payload / 'BUILD.json')
        shutil.copytree(self.root / 'corresponding-source/deployment', payload / 'deployment', dirs_exist_ok=True)
        for name in ('gateway.mjs', 'mute-chess.tar', 'lila-ws-bind-address.patch', 'BUILD.md', 'THIRD_PARTY.md', 'LICENSE'):
            (payload / name).write_text('fixture payload')
        (payload / 'deployment/public').mkdir()
        (payload / 'deployment/public/public-surface.mjs').write_text('// fixture')
        for name in ('lila-gif', 'lila-gif-upstream.tar', 'lila-gif-moss.tar', 'BUILD.json'):
            (payload / 'gif-renderer' / name).write_text('fixture gif')
        shutil.copytree(self.root / 'lila', dev / 'sources/lila')
        shutil.copytree(self.root / 'lila/lib', dev / 'sources/lila/target/universal/stage/lib')
        shutil.rmtree(dev / 'sources/lila/lib')
        shutil.copytree(self.root / 'ws/lib', dev / 'sources/lila-ws/target/universal/stage/lib')
        (dev / 'sources/lila/conf/application.conf').write_text('PRIVATE settings')
        (dev / 'sources/lila/conf/secrets.conf').write_text('PRIVATE secret')
        renderer = SimpleNamespace(FILES=('lila-gif', 'lila-gif-upstream.tar', 'lila-gif-moss.tar', 'BUILD.json'), verify=lambda p: {})
        before = self.snapshot(self.host)
        with patch.object(installer.os, 'geteuid', return_value=501), \
             patch.object(installer.os, 'chown', side_effect=AssertionError('assembly chown')), \
             patch.object(installer, 'verify_payload', return_value=(self.release, None, renderer, payload / 'gif-renderer', {}, Path('/fixture/node'))):
            result = installer.assemble(payload, output, self.main, 'BUILD.json', dev)
        self.assertTrue(result['passed'])
        self.assertEqual(self.snapshot(self.host), before)
        self.assertEqual((self.base / 'current').resolve(), self.old)
        self.assertFalse((output / 'lila/conf/application.conf').exists())
        self.assertFalse((output / 'lila/conf/secrets.conf').exists())
        self.assertEqual((output / 'corresponding-source/BUILD.json').read_bytes(), (payload / 'BUILD.json').read_bytes())
        self.assertFalse(any(c[0] in ('systemctl', 'nft', 'useradd') for c in self.calls))
        self.assertTrue((output / 'source.tar.gz').is_file())
        self.assertFalse(output.stat().st_mode & 0o222)
        self.assertFalse((output / 'lila/lib/org.lichess.lila-4.0.jar').stat().st_mode & 0o222)
        with self.assertRaises(FileExistsError):
            with patch.object(installer, 'verify_payload', return_value=(self.release, None, renderer, payload / 'gif-renderer', {}, Path('/fixture/node'))):
                installer.assemble(payload, output, self.main, 'BUILD.json', dev)

    def test_activation_requires_root_before_acquiring_maintenance_lock(self):
        with patch.object(installer.os, 'geteuid', return_value=501):
            with self.assertRaisesRegex(ValueError, 'as root'):
                installer.activate(Path('/absent'), '0' * 64, self.main, 'BUILD.json')


if __name__ == '__main__':
    unittest.main()
