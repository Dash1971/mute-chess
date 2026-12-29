#!/usr/bin/env bash
set -euo pipefail
task_root=${1:?Usage: start-private.sh ROOT [data|ws|app] [CANDIDATE EXPECTED_MAIN RECEIPT]}
component=${2:-app}
[[ "$component" == data || "$component" == ws || "$component" == app ]] || exit 2
app_root="$task_root/sources/lila"
app_lib="$app_root/target/universal/stage/lib"
ws_lib="$task_root/sources/lila-ws/target/universal/stage/lib"
app_config="$app_root/conf/application.conf"
app_options=(-Dplay.mode=dev)
if [[ -n "${3:-}" ]]; then
  candidate=$3
  [[ "$candidate" = /* ]] || exit 2
  script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
  python3 "$script_dir/../public/verify-candidate.py" "$candidate" \
    --expected-main "${4:?Provide the verified main commit}" --build-receipt "${5:?Provide the build receipt}"
  systemctl --user is-enabled --quiet mute-staging-midnight.timer
  systemctl --user is-active --quiet mute-staging-midnight.timer
  for role in app ws adapter; do
    if systemctl --user is-active --quiet "nosweat-lila-$role"; then
      echo 'Stop the existing private application services before selecting a candidate' >&2
      exit 1
    fi
  done
  app_root="$candidate/lila"
  app_lib="$app_root/lib"
  ws_lib="$candidate/ws/lib"
  app_config="$task_root/config/application.conf"
  # External private settings must not mask the candidate's embedded version.
  if ! [[ -f "$app_config" && ! -e "$task_root/config/version.conf" && -d "$app_lib" && -d "$ws_lib" \
       && -f "$candidate/lila-adapter/server.mjs" ]]; then
    echo 'Candidate needs complete packaged services and external staging settings without a version override' >&2
    exit 1
  fi
  app_options=(-Dplay.mode=prod -Dnosweat.activity.enabled=false)
fi
export LD_LIBRARY_PATH="$task_root/tools/redis/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
start_unit() {
  local name=$1 memory=$2
  shift 2
  if systemctl --user is-active --quiet "$name"; then return; fi
  systemd-run --user --collect --unit "$name" \
    --property="WorkingDirectory=$task_root/sources/lila" \
    --property=NoNewPrivileges=yes --property="MemoryMax=$memory" \
    --property=Restart=on-failure --property=RestartSec=5 \
    --setenv="LD_LIBRARY_PATH=$LD_LIBRARY_PATH" "$@"
}
start_unit nosweat-lila-mongo 1G "$task_root/tools/mongodb/bin/mongod" \
  --bind_ip 127.0.0.1 --port 27018 --dbpath "$task_root/data/mongo" \
  --wiredTigerCacheSizeGB 0.25 --logpath "$task_root/logs/mongodb.log" --logappend
start_unit nosweat-lila-redis 256M "$task_root/tools/redis/usr/bin/redis-server" "$task_root/config/redis.conf"
if [[ "$component" == data ]]; then exit; fi
[[ "$component" == app || "$component" == ws ]] || exit 2
[[ -d "$ws_lib" ]]
start_unit nosweat-lila-ws 768M /usr/lib/jvm/java-21-openjdk-amd64/bin/java \
  -Xms64m -Xmx384m -XX:ActiveProcessorCount=2 \
  "-Dconfig.file=$task_root/config/ws.conf" \
  -cp "$ws_lib/*" lila.ws.LilaWs
if [[ "$component" == ws ]]; then exit; fi
[[ -d "$app_lib" ]]
start_unit nosweat-lila-app 3G /usr/lib/jvm/java-21-openjdk-amd64/bin/java \
  -Xms256m -Xmx2g -XX:ActiveProcessorCount=3 \
  "-Dconfig.file=$app_config" \
  "-Dplay.server.dir=$app_root" "${app_options[@]}" \
  -cp "$app_lib/*" lila.app.Lila "$app_root"
