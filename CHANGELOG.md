## 0.7.3-beta.9

Apply saved 180-degree mounting correction to official Wi-Fi uploads while retaining portrait/landscape cropping and the official JPEG orientation.

## 0.7.3-beta.8

Optional official Frame 2 Wi-Fi dashboard uploads, private OpenAPI options, bounded JPEG preparation and restart-safe status monitoring without automatic resends. Cloud-reported image changes are explicitly distinguished from physical verification. See docs/OFFICIAL-WIFI.md.

# 0.7.3-beta.6 — Bluetooth diagnostic branch, 28 November 2026

- Branch from beta.3; preserve its Wi-Fi upload and single delayed selection. Do not include the beta.4/5 confirmation experiments.
- Add saved per-frame Bluetooth pacing, packet-size cap, attempt limit and timeout controls, adjustable without HA restart between tests.
- Preserve original 8192-byte transfer blocks, CRCs, start/finish packets, and non-success reply handling. Original defaults remain 1 ms packet gap, no inter-block gap, 244-byte cap, 180-second attempt timeout and three attempts.
- Report progress after each acknowledged block. Retain elapsed time, transfer speed, actual offsets, bounded short replies and error details on every failed attempt.
- Record actual connected scanner source/name when HA exposes it; otherwise label the discovery source separately rather than assuming it was used.
- No Bluetooth hardware fix is claimed. Test a single slower attempt before changing any protocol interpretation.

# 0.7.3-beta.3 — experimental fork, 28 November 2026

- Add 7.1-inch Frame 2 profile; physical portrait display verified on firmware v2.2 using Wi-Fi/cloud and a 180-degree mounting correction.
- After a manual delayed-selection test succeeded, schedule one extra selection at 60 seconds for this profile in Wi-Fi-only mode. Automatic retry hardware validation remains pending.
- Preserve initial cloud upload/download behavior; no duplicate registration, download retry, credential refresh or Bluetooth transport change.
- Show cloud acceptance without an endless animation or false verified display claim; explain proxy upload-size and unreadable-response errors.
- Retain per-frame delivery diagnostics and a manual selection retry action. Skip superseded retries and cancel background tasks on unload.

# 0.7.2-beta.1 — 20 November 2026

- Optional original 31.5-inch Wi-Fi library sends now save the source and return pending before image preparation, registration and delivery waits. A bounded background worker resumes after restart and retries the same registration without creating another album entry.
- Persist command intent, identity and attempt budgets; verify storage before selection and confirmation before previous-picture cleanup. Uncertain registration stops for reconciliation.
- Animated send progress bar; completed green bar/check only for confirmed device storage and selection. Errors stay readable, with previous-picture cleanup separate.
- Historical generic controller failures appear in collapsed, timestamped diagnostics instead of looking like new errors when opening the dashboard. Current action/delivery errors remain visible.
- Collapsed private gallery with full-resolution download, recoverable trash and undo. Preserve optional bin-reminder on/off controls and bundled bin artwork import.
- Clarify advanced mounting calibration; preserve multi-frame setup, regions, bin reminders and existing Frame 2 Bluetooth behavior.
- No automatic first-run collection purge. Original-frame Wi-Fi transfer still requires SwitchBot cloud. This remains a beta.

# 0.7.1-beta.1 — 18 November 2026

- Optional upload-first private library for original 31.5-inch frames in Wi-Fi mode. Back up the cloud originals, upload and confirm/select the new artwork, then archive/remove only the eligible previous picture in the background.
- Persist each cleanup independently; an older deletion timeout no longer blocks new sends when device and cloud capacity remain available.
- Reconcile already-absent pictures after restart without issuing another deletion. Release the frame lock between cleanup polls.
- Keep current selection, notification/restore references and verified private gallery originals protected. No automatic first-run purge or migration is enabled.
- Preserve public multi-frame onboarding, account regions, local Frame 2 behaviour and optional bin reminders.

# 0.7.0-beta.1

- Private HA artwork gallery: save uploads/generated art, select previews and send to any configured destination; automation action included.
- Optional bin fan artwork, imported only on request.
- Optional original 31.5-inch Wi-Fi bin reminder: user-supplied calendar or Erewash UPRN, reminder weekday, 16:00 display and 19:30 restore/purge.
- Persist restoration intent across restarts; verify device-local notification removal before clearing it.
- Original-frame cache release/download checks, bounded retry and diagnostic stages; stored-picture Sync avoids altering static schedules.
- Retain public multi-frame routing, account-region handling and Frame 2 local controls.

# Changelog

## 0.6.0-beta.1 — 9 November 2026

First public beta, packaged independently from the development installation.

- Guided app-account sign-in, frame discovery and per-frame connection setup.
- Optional discard of cloud credentials after obtaining a local Bluetooth key.
- Multiple frame entries with isolated image tracking and explicit routing.
- Bundled dashboard for upload, generation preview, orientation, connection mode and confirmed oldest-picture replacement.
- Authenticated large-source preparation and private replaced-picture backups.
- Existing tested Frame2 local transport and original-frame cloud transport profiles, including improved31.5-inch colour conversion.
- Optional notification switch and opt-in example picture; retained local notification copy excluded from normal rotation.
- Own-account optional Cloudflare configuration.
- Synthetic tests, isolated Home Assistant API smoke tests, public-file checks and release hash manifest.

This beta does not claim every firmware, region, proxy or Frame2 size is supported. See README and docs/VALIDATION.md before installing.
