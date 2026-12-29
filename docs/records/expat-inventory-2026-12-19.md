# Installed Expat inventory reconciliation — December 19, 2026

After activating the reviewed upstream sync, security publication stopped
because the inventory still named `libexpat1` 2.7.4-1ubuntu0.4. Ubuntu's existing
unattended-upgrade procedure had installed 2.7.4-1ubuntu0.5 on December 9 at
01:30 JST. This work did not install or restart anything to obtain that version.

The installed package comes from `resolute-security`/`resolute-updates`.
Its Debian changelog identifies the fixes for CVE-2026-141595 (valueless
attribute declaration denial of service) and CVE-2026-141596 (parser state
confusion when suspending entity CDATA). `dpkg -V` passed for Expat and SQLite.
A root process-map check found no deleted old Expat or SQLite mappings, so
no service restart is needed for this correction. No reboot is required.

Observed Expat `libexpat.so.1.11.2` SHA-256:
`0bd45d6c5148372bb7b2ec1aa859f53f230937dfd90edc8bc1b82e4ce17bd3c6`.
SQLite remains 3.46.1-9ubuntu0.5 with its previously recorded library hash.

The application is live at Mute `d74d4c48ec879e4a9761132ffddafa4f2b044f88`,
native `b9a1ef365a686f68703d9950e4859b85fa381ec7`, tree
`f6e4db8a6527b196af392117b7511a9742d4ec79`. Critical service, authentication,
authorization, continuity, class/library and monitor checks passed. Games
reopened at 05:48:52 UTC; all five sampled real games advanced afterward.

This record prepares the one-value inventory correction. Current security
record publication and fresh classifier acceptance remain pending; this is
not a completed security-verification receipt. Retain the original application
build/source receipts. Applying reviewed host-inventory metadata requires no
application build, deployment, admission pause, package install or restart.
No check, classifier, monitor baseline or scheduler change is proposed.

## December 29 follow-up

The December 21 inventory change (#468) already recorded 2.7.4-1ubuntu0.5.
The host package log shows a subsequent upgrade to 2.7.4-1ubuntu0.6 on
December 26. The installed package query confirmed that version on December 29
and `dpkg -V libexpat1` reported no differences. This supersedes the earlier
target in #457. Runtime verification remains a separate release step.

The host also installed linux-image-generic 7.0.0-56.56 on December 27.
The running kernel reports 7.0.0-56-generic. The image package, headers for
userspace, perf and tools-common match 7.0.0-56.56. Package verification
reported no image differences. The reboot-required flag is absent.
