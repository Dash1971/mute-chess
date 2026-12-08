#!/usr/bin/env bash
set -euo pipefail
task_root=${1:?Usage: start-adapter.sh ROOT [CANDIDATE EXPECTED_MAIN RECEIPT]}
adapter_root="$task_root/lila-adapter"
if [[ -n "${2:-}" ]]; then
  candidate=$2
  [[ "$candidate" = /* ]] || exit 2
  script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
  python3 "$script_dir/../public/verify-candidate.py" "$candidate" \
    --expected-main "${3:?Provide the verified main commit}" --build-receipt "${4:?Provide the build receipt}"
  systemctl --user is-enabled --quiet mute-staging-midnight.timer
  systemctl --user is-active --quiet mute-staging-midnight.timer
  if systemctl --user is-active --quiet nosweat-lila-adapter; then
    echo 'Stop the existing private adapter before selecting a candidate' >&2
    exit 1
  fi
  adapter_root="$candidate/lila-adapter"
  [[ -f "$adapter_root/server.mjs" ]]
fi
if systemctl --user is-active --quiet nosweat-lila-adapter; then exit; fi
systemd-run --user --collect --unit nosweat-lila-adapter \
  --property="WorkingDirectory=$adapter_root" \
  --property="EnvironmentFile=$task_root/config/adapter.env" \
  --property=NoNewPrivileges=yes --property=MemoryMax=1536M \
  --property=Restart=on-failure --property=RestartSec=5 \
  /opt/club-maia/node-v24.22.1-linux-x64/bin/node --max-old-space-size=256 \
  "$adapter_root/server.mjs"
