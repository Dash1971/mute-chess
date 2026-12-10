#!/usr/bin/env python3
"""Read-only packaged-version gate: run before staging and before pausing games."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

spec = importlib.util.spec_from_file_location("native_fork", Path(__file__).parents[1] / "lila/native-fork.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)


def verify(root, expected_main, receipt_name, pin):
    root = Path(root)
    if not re.fullmatch(r"[0-9a-f]{40}", expected_main):
        raise ValueError("Expected main must be the independently verified full commit")
    if Path(receipt_name).name != receipt_name or not receipt_name.endswith(".json"):
        raise ValueError("Build receipt must be a JSON filename inside corresponding-source")
    release = json.loads((root / "RELEASE.json").read_text())
    source = root / "corresponding-source"
    receipt_raw = (source / receipt_name).read_bytes()
    receipt = json.loads(receipt_raw)
    digest = hashlib.sha256(receipt_raw).hexdigest()
    if (release.get("branch") != "main" or release.get("sourceVerified") is not True
            or release.get("gitCommit") != expected_main or release.get("compiledBackendMain") != expected_main
            or receipt.get("main") != expected_main or release.get("buildReceiptSha256") != digest):
        raise ValueError("Candidate release/main/build receipt identity differs")
    if (release.get("nativeCommit") != pin["commit"] or receipt.get("nativeCommit") != pin["commit"]
            or release.get("upstreamLila") != pin["upstreamBase"]
            or receipt.get("nativePinnedSourceVerified") is not True
            or not re.fullmatch(r"[0-9a-f]{40}", release.get("nativeTree", ""))
            or receipt.get("nativeTree") != release["nativeTree"]
            or native.read_pin(source / "deployment/lila/native-pin.json") != pin):
        raise ValueError("Candidate native identity differs from the reviewed pin")
    version = (root / "lila/conf/version.conf").read_text()
    if receipt.get("embeddedApplicationVersion") != version:
        raise ValueError("Candidate receipt version differs from the packaged version file")
    result = native.verify_version(root / "lila/conf/version.conf", root / "lila/lib", pin["commit"])
    return {"passed": True, "kind": "candidate-version-check", "main": expected_main,
            "nativeCommit": pin["commit"], "nativeTree": release["nativeTree"],
            "buildReceipt": receipt_name, "buildReceiptSha256": digest, **result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--expected-main", required=True)
    parser.add_argument("--build-receipt", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.candidate, args.expected_main, args.build_receipt, native.read_pin()), sort_keys=True))
