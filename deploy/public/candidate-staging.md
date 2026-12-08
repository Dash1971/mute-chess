# Candidate version checks and exact-package staging

This check/launcher path is pending rollout. It implements the bounded follow-up
to the [December 8 incident](../../docs/records/release-2026-12-08.md); no completed
staging run is claimed here. Use the existing private staging services and the
existing public release procedure. No new deployment framework, service, timer,
credential or automatic production approval is introduced.

## Build and check before maintenance

Build once from verified merged main and its native pin. The normal
`deploy/lila/build.sh ROOT lila` refreshes the ignored version input from the
verified Git commit before staging and verifies the staged main JAR afterward.
For an existing custom clean-build/test command, retain its tests and surround
the native staging step with these same actions:

```sh
python3 deploy/lila/native-fork.py prepare-version "$BUILD_ROOT/sources/lila"
# Run the existing clean build, tests and stage command.
python3 deploy/lila/native-fork.py verify-version "$BUILD_ROOT/sources/lila"
```

Assemble the complete release using the existing packaging procedure, with its
real build receipt and corresponding source. Before writing a candidate-ready
record, run this **read-only** check from the reviewed Mute checkout:

```sh
RELEASE_MAIN=$(python3 deploy/public/verify-main.py)
python3 deploy/public/verify-candidate.py "$CANDIDATE" \
  --expected-main "$RELEASE_MAIN" --build-receipt "$BUILD_RECEIPT" \
  > "$EVIDENCE/candidate-version.json"
```

Use absolute task-owned paths for the candidate and evidence directories, with
evidence outside the candidate. `BUILD_RECEIPT` is the existing receipt's JSON
filename, not a newly invented receipt. This gate compares the independently
verified main/native pin, release fields, receipt hash/identity, version file,
and the actual main JAR's `version.conf`. A clean Git tree, green CI or a receipt
containing an embedded-version field is not a substitute. A failure leaves
production and admissions untouched; correct/repackage before continuing.

The gate checks packaged version identity, not every security/runtime property.
All existing source, dependency, authorization, backup and live security checks
remain required. The installer also checks the staged native version, but its
maintenance-only invocation is too late to replace this pre-pause gate.

## Seal and test the same package

Create one archive of the assembled release, excluding external settings, data,
secrets and evidence. Keep both archive and extracted candidates read-only during
testing. Using the existing archive/copy tools:

```sh
COPYFILE_DISABLE=1 tar -czf "$RELEASE_ARCHIVE" -C "$CANDIDATE" .
sha256sum "$RELEASE_ARCHIVE" > "$EVIDENCE/release-archive.sha256"
```

Transfer that archive and its recorded digest to the existing private staging
host. Check its SHA256 against the build-host value before extracting it into a
new empty candidate directory. Retain the archive unchanged. Check architecture
and installed runtime compatibility first; do not rebuild on staging and call
it the same artifact.

Use the staging host's existing private database, Redis, Nostr identity, model,
runtime tools and settings. Never copy production configuration, keys, cookies,
database contents or backups. Place the private app settings outside the package
at `STAGING_ROOT/config/application.conf`; its secrets and data references must
remain private. Do not put `version.conf` beside that configuration or override
`app.version.commit`: the embedded candidate resource must supply it. The
launcher overrides the app/public-asset root to the package directory.
The existing private working directory and logging configuration remain outside
the package, so the native logger's `application.home` does not create logs in it.

Keep the existing midnight cutoff enabled and active; its existing user timer
must stop the five private staging services at the next midnight in Asia/Tokyo.
An extension past midnight requires explicit owner approval. The candidate path
refuses startup without the enabled/active cutoff or if an app, WebSocket or
adapter service is already running. Stop only those existing **private user**
services before switching candidates; never stop public system services.

```sh
python3 deploy/public/verify-candidate.py "$STAGED_CANDIDATE" \
  --expected-main "$RELEASE_MAIN" --build-receipt "$BUILD_RECEIPT" \
  > "$EVIDENCE/staging-version.json"
cmp "$EVIDENCE/candidate-version.json" "$EVIDENCE/staging-version.json"
bash deploy/lila/start-private.sh "$STAGING_ROOT" app \
  "$STAGED_CANDIDATE" "$RELEASE_MAIN" "$BUILD_RECEIPT"
# Wait for native initialization to finish using the existing private checks.
bash deploy/lila/start-adapter.sh "$STAGING_ROOT" \
  "$STAGED_CANDIDATE" "$RELEASE_MAIN" "$BUILD_RECEIPT"
```

The existing launchers select the package's `lila/lib`, `lila/public`, `ws/lib`
and `lila-adapter`, rather than build-tree outputs. App mode is `prod` with
external staging settings; automatic background games are disabled. No install,
dependency resolution, catalog generation, asset copy or version regeneration
may modify the candidate. The ordinary source/watch preview remains available
for UI iteration but does not qualify as this package test.

Check initialization and private HTTP/WebSockets, returning-user sign-in with
the separate staging identity, one human-versus-Maia game progressing, and
post-game review/Maia Lab. Record the archive SHA256, main/native/tree, receipt
and JAR hashes from the version report, check results, screenshots and approval
in private task evidence outside the package. This five-service staging test
does not replicate the public gateway/tunnel, renderer or host isolation;
retain their existing production acceptance checks. It is not a production
security-verification record.

## Promote without rebuilding

Only after the package test passes and production deployment is authorized:

1. Use the **same archive**. Verify its SHA256 on the production build host
   against the staged/approved value, then extract into a new candidate directory.
2. Run `verify-candidate.py` there with the same expected main and receipt;
   compare its deterministic report with the staging report. Do this while
   production games are still open, before declaring the candidate ready.
3. Any pre-promotion package/code/asset/build-receipt change requires a new archive checksum and
   another staging test. Do not rebuild, restage, patch a JAR or rewrite release
   metadata during promotion. Environment settings/data remain external.
4. Follow the existing baseline, drain, encrypted backup, maintenance wrapper,
   four-service cutover and live-check sequence. Reopen when critical gates pass
   and finish fresh security publication/classifier collection with games open.

A staging pass does not authorize production deployment. Do not run the fresh
installation script against an assembled upgrade candidate: that script copies
from the build tree and is not promotion of the tested archive.

Fresh security-verification records and the updated corresponding-source archive
remain post-activation completion outputs under the existing policy. Publishing
those records does not rewrite the tested release archive or original build
receipt, and does not authorize changing its application binaries or assets.
