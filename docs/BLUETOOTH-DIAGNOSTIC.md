# Frame 2 Bluetooth pacing test

## Scope

This diagnostic branch starts from beta.3 (fd58a29). Its Wi-Fi transfer and
single 60-second selection retry are unchanged. The original 13.3-inch
Bluetooth bulk transfer was reported physically tested upstream; the 7.1-inch
Frame 2 on firmware v2.2 authenticated and began a transfer in the installer's
ESPHome-proxy household, but failed with non-success reply 0200000005. Its
precise meaning and the cause remain unestablished.

The transfer protocol stays the same: 8192-byte data blocks, original start
and finish commands, CRCs, native buffer length and rejection handling.
This build does not discard unexpected notifications or reinterpret a
non-success status as success. It adds controlled pacing and observations.

## One installation, multiple tests without further restarts

1. Install beta.6, restart HA once and refresh the dashboard. The saved
   Bluetooth key and retained cloud login are not removed.
2. Ensure no frame operation is running. In Developer tools, Actions, save
   these settings for the intended frame using `set_bluetooth_transfer_options`:
   packet_delay_ms=10, block_delay_ms=20, max_packet_size=244,
   timeout_seconds=300, attempts=1. The action leaves connection mode unchanged.
3. Close the SwitchBot app. Choose Bluetooth only and send one JPEG that
   already worked in HA. Do not use the app simultaneously.
4. The sensor reports acknowledged bytes, per-attempt progress and a nested
   trace in `last_transfer`. A write sent to a proxy is not counted as an
   acknowledged display-data block until its reply is accepted.
5. Allow up to five minutes for this one transfer attempt, plus connection
   and readiness checks. A non-success reply may fail sooner. Do not resend
   while it is still running. Switching mode is not a transfer-cancel action.
6. Retain `last_transfer`, `last_action` and `error`. Then return to Wi-Fi
   only if needed. Transfer settings affect only subsequent Bluetooth work.

Adjust the saved options using the same action between completed attempts;
no additional integration install or HA restart is needed. Do not change
multiple variables at once when comparing results.

## Original defaults and permitted ranges

| Setting | Original default | Range |
| --- | ---: | ---: |
| packet_delay_ms | 1 | 0–100 |
| block_delay_ms | 0 | 0–500 |
| max_packet_size | 244 | 20–244 |
| timeout_seconds | 180 | 30–900 |
| attempts | 3 | 1–3 |

The negotiated GATT limit always caps packet size; the configured cap cannot
increase it. Options are per frame, persist in its private store and apply
only to the next operation. Changes are rejected while its lock is held.

## Observations and limits

`trace.connection.connected_source` and `connected_name` are populated only
when HA's connected-scanner metadata is available. `discovery_source` is a
separate hint, not proof of the actual connection route. `backend_type`
helps identify the transport. No proxy is forcibly disabled or selected.

The trace retains at most eight reply prefixes, each at most twelve bytes,
with phase, block offset and elapsed time. No image payload, account token,
encryption key or authentication exchange is recorded. Block retries remain
bounded as before. A rejected reply remains an error; this test does not
assume that 0200000005 means congestion or a specific firmware condition.

Slower pacing might help if buffering is the cause, but it can also simply
make a failing transfer slower. A passing mocked test is not hardware proof.
The existing slot reservation, storage check and selection guards are kept;
failed uploads do not cause cloud fallback or photo selection.
