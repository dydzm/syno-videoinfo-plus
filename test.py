import importlib.util
import base64
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
from unittest.mock import patch

html = Path("dist/VideoInfoPlus-Setup.html").read_text(encoding="utf-8")
data = bytearray(base64.b64decode(re.search("atob[(]'([^']+)", html)[1]))
pos = int(re.search(r"encode\(key\),([0-9]+)", html)[1])
assert data[pos:pos+32] == b"VIDEO_IP_KEY_PLACEHOLDER_0000000"
data[pos:pos+32] = b"1"*32
for raw in [data, Path("dist/org.wovex.MovieCheck.tar").read_bytes()]:
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(raw)) as t:
            for item in t:
                assert item.isfile() and len(Path(item.name).parts)==2 and '..' not in item.name
                f = Path(tmp)/item.name
                f.parent.mkdir(exist_ok=True)
                f.write_bytes(t.extractfile(item).read())
                f.chmod(item.mode & 0o555)
        root = next(Path(tmp).iterdir())
        info = json.loads((root/"INFO").read_text())
        assert root.name == info["id"]
        for kind, inp in info["test_example"].items():
            for lang in info.get("language", ["krn"]):
                cmd = ["/bin/bash",str(root/"loader.sh"),"--type",kind,"--lang",lang,"--input",
                       json.dumps(inp),"--limit","1","--allowguess","false"]
                d = json.loads(subprocess.check_output(cmd,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"},cwd="/",timeout=10))
                assert d["success"] and d["result"][0]["title"] == inp["title"]
                print(root.name, kind, lang, "ok")
spec = importlib.util.spec_from_file_location("app", "plugin/main.py")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
app.KEY = '1'*32
def mock(path, lang, deadline, **params):
    assert lang == expected
    if path.startswith("search/"):
        assert params["query"] == "영화 & TV"
        return {"results":[{"id":123}]}
    if "/episode/" in path:
        return dict(name="첫 회", air_date="2024-01-01", season_number=1, episode_number=1)
    return dict(name="작품", overview="줄거리", first_air_date="2024-01-01",poster_path="/a.jpg")
with patch.object(app,"fetch",mock):
    assert len(app.LANG) == 21 and set(app.LANG) == set(app.INFO["language"])
    for code, expected in app.LANG.items():
        app.run(["--type","movie","--lang",code,"--input",json.dumps(dict(title="영화 & TV"))])
    expected="en-US"
    for kind in app.INFO["test_example"]:
        r=app.run(["--type",kind,"--input",json.dumps(dict(title="영화 & TV",season=1,episode=1))])[0]
        assert r["title"]=="작품"
        if kind=="tvshow_episode":
            assert r["tagline"]=="첫 회" and r["extra"][app.PID]["tvshow"]["summary"]=="줄거리"
        print("mock",kind,"ok")
