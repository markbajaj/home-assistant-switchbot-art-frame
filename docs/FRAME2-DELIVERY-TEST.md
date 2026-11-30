# Frame 2 cloud selection timing test

The 7.1-inch firmware v2.2 profile can display the uploaded image correctly
in portrait with a 180-degree mounting correction. One automatic delivery
worked, but a later image appeared only after pressing Sync in the app.
Wi-Fi delivery is therefore intermittent, not established as reliable.
An upside-down cloud preview alone is not evidence of incorrect panel pixels.

The original code requests selection immediately after the cloud accepts a
download. Cloud acceptance is not a frame acknowledgement. A selection sent
before download completion is one hypothesis; frame wake/connectivity and
differences in the app's Sync sequence remain possible alternatives.

In beta.2, a manual selection action run about one to two minutes after an
upload caused the physical screen to update immediately. The minimum useful
delay is unknown. This supports, but does not prove, the timing hypothesis.

Beta.3 preserves the initial upload/download/selection commands. It records
the latest submission's image index, stage and timestamps in the controller
sensor's `last_cloud_delivery` attribute, and adds a manual action that repeats
only selection. It does not refresh credentials, open Bluetooth, re-register
artwork or repeat the download. For the 7.1-inch Frame 2 in Wi-Fi-only mode,
it schedules exactly one additional selection 60 seconds after the initial
selection is accepted. Other panel profiles retain their existing behavior.
A newer upload, changed connection mode, active notification or manual retry
prevents the stale scheduled action. Reload/unload cancels the background
task; automatic retries do not resume after an HA restart.

1. Install the test build and restart Home Assistant. Keep Wi-Fi-only mode,
   portrait and the working mounting correction.
2. Close the SwitchBot app. Upload a new picture once through HA.
3. Wait up to three minutes without pressing Send again or using app Sync.
   `last_cloud_delivery` records `selection_retry_scheduled` then
   `selection_retry_accepted_unverified` when the delayed request succeeds.
4. Observe whether the physical screen updates automatically. The card stops
   its animation after the delayed request and says to check the screen; it
   does not show a verified green checkmark without device confirmation.
5. If the screen stays unchanged, retain `last_cloud_delivery` and use the
   manual `switchbot_frame_control.retry_last_cloud_selection` action once
   for that frame. Report whether a later selection works.

The action rejects original frames, non-Wi-Fi modes, unfinished submissions
and pictures absent from the cloud catalogue. It sends one selection sequence
per invocation; callers should not loop it.

No Bluetooth timeout or transport behavior is changed in this build. The
original tested checkpoint remains on the frame2-7inch-support branch.
