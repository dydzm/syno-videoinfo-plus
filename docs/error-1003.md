# Video Station error 1003 when AppArmor blocks Python 3.11

[한국어](error-1003.ko.md) · [Project home](../README.md)

Use this unofficial repair **only if the built-in TMDB test fails and AppArmor denies the external Python 3.11 executable**. VideoInfo Plus is optional.

| Reported environment | Result |
| --- | --- |
| DS718+ · DSM 7.1-42661 Update 4 · Video Station 3.0.7-2512 | SSH tester passed while web tests failed |
| After repair | Built-in TMDB connection test passed and the default python3 remained 3.11.13 |

The report covers the built-in connection test. Verify third-party installs and real metadata searches separately.

## 1. Confirm the cause

Run **Video Station → Settings → Video Info Plugin → The Movie Database → Test Connection**. Stop if it succeeds. If it fails, connect to the NAS over SSH as a DSM administrator and run this block.

```sh
readlink -f /usr/bin/python3
/usr/bin/python3.8 -I -B -V
sudo dmesg | grep -F 'apparmor="DENIED"' | grep -F 'videostation_' | grep -F 'name="/volume1/@appstore/python311/bin/python3.11"' | tail -6
```

Continue only when all three conditions hold.

- The default resolves to `/volume1/@appstore/python311/bin/python3.11` and you intend to keep it.
- DSM Python 3.8 runs. The reported system had 3.8.12.
- A fresh denial shows `operation="exec"` under `videostation_default_plugin` or `videostation_custom_metadata_plugin`. Repeat the connection test and compare the latest entries to rule out stale events.

**Stop if any condition differs.** Error 1003 has multiple causes. See [other diagnostics](../README.md#diagnose-error-1003). Raw logs may expose API keys. Keep them private.

The built-in tester can invoke Python before the uploaded plugin starts. An SSH test can run under different AppArmor restrictions even with the same user. This repair keeps AppArmor enabled and selects DSM Python for the built-in tester and TMDB loaders. The tool can also pin a supported older VideoInfoPlus loader. It leaves the 0.2.3 loader unchanged.

## 2. Check without changing the package

Review the [pinned script](https://github.com/dydzm/syno-videoinfo-plus/blob/2753e5f25ff6e98c79f5607991eba11030dc4c84/tools/vs_python38.py). The function downloads that revision, verifies its SHA-256 before running it with sudo and removes the temporary file on exit. The check leaves package files and system links unchanged.

```sh
vs38() (
  f=$(mktemp /tmp/vs38.XXXXXXXX) || exit 1
  trap 'rm -f "$f"' EXIT
  curl -fsSL 'https://raw.githubusercontent.com/dydzm/syno-videoinfo-plus/2753e5f25ff6e98c79f5607991eba11030dc4c84/tools/vs_python38.py' -o "$f" || exit 1
  echo "5e4ec62abfe859c1e1700ebfbf5c8710ff7e0e61722e635cb53b3bdde5a71b99  $f" | sha256sum -c - || exit 1
  sudo /usr/bin/python3.8 -I -B "$f" "$1"
)
vs38 check
```

**Stay in this SSH session.** If you reconnect, repeat this block to define the function again.

| Output | Next step |
| --- | --- |
| `Default: 3.11 (unchanged)` and `CHECK OK` | Continue if any loaders need changes |
| All loaders say `already pinned` | Go to step 4 |
| `Default: 3.8 -> 3.11` | Stop. Applying would also restore a previous system link. Proceed only if you intend to restore the backed-up 3.11 default. |
| `STOP`, download error or checksum mismatch | Do not apply. Investigate the error without skipping verification. |

## 3. Back up and apply

Wait for any package updates to finish. This command saves the affected loaders under `/root/vs-python38-backups/active` and changes their Python command to `/usr/bin/python3.8`.

```sh
vs38 apply
```

Restart only after `APPLY OK`. If a previous backup conflicts, keep it and investigate before proceeding.

## 4. Restart and verify

Restarting can interrupt playback.

```sh
sudo synopkg restart VideoStation
python3 --version
vs38 check
```

Expect Python 3.11.x and `already pinned` for both the built-in tester and TMDB. Repeat **Test Connection** from step 1 and search for a real movie. If it still fails, check fresh denials and the validity of your TMDB key. Keep AppArmor enabled and avoid forcing system symlink changes.

## Undo and updates

Use the function from step 2. This restores the backed-up loaders only and leaves the system Python default unchanged. The original connection failure may return.

```sh
vs38 undo && sudo synopkg restart VideoStation
```

After package updates, start at step 1. Undo refuses to overwrite files whose contents have changed since the patch. If you enabled SSH just for this repair, return it to its previous setting.
