# Release validation — 10 November 2026

## Real device evidence carried into this beta

The development build was physically tested with a 13.3-inch Frame 2 using local Bluetooth image uploads and stored-image selection, including Wi-Fi-blocked tests. Original-frame profiles cover 7.3,13.3 and31.5-inch sizes; their new uploads use SwitchBot cloud/Wi-Fi. The 31.5-inch orientation correction and improved colour rendering were confirmed on the physical screen. That does not establish support for every firmware, region, adapter or proxy.

## New public setup

A generic installation identity and app login discovered four supported frames across both generations. The public module retrieved a correctly sized per-frame Bluetooth key and read its cloud catalogue. No packet-capture template was needed. This read-only check used the EU account region. Other supported account regions select fixed hosts but have not been verified with regional accounts.

The new setup code was tested separately against installed Home Assistant2026.11.0 / Python3.14.2. Real Home Assistant API smoke tests exercise the setup forms, cloud-credential discard for a local entry, entry setup/unload, endpoint/action registration and bundled frontend registration. External calls in these lifecycle tests are mocked; they are not a substitute for a second household's fresh installation.

Controller regressions cover routing, frame isolation, local-slot retries, capacity confirmation, archive-before-delete, cloud-registration reconciliation, source preparation, orientation and colour conversion. JavaScript checks cover bounded previews, release of decoded images, large-file preparation on HA, and generated artwork superseding a selected file.

## Privacy

The publication tree was built by an allowlist from source and synthetic tests. Captures, accounts, real device identities, installation commands/backups, private image URLs and personal screenshots are excluded. A separate local comparison checks known private values before publishing. `tools/check_public.py` checks allowed file types, common secret patterns, private-address patterns and approved example images' metadata. `tools/build_release.py` creates a deterministic file-hash manifest and packages only checked public files.

## Remaining beta limits

- The new guided setup has not yet been installed in a second household.
- At the original release, Frame2 sizes other than13.3-inch were disabled. See the experimental fork section below for subsequent scope.
- Original-frame new-image transfer is not local Bluetooth.
- Social-only and additional verification-code account flows are not implemented.
- Retained account login is required for automatic cloud reconnect; purely local entries need re-adding after a key-changing reset.
- Passive BLE advertisement forwarding is insufficient; active proxy compatibility needs hardware-specific testing.
- The browser large-image preparation test is not proof that every Android companion-app crash is resolved.
- Optional Cloudflare generation uses the user's account and current provider quotas.

The first public release is a beta, with these limits stated rather than presented as universal compatibility.

## Experimental fork: 7.1-inch Frame 2, firmware v2.2

Read-only account discovery recognized a real 7.1-inch Frame 2. Two photos
successfully displayed using the official app had cloud JPEG dimensions of
1200 by 1600. The catalogue did not expose a native display-buffer URL.
This establishes image dimensions, not controller scanline ordering.

The fork offers an explicitly experimental 7.1-inch option, preserving the
13.3-inch default. Landscape preparation is 1600 by 1200; cloud, gallery and
dashboard paths use this same size. The existing 13.3-inch native encoder and
960000-byte Bluetooth validation are reused without modification. No separate
7.1-inch encoding algorithm has been recovered. Original-frame profiles and
the rejection of 31.5-inch Frame 2 are retained.

On 28 November 2026, a 7.1-inch Frame 2 on firmware v2.2 physically
displayed an integration-uploaded photo via SwitchBot cloud/Wi-Fi. After
selecting portrait and the 180-degree mounting correction, the installer
confirmed automatic delivery without app Sync; a physical-screen photograph
showed upright artwork with intact image halves. This validates the shared
encoder for that Wi-Fi test, not exact colour accuracy or all mounting modes.
The card remained pending because this Frame 2 cloud path does not verify
device storage or selection. A subsequent photo registered in the cloud but
did not display until Sync was pressed in the official app; it then displayed
correctly with the same mounting correction. Automatic Wi-Fi delivery is
therefore intermittent. See FRAME2-DELIVERY-TEST.md for the manual delayed
selection diagnostic. Large source files also failed through a reverse proxy
while working via the direct HA address; proxy size/timeouts are a separate
issue from device download and selection.

An earlier Bluetooth attempt through a household with mixed ESPHome/Shelly
proxies reported 20 percent before the browser reported failure; the backend
state did not establish a final outcome or identify the proxy used. Bluetooth
delivery and its failure cause remain unverified. Do not infer a panel-format
failure or general proxy incompatibility from this attempt.

Fork validation: 390 Python tests passed with Home Assistant 2026.11.0 and
Python 3.14.7, plus 26 dashboard checks, JavaScript syntax validation, and
public-file/metadata checks. The five added regressions cover setup defaults,
the experimental label, stored panel size, generation restrictions, advertised
dimensions, gallery orientation and byte-for-byte encoder reuse.


## 0.7.0-beta.1 gallery and bin reminder

288 Python tests passed against Home Assistant 2026.11.0, including authenticated gallery setup, private persistence, explicit destination routing, opt-in artwork import, reusable calendar configuration, ambiguous-event handling, cache release/download sequencing, restoration guards and retry persistence. The two JavaScript image preparation/memory regression suites and card syntax check also passed. Public-file allowlisting, known-value privacy scanning and image metadata checks cover the final archive.

The production blue-bin send was physically confirmed complete and correctly oriented. Its production restore selected the previous photo and confirmed the notification absent from device-local storage, preserving the nine normal images and cloud album. Cleanup required its automatic retry. The corrected black-bin artwork was physically confirmed too. The public selection wait is extended to cover the delayed selection report observed in the live blue-bin test. The public calendar adapter, portable artwork preparation and first install on another household are software-tested; they have not been claimed as separately hardware-tested. A complete unattended weekday schedule still needs observing on the installer's own frame. Current bin reminder hardware scope is original 31.5-inch Wi-Fi/cloud only.

The optional component is in `extras/frame_bin_reminder` to preserve one main integration under `custom_components/` for HACS. Copy that extra folder manually as documented. No live Home Assistant configuration or restart was performed while packaging this release.

The 10 November public package also includes persisted same-slot replacement recovery and saved-layout revision guards from the live repair. Dedicated regression tests cover delayed release, restart resumption, duplicate prevention and stale browser layout. Dashboard tests cover the optional bin reminder enable/disable control. The public package itself has not replaced the household development installation.

## 0.7.1-beta.1 cleanup queue

The public port carries the installed upload-first library and queue repair, adapted to explicit per-frame opt-in for the original 31.5-inch Wi-Fi profile. Regression coverage includes a real controller/gallery entry with mocked network, stale awaiting-absence state, multiple cleanup intentions, lost replies, failed persistence, identity reuse, full capacity, restart and cancellation, plus public HA service registration/lifecycle. Live development recovery confirmed a stale already-absent target without further deletion; a new physical upload was not exercised for this port. The public first-run collection migration remains deferred.

Release checks: 345 Python tests passed, including real HA setup/service routing and unloading an active cleanup worker. All 13 dashboard layout tests, both image preparation/memory suites, frontend syntax and public-file/image-metadata checks passed.

## 0.7.2-beta.1 delivery and dashboard

The development installation delivered a newly submitted photo on the original 31.5-inch Wi-Fi profile in about 105 seconds, using one registration, one download and one selection, without intervention. Fresh device state confirmed storage/selection; physical screen inspection was not independently performed for this attempt. A previous delayed cleanup later disappeared from both catalogue and device; the following cleanup still awaited device absence after cloud deletion. Cleanup completion is not overstated.

The public port preserves public setup/unload, account regions, multi-frame routing, gallery path confinement and optional bin controls. Python tests cover durable source persistence, slow registration, retries, deadline, restart, lost replies, stale identity, cleanup isolation and gallery behavior. JS tests cover preview/transport orientation, operation-bound progress, historical/current errors, per-frame actions and the SHA-256 LAN fallback. Public packaging has not itself been installed in a second household.

Release checks: 385 Python tests, 13 canvas/layout tests, 11 feedback/error tests and both source-preparation/memory suites. Privacy allowlisting and approved-image metadata checks pass.


## 0.7.3-beta.3 bundled delivery test

The beta.2 manual delayed selection succeeded immediately after a one to two
minute wait on the physical 7.1-inch Frame 2. The selected image was already
uploaded; no app Sync or new upload was needed for this test. The precise
minimum delay and underlying firmware behavior remain unknown.

Beta.3 schedules one additional selection at 60 seconds, only for this panel
in Wi-Fi-only mode. It preserves cloud registration and download commands,
tracks the task for unload cancellation, and skips stale/notification/mode
changes. It does not resume the retry after restart or claim physical delivery
from command acceptance. The card displays accepted status instead of endless
pending after the delayed request, and reports reverse-proxy 413/non-JSON
preparation failures clearly. Frontend cache version is updated.

Validation: 399 Python tests, 29 dashboard checks, frontend syntax and public
file/metadata checks. Automatic delayed selection still requires hardware
testing; Bluetooth transport remains unchanged and unresolved.


## 0.7.3-beta.6 Bluetooth diagnostics on the beta.3 baseline

This branch is based on beta.3 (fd58a29), excluding beta.4/5's passive picture
confirmation experiments. The Wi-Fi cloud-delivery method is unchanged from
that checkpoint. Full Bluetooth image transfer remains unverified on the
7.1-inch firmware v2.2 / ESPHome-proxy setup.

The build adds optional per-frame pacing, negotiated packet-size caps, timeout
and attempt limits, plus acknowledged-byte progress and bounded reply traces.
Default pacing and wire protocol are preserved. A proposed first hardware
test uses 10 ms packet spacing, 20 ms block spacing and one 300-second attempt.
This is a diagnostic hypothesis, not a demonstrated fix.

Software validation: 406 Python tests, including packet-byte reconstruction,
acknowledged-only progress, rejection details, bounded traces, settings
isolation/validation, attempt budgets and real HA service registration and
routing. The 29 dashboard checks and frontend syntax checks also pass.

## Beta 9 official Wi-Fi hardware checkpoint, 2026-11-30

The user tested the integrated official OpenAPI route from the HA dashboard on
Frame 2, 7.1-inch, firmware v2.2. A large photo selected from an iPhone album
successfully displayed with correct orientation and visibly stronger colour
than the earlier app-protocol route. The dashboard progressed from waiting to
its green cloud-reported-image-change completion state. This was observed by
the user on the physical frame. The cloud signal remains an image-path change,
not independent visual verification or exact-target authentication.

Before integration, three accepted standalone official uploads started physical
refresh after 25, 20 and 23 seconds without selection retries. In the final
standalone test, the user observed refresh completion at the same timestamp as
the API image-path update, 63 seconds after the request. A separate large raw
Base64 request was rejected with HTTP 413, motivating bounded JPEG preparation.
Restart recovery and ambiguous network outcomes have software coverage but have
not yet been exercised on this hardware. Bluetooth transfer remains unresolved.
