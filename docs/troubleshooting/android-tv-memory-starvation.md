---
tags:

- troubleshooting
- android
- android-tv
- adb

---

# Android TV Always Loading: Memory Starvation, Not the Network

A TV that was "loading all the time" had plenty of bandwidth. It had run out of memory.

## Environment

- TCL Smart TV (MediaTek mt5867), Android 11, 32-bit
- About 1 GB of RAM and 3.4 GB of app storage

## Problem

Apps were slow to open and video froze, once for 35 seconds with about 50 seconds already
buffered. The obvious suspect was Wi-Fi.

## Root Cause

The network was fine (about 400 Mbit/s, no loss). `top` showed the kernel's swapper,
`kswapd0`, using about **47% of a CPU core**: the system spent its time swapping. During
the one freeze seen in the logs, the vendor's memory manager (`com.tcl.guard`) was
killing apps, Android restarted them, the TV stalled, and the Dolby audio output dropped
while the player waited.

## Fix

Turn on debugging in Developer options, then from a computer:

```bash
T=<tv-ip>:5555
adb connect $T
adb -s $T logcat -d -v time > tv-freeze.log   # first: logs are overwritten quickly
adb -s $T shell 'df -h /data; head -5 /proc/meminfo; top -b -n1 | head -25'
adb -s $T shell pm disable-user --user 0 <package>   # reversible, deletes nothing
```

What helped: disabling unused Google and vendor apps, replacing the home screen with a
small app launcher, turning animations and background Wi-Fi scanning off, clearing app
caches and forcing stereo audio. Swapping fell to about **3% while playing**. Turn
debugging off afterwards.

The freeze itself was not captured again, so the audio setting is not proven to have
fixed it.

!!! warning
    Do not disable the home screen or the keyboard until a replacement is installed and
    working, and leave the vendor's memory manager alone unless you can undo it.

## Prevention

- Look at memory and swapping before blaming the network.
- Wait about 20 seconds after `pm disable-user` before restarting, or the change can be
  lost.
- Re-check after system updates: they can re-enable apps.
