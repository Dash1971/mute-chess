"""Exercise argument selection with fake systemd commands; never start services."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import unittest

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("fixtures", HERE / "test_candidate_version.py")
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)


class CandidateLauncherTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.CandidateVersionTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        f = self.fixture
        f.pin = fixtures.candidate.native.read_pin()
        f.version = 'app.version.commit = "' + f.pin["commit"] + '"\n'
        f.release.update(nativeCommit=f.pin["commit"], upstreamLila=f.pin["upstreamBase"])
        f.receipt.update(nativeCommit=f.pin["commit"], embeddedApplicationVersion=f.version)
        f.write("corresponding-source/deployment/lila/native-pin.json", json.dumps(f.pin))
        f.write("lila/conf/version.conf", f.version)
        f.jar(f.version)
        f.save()
        self.private = f.root / "private-settings"
        for name in ["config/application.conf", "sources/lila/conf/application.conf",
                     "sources/lila/target/universal/stage/lib/.fixture",
                     "sources/lila-ws/target/universal/stage/lib/.fixture", "lila-adapter/server.mjs"]:
            p = self.private / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("fixture")
        self.log = f.root / "calls.jsonl"
        bin_dir = f.root / "fake-bin"
        bin_dir.mkdir()
        stub = '''#!/usr/bin/env python3
import json,os,pathlib,sys
name=pathlib.Path(sys.argv[0]).name
with open(os.environ['TEST_CALL_LOG'],'a') as f:f.write(json.dumps([name]+sys.argv[1:])+'\\n')
if name=='systemctl':
 unit=sys.argv[-1]
 if unit=='mute-staging-midnight.timer':sys.exit(0 if os.environ.get('TEST_TIMER','yes')=='yes' else 1)
 sys.exit(0 if unit==os.environ.get('TEST_ACTIVE') else 3)
'''
        for name in ["systemctl", "systemd-run"]:
            p = bin_dir / name
            p.write_text(stub)
            p.chmod(0o755)
        self.env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"], TEST_CALL_LOG=str(self.log))

    def run_launcher(self, name, package=True):
        args = ["bash", str(HERE.parent / "lila" / name), str(self.private)]
        if name == "start-private.sh":
            args.append("app")
        if package:
            args += [str(self.fixture.root), self.fixture.main, "BUILD.json"]
        p = subprocess.run(args, env=self.env, text=True, capture_output=True)
        calls = [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []
        return p, calls

    def test_candidate_uses_packaged_jars_assets_and_external_private_settings(self):
        p, calls = self.run_launcher("start-private.sh")
        self.assertEqual(p.returncode, 0, p.stderr)
        starts = [c for c in calls if c[0] == "systemd-run"]
        app = next(c for c in starts if "--unit" in c and c[c.index("--unit") + 1] == "nosweat-lila-app")
        ws = next(c for c in starts if "nosweat-lila-ws" in c)
        self.assertEqual(app[-1], str(self.fixture.root / "lila"))
        self.assertIn(str(self.fixture.root / "lila/lib/*"), app)
        self.assertIn(str(self.fixture.root / "ws/lib/*"), ws)
        self.assertIn("-Dconfig.file=" + str(self.private / "config/application.conf"), app)
        self.assertIn("--property=WorkingDirectory=" + str(self.private / "sources/lila"), app)
        self.assertIn("-Dplay.mode=prod", app)
        self.assertIn("-Dnosweat.activity.enabled=false", app)

    def test_candidate_adapter_uses_packaged_code_and_private_environment(self):
        p, calls = self.run_launcher("start-adapter.sh")
        self.assertEqual(p.returncode, 0, p.stderr)
        start = next(c for c in calls if c[0] == "systemd-run")
        self.assertEqual(start[-1], str(self.fixture.root / "lila-adapter/server.mjs"))
        self.assertIn("--property=EnvironmentFile=" + str(self.private / "config/adapter.env"), start)

    def test_stale_jar_cannot_start_any_private_service(self):
        self.fixture.jar('app.version.commit = "' + "e" * 40 + '"\n')
        for name in ["start-private.sh", "start-adapter.sh"]:
            p, calls = self.run_launcher(name)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(any(c[0] == "systemd-run" for c in calls))

    def test_cutoff_and_existing_processes_fail_closed(self):
        for env in [{"TEST_TIMER": "no"}, {"TEST_ACTIVE": "nosweat-lila-app"}]:
            self.env.update(env)
            p, calls = self.run_launcher("start-private.sh")
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(any(c[0] == "systemd-run" for c in calls))
            self.env.pop("TEST_TIMER", None)
            self.env.pop("TEST_ACTIVE", None)

    def test_external_version_file_cannot_override_packaged_metadata(self):
        (self.private / "config/version.conf").write_text("stale override")
        p, calls = self.run_launcher("start-private.sh")
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(any(c[0] == "systemd-run" for c in calls))

    def test_default_development_launcher_keeps_existing_paths_and_mode(self):
        p, calls = self.run_launcher("start-private.sh", package=False)
        self.assertEqual(p.returncode, 0, p.stderr)
        app = next(c for c in calls if c[0] == "systemd-run" and "nosweat-lila-app" in c)
        self.assertIn("-Dplay.mode=dev", app)
        self.assertEqual(app[-1], str(self.private / "sources/lila"))
        self.assertIn(str(self.private / "sources/lila/target/universal/stage/lib/*"), app)


if __name__ == "__main__":
    unittest.main()
