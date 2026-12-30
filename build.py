"""Build ZIP plugins with matching filename, directory and INFO identifier."""
import base64
import io
import json
from pathlib import Path
import zipfile

out = Path("dist")
out.mkdir(exist_ok=True)
version = Path("VERSION").read_text().strip()


def pack(folder):
    root = Path(folder)
    info = json.loads((root / "INFO").read_text())
    assert info["version"] == version
    data = io.BytesIO()
    prefix = info["id"] + "/"
    names = ["INFO", "loader.sh"]
    if folder == "plugin":
        names.append("main.py")
    with zipfile.ZipFile(data, "w") as z:
        for name in [""] + names:
            h = zipfile.ZipInfo(prefix + name, (2026, 1, 1, 0, 0, 0))
            h.create_system = 3
            h.external_attr = (0o40755 << 16 | 16) if not name else (
                (0o100755 if name == "loader.sh" else 0o100644) << 16)
            # Only main.py needs a fixed byte offset for local key insertion.
            h.compress_type = zipfile.ZIP_STORED if name in ("", "main.py") else zipfile.ZIP_DEFLATED
            z.writestr(h, (root / name).read_bytes() if name else b"")
    return data.getvalue()


archive = pack("plugin")
marker = b"VIDEO_IP_KEY_PLACEHOLDER_0000000"
assert archive.count(marker) == 1
source = Path("plugin/main.py").read_bytes()
start = archive.index(source)
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    last = z.infolist()[-1]
    assert last.filename.endswith("/main.py") and not last.extra and not last.comment
    local_crc = last.header_offset + 14
    central_crc = len(archive) - 22 - 46 - len(last.filename) + 16
    for offset in (local_crc, central_crc):
        assert int.from_bytes(archive[offset:offset+4], "little") == last.CRC
html = Path("setup.html").read_text(encoding="utf8")
values = dict(DATA=base64.b64encode(archive).decode(), OFFSET=archive.index(marker),
              START=start, END=start+len(source), LCRC=local_crc, CCRC=central_crc, VERSION=version)
for name, value in values.items():
    html = html.replace("@" + name + "@", str(value))
(out / "VideoInfoPlus-Setup.html").write_text(html, encoding="utf8")
(out / "MovieCheck.zip").write_bytes(pack("probe"))
(out / "UploadCheck.zip").write_bytes(pack("trace"))
