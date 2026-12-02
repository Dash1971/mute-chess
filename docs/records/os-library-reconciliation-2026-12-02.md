# Installed OS library reconciliation — December 2, 2026

Production preflight found already installed Ubuntu security updates newer than
the reviewed inventory: `libsqlite3-0` 3.46.1-9ubuntu0.5 and `libexpat1`
2.7.4-1ubuntu0.4. No package installation or reboot was performed by this work.

Both packages passed `dpkg -V`. Their installed Debian changelogs identify
SQLite authorizer, memory-safety and recursion fixes, and the Expat duplicate
attribute declaration denial-of-service fix (CVE-2026-137992).

The owner approved correcting the inventory and restarting only `dbus.service`,
`networkd-dispatcher.service` and `unattended-upgrades.service`, which still
mapped the replaced Expat library. All three restarts completed at 06:47 UTC;
all three services were active afterward. A fresh process-map scan found no
deleted SQLite or Expat library mappings. Application admissions remained open;
no application service or release pointer was changed.

Observed installed library SHA-256 values:

- SQLite `libsqlite3.so.0.8.6`:
  `2c3dd04f2f8b26884b18ca6cbca5831271412f86ba9ec1986520bc18e8ff1b40`.
- Expat `libexpat.so.1.11.2`:
  `85603f52755302d9cc7477fed5fc5492816d9eb6f5d61d5635f410517e13b96a`.

This record establishes package reconciliation and activation, not application
deployment or completed release verification. The reviewed upstream application
batch still requires its normal clean build, live baselines, cutover and fresh
security verification. Preserve original build receipts and unresolved findings;
no classifier, monitor rule, scheduler or acceptance predicate is changed.
