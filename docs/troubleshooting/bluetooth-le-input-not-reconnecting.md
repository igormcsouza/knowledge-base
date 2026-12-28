---
tags:

- troubleshooting
- linux
- bluetooth

---

# Bluetooth Keyboard and Mouse Don't Come Back After Idle (BlueZ 5.85)

Bluetooth LE keyboard and mouse dropped when idle (normal) and then never reconnected
on keypress. Restarting the Bluetooth service brought them back; re-pairing was never
needed.

!!! note
    The fix is confirmed. The **root cause is not**: see [Root Cause](#root-cause).

## Environment

- OS: Ubuntu 26.04 LTS, kernel `7.0.0-56-generic`
- BlueZ: `5.85-4ubuntu0.5`
- Adapter: MediaTek MT7925 (USB `0489:e139`, `btusb`), same combo chip as the Wi-Fi
- Devices: Logitech Pebble K380s keyboard and M350s mouse (both Bluetooth LE)

## Problem

- Devices stay dead after moving the mouse or pressing a key. No error in the logs.
- It worked for more than two weeks on this install before starting.
- The bond is fine: `bluetoothctl info` showed `Paired`, `Bonded`, `Trusted`.
- Opening Settings → Bluetooth sometimes brought a device back.
- Re-pairing "worked" but the new pairing didn't survive the next disconnect either.
- Switching the keyboard to another Easy-Switch channel and back reproduces it at once.

## Fix

```bash
sudo systemctl restart bluetooth
```

Reconnects within about 10 seconds, with the existing pairing. Headphones may need a
manual reconnect afterwards. A reboot should do the same.

**Don't re-pair.** It isn't needed, and it destroys the evidence.

## Root Cause

Not proven. After the restart, a disconnect was followed by an automatic reconnect in
5 seconds, so something in the running Bluetooth stack had got into a bad state. A
service restart resets all three layers at once (`bluetoothd`, the kernel's device
lists and the adapter itself), so it doesn't say which one.

### What a simulated lab showed

A throwaway VM with the same kernel and BlueZ versions, a virtual radio
([Bumble](https://github.com/google/bumble)) and a fake BLE keyboard. About 200 forced
disconnects, **all reconnected**, in about 0.3 s:

- keyboard hangs up (10 in a row, then a 60-drop soak)
- gone for 60 seconds, then 5 minutes
- another program holding a scan open (filtered and unfiltered)
- hang-up right after connecting, link failing to establish, lost signal
- connection requests left unanswered for 30 s
- keyboard and mouse dropping together
- adapter off/on, manual disconnect, repeated re-pairing
- directed advertising, with and without a scan

So the software handles all of these correctly from a clean start. **Not modelled:**
the real adapter's firmware, radio sharing with Wi-Fi and audio, real Logitech timing,
and days of uptime. The cause is most likely in one of those.

### Candidates from the BlueZ tracker

| Candidate | Report | Status after the lab |
|---|---|---|
| BlueZ stops re-arming auto-connect | [bluez#2594](https://github.com/bluez/bluez/issues/2594): same mouse, same BlueZ version | Not reproduced; a state built up over days is still possible |
| A scan held open blocks reconnect | [bluez#2826](https://github.com/bluez/bluez/issues/2826) | Not reproduced; could still happen at radio level on real hardware |

Ruled out or unlikely:

| Suspect | Why |
|---|---|
| Adapter USB autosuspend | Adapter was `active` when the link dropped |
| Firmware / BIOS update | Both changed days before it kept working fine |
| Kernel update | Auto-reconnect worked for two days on the new kernel |
| Steam (Flatpak) scanning | Its sandbox has no permission to talk to BlueZ |
| 2.4 GHz game controller dongle | Used for days while reconnect worked (unlikely, not proven) |
| Bad pairing | The same pairing worked again after the restart |

## Next Time It Happens

Don't open Settings and don't re-pair. In this order:

```bash
bluetoothctl show | grep Discovering   # is something scanning?
bluetoothctl devices Connected         # did the link really drop?
sudo btmon -w ~/bt-fail.btsnoop        # press keys for 30s, then Ctrl+C
```

!!! warning
    `btmon` records raw Bluetooth traffic, **including keystrokes** from a Bluetooth
    keyboard. Don't type passwords while it runs, and don't share the file.

In the trace, advertising reports from the keyboard with no `LE Create Connection` point
at the host (BlueZ or kernel). No reports at all point at the adapter or the keyboard.

Then try the smaller reset first, and test each with a keypress:

```bash
bluetoothctl power off && bluetoothctl power on   # resets the adapter, keeps bluetoothd
sudo systemctl restart bluetooth                  # resets everything
```

If the first is enough, suspect the adapter or kernel. If only the restart works,
suspect `bluetoothd`.

## Prevention

None known yet. Ubuntu 22.04 on an earlier setup had similar symptoms that went away
after upgrading to 24.04; nothing was recorded then, so it may or may not be the same
bug.

## How It Was Investigated

- `journalctl -k | grep "input: "` gives a timestamped history of every reconnect.
- `/var/lib/upower/history-*` file names contain each device's Bluetooth address.
  Logitech devices take a new address on every pairing, so this shows when re-pairs
  happened.
- `gdbus monitor --system --dest org.bluez` shows connects, disconnects and scan
  start/stop without root.
