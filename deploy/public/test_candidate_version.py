import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("candidate", Path(__file__).with_name("verify-candidate.py"))
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)


class CandidateVersionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.main = "a" * 40
        self.pin = {"repository": "https://github.com/Dash1971/lila", "commit": "b" * 40,
                    "upstreamBase": "c" * 40}
        self.version = 'app.version.commit = "' + self.pin["commit"] + '"\napp.version.date = "2026-12-08T00:00:00Z"'
        self.release = {"branch": "main", "sourceVerified": True, "gitCommit": self.main,
                        "compiledBackendMain": self.main, "nativeCommit": self.pin["commit"],
                        "upstreamLila": self.pin["upstreamBase"], "nativeTree": "d" * 40}
        self.receipt = {"main": self.main, "nativeCommit": self.pin["commit"],
                        "nativeTree": "d" * 40, "nativePinnedSourceVerified": True,
                        "embeddedApplicationVersion": self.version}
        self.write("corresponding-source/deployment/lila/native-pin.json", json.dumps(self.pin))
        self.write("lila/conf/version.conf", self.version)
        self.write("ws/lib/.fixture", "")
        self.write("lila-adapter/server.mjs", "// fixture")
        self.jar(self.version)
        self.save()

    def write(self, name, text):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def jar(self, version):
        lib = self.root / "lila/lib"
        lib.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(lib / "org.lichess.lila-4.0.jar", "w") as z:
            if version is not None:
                z.writestr("version.conf", version)

    def save(self):
        raw = json.dumps(self.receipt)
        self.release["buildReceiptSha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.write("corresponding-source/BUILD.json", raw)
        self.write("RELEASE.json", json.dumps(self.release))

    def verify(self):
        return candidate.verify(self.root, self.main, "BUILD.json", self.pin)

    def test_correct_candidate_is_read_only_and_report_is_path_independent(self):
        def snapshot():
            return {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        report = self.verify()
        self.assertTrue(report["passed"])
        self.assertEqual(snapshot(), before)
        with tempfile.TemporaryDirectory() as other:
            import shutil
            staged = Path(other) / "staged"
            shutil.copytree(self.root, staged)
            self.assertEqual(candidate.verify(staged, self.main, "BUILD.json", self.pin), report)

    def test_original_incident_stale_file_receipt_and_jar_are_rejected(self):
        old = self.version.replace("b" * 40, "e" * 40)
        self.write("lila/conf/version.conf", old)
        self.receipt["embeddedApplicationVersion"] = old
        self.jar(old)
        self.save()
        with self.assertRaisesRegex(ValueError, "version file differs"):
            self.verify()

    def test_refreshed_file_cannot_hide_stale_or_missing_jar_resource(self):
        for version in [self.version.replace("b" * 40, "e" * 40), None]:
            with self.subTest(version=version):
                self.jar(version)
                with self.assertRaises(ValueError):
                    self.verify()

    def test_release_receipt_and_expected_identity_cannot_disagree(self):
        for field, value in [("gitCommit", "f" * 40), ("compiledBackendMain", "f" * 40),
                             ("branch", "feature"), ("sourceVerified", False),
                             ("nativeCommit", "e" * 40), ("nativeTree", "e" * 40)]:
            original = copy.deepcopy(self.release)
            self.release[field] = value
            self.save()
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.verify()
            self.release = original
        self.save()
        self.write("corresponding-source/BUILD.json", "{}")
        with self.assertRaisesRegex(ValueError, "receipt identity differs"):
            self.verify()

    def test_receipt_cannot_hide_version_or_pin_mismatch(self):
        self.receipt["embeddedApplicationVersion"] = self.version.replace("b" * 40, "e" * 40)
        self.save()
        with self.assertRaisesRegex(ValueError, "receipt version differs"):
            self.verify()
        self.write("corresponding-source/deployment/lila/native-pin.json", json.dumps(dict(self.pin, commit="e" * 40)))
        with self.assertRaisesRegex(ValueError, "reviewed pin"):
            self.verify()

    def test_receipt_path_escape_and_short_expected_revision_are_rejected(self):
        for name in ["../BUILD.json", "/tmp/BUILD.json"]:
            with self.assertRaises(ValueError):
                candidate.verify(self.root, self.main, name, self.pin)
        with self.assertRaises(ValueError):
            candidate.verify(self.root, "main", "BUILD.json", self.pin)

    def test_changed_jar_with_the_same_version_changes_the_staging_report(self):
        before = self.verify()
        with zipfile.ZipFile(self.root / "lila/lib/org.lichess.lila-4.0.jar", "a") as z:
            z.writestr("changed-payload", "different package")
        after = self.verify()
        self.assertNotEqual(after["mainJarSha256"], before["mainJarSha256"])


if __name__ == "__main__":
    unittest.main()
