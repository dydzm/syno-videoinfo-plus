"""Build public release assets without embedding a personal key."""
import base64
import json
import io
from pathlib import Path
import tarfile

out = Path("dist")
out.mkdir(exist_ok=True)
version = Path("VERSION").read_text().strip()


def pack(folder):
    root = Path(folder)
    info = json.loads((root / "INFO").read_text())
    if folder == "plugin":
        assert info["version"] == version
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name in (["INFO", "loader.sh", "main.py"] if folder == "plugin" else ["INFO", "loader.sh"]):
            content = (root / name).read_bytes()
            h = tarfile.TarInfo(info["id"] + "/" + name)
            h.size = len(content)
            h.mode = 0o755 if name == "loader.sh" else 0o644
            tar.addfile(h, io.BytesIO(content))
    return data.getvalue()


archive = pack("plugin")
marker = b"VIDEO_IP_KEY_PLACEHOLDER_0000000"
assert archive.count(marker) == 1
html = Path("setup.html").read_text(encoding="utf8")
(out / "VideoInfoPlus-Setup.html").write_text(html.replace("@DATA@", base64.b64encode(archive).decode())
        .replace("@OFFSET@", str(archive.index(marker))).replace("@VERSION@", version), encoding="utf8")
(out / "org.wovex.MovieCheck.tar").write_bytes(pack("probe"))
