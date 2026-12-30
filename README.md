# VideoInfo Plus

[한국어 가이드](README.ko.md) · [Download beta](https://github.com/dydzm/syno-videoinfo-plus/releases) · [Changelog](CHANGELOG.md)

Look up movie, series and episode metadata from TMDB in Synology Video Station. DS video uses the library on your NAS. The installer runs locally and does not require a configuration server or an open port.

**Beta status** — Tested with local fixtures and simulated TMDB replies. Installation on Video Station 3.0.7-2512 and live API queries still need hardware verification. Requires a working Video Station installation with Python 3.6+ and HTTPS support. This plugin does not restore Video Station on unsupported DSM releases.

## Install

1. Download **VideoInfoPlus-Setup.html** from Releases. Open the file locally in a browser. The GitHub source ZIP is for developers.
2. Enter your own [TMDB v3 API key](https://www.themoviedb.org/settings/api). The offline installer validates its format and creates **VideoInfoPlus.zip**.
3. In Video Station open **Settings → Video Info Plugin → Add**, enter VideoInfoPlus, and select the unchanged ZIP.
4. Choose a library language and search for a real movie. The installation and connection checks use bundled examples and do not validate your API key.

**Protect your key.** The generated ZIP and installed main.py contain it in plain text. Only install on a trusted NAS. Never share the generated ZIP or commit it. Delete your downloaded ZIP after installation. For updates, rebuild from the new HTML. Searches send the key and search parameters to TMDB. The plugin does not read video files.

## Languages

The installer offers English and Korean. The plugin forwards 21 Video Station language preferences to TMDB. Titles, summaries and images depend on the translations available for each item. Missing or unrecognized language codes default to English.

Chinese (Simplified and Traditional), Czech, Danish, English, French, German, Hungarian, Italian, Japanese, Korean, Dutch, Norwegian, Polish, Portuguese (Brazil and Portugal), Russian, Spanish, Swedish, Turkish and Thai.

## Diagnose error 1003

If the built-in TMDB plugin also fails, look for a matching AppArmor denial at the upload timestamp. The native tester can depend on Python even when the submitted ZIP only uses shell. SSH tests under nobody do not reproduce the web runner’s AppArmor profile. [Check Python paths](tools/python-paths.sh) before changing anything. The script reports static loader references and resolved paths, without executing Python. Avoid sharing raw logs, which may contain API keys. Do not disable AppArmor or replace system symlinks.

Add **MovieCheck.zip** separately as MovieCheck. It serves one local movie example using only a shell. Remove it after testing. If only this probe succeeds, check Python availability, HTTPS modules and TV result handling. If both fail, inspect the [Video Station plugin tester](https://download.synology.com/download/Document/Software/DeveloperGuide/Package/VideoStation/All/enu/Synology_Video_Station_API_enu.pdf) and NAS execution permissions. Neither result identifies the cause by itself.

Report the DSM version, NAS model, Video Station version, probe outcome and error code/message only. Never post keys, HAR files, session cookies or personal ZIPs.

### If MovieCheck also returns 1003

Review [diagnose.sh](tools/diagnose.sh) and paste the whole script into a DSM administrator's SSH shell. It uses sudo to run as nobody. It creates temporary fixtures under /tmp, tests direct shell execution and the built-in Synology tester for English and Korean, then cleans up. No installation, network, Python, API key or permanent permission changes are required. This test uses a temporary directory so its permissions may differ from the upload path.

- **original** matches the MovieCheck title. **fixed** returns a single sample regardless of arguments. Neither is installed.
- **called=yes** indicates the loader recorded a call. **unconfirmed** can also mean a restricted marker write. Read the tester JSON as well as its exit status.
- If both pass, the upload context still needs investigation. If both fail, keep the error message. Redact private paths or identifiers before sharing. Do not post credentials or full logs.

### Native tests pass but the web upload still fails

Try **UploadCheck.zip** once, unchanged, in Video Station under the name UploadCheck. Remove it immediately if accepted. It uses MovieCheck's exact response logic. On invocation it tries to create private, empty directories in /tmp (up to four in sequential runs). Names contain the path category, executable flag, INFO readability, sample match, language group and a random suffix. No actual path, query text, credentials or network calls.

In a NAS SSH session run `ls -d /tmp/vip022.loc-* 2>/dev/null || echo NO_MARKER`. A marker confirms execution. NO_MARKER may also mean that temporary writes are restricted or isolated. After reviewing the names, remove the probe's empty markers with `sudo -u nobody sh -c 'rmdir /tmp/vip022.loc-*.????????'`. The probe does not modify existing files or package settings.

## Build and release

Run from the repository root with Python 3.9+ and Node 20+.

```sh
python3 build.py
python3 test.py
node test-setup.cjs
```

Only the offline HTML installer and shell diagnostics in `dist/` are public assets. Update VERSION, plugin/INFO and CHANGELOG.md together. Update RELEASE.md and push a matching vX.Y.Z tag or start a main commit message with [prerelease] followed by a space for a GitHub Actions prerelease. Review the artifacts before promoting a stable release. Tests use local fixtures and mocked TMDB responses.

## Credits

Inspired by [C5H12O5/syno-videoinfo-plugin v1.3.8](https://github.com/C5H12O5/syno-videoinfo-plugin/tree/v1.3.8). This independent Apache-2.0 project focuses on TMDB. The original multi-source configuration server is not included.

This product uses the TMDB API but is not endorsed or certified by TMDB. Follow [TMDB terms](https://www.themoviedb.org/api-terms-of-use) for your use case. Not affiliated with Synology.

## Optional DSM 7.1 repair for a replaced system Python link

[vs_python38.py](tools/vs_python38.py) is for a specific configuration where the administrator previously used /volume1/@appstore/python311/bin/python3.11 as the system default, DSM Python 3.8 is intact, and Video Station is denied access to that package. It is not part of normal installation. Changing the default affects other unqualified python3 calls. Inspect the source before running as administrator. No AppArmor policy changes are made.

Run with `sudo /usr/bin/python3.8 -I -B vs_python38.py check` first. Only after CHECK OK, use `apply` to back up and pin supported tester, TMDB and optional installed VideoInfoPlus loaders, then restore the verified previous 3.11 target. Backups are in /root/vs-python38-backups. Mode `undo` restores only loaders. Package updates may replace the changes. Test a real lookup in Video Station. Mock tests do not establish DSM compatibility.
