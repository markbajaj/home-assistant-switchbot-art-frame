# Frame 2 cloud selection timing test

The 7.1-inch firmware v2.2 profile can display the uploaded image correctly
in portrait with a 180-degree mounting correction. One automatic delivery
worked, but a later image appeared only after pressing Sync in the app.
Wi-Fi delivery is therefore intermittent, not established as reliable.
An upside-down cloud preview alone is not evidence of incorrect panel pixels.

The current code requests selection immediately after the cloud accepts a
download. Cloud acceptance is not a frame acknowledgement. A selection sent
before download completion is one hypothesis; frame wake/connectivity and
differences in the app's Sync sequence remain possible alternatives.

This test build preserves the upload/download/selection commands. It records
the latest submission's image index, stage and timestamps in the controller
sensor's `last_cloud_delivery` attribute, and adds a manual action that repeats
only selection. It does not refresh credentials, open Bluetooth, re-register
artwork or repeat the download. It does not automatically retry anything.

1. Install the test build and restart Home Assistant. Keep Wi-Fi-only mode,
   portrait and the working mounting correction.
2. Close the SwitchBot app. Upload a new picture once through HA.
3. If it does not display, wait 60 seconds after `last_cloud_delivery.stage`
   becomes `selection_accepted_unverified`. Do not press app Sync yet.
4. In Developer tools, Actions, run `switchbot_frame_control.retry_last_cloud_selection`
   for that frame using its `frame_id`.
5. Observe the physical display for up to two minutes. Record whether selection
   alone worked and retain the sensor's timing summary. Cloud acceptance still
   is not display confirmation.
6. If selection alone fails, test app Sync and record its outcome. A successful
   delayed selection supports, but does not prove, the timing hypothesis.

The action rejects original frames, non-Wi-Fi modes, unfinished submissions
and pictures absent from the cloud catalogue. It sends one selection sequence
per invocation; callers should not loop it.

No Bluetooth timeout or transport behavior is changed in this build. The
original tested checkpoint remains on the frame2-7inch-support branch.
