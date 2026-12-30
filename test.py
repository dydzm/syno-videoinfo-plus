import importlib.util
import base64
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile
import tempfile
from unittest.mock import patch

with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)/"VideoInfoPlus.zip"
    subprocess.run(["node","test-setup.cjs",str(path)],check=True)
    packaged = path.read_bytes()
for filename, raw in [("VideoInfoPlus.zip",packaged), ("MovieCheck.zip",Path("dist/MovieCheck.zip").read_bytes())]:
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(io.BytesIO(raw)) as t:
            assert t.testzip() is None
            assert t.namelist()[0] == Path(filename).stem+"/"
            for item in t.infolist():
                if item.is_dir():
                    continue
                assert len(Path(item.filename).parts)==2 and '..' not in item.filename
                f = Path(tmp)/item.filename
                f.parent.mkdir(exist_ok=True)
                f.write_bytes(t.read(item))
                f.chmod((item.external_attr >> 16) & 0o555)
        root = next(Path(tmp).iterdir())
        info = json.loads((root/"INFO").read_text())
        assert root.name == info["id"] == Path(filename).stem
        assert info["language"] and (root/info["entry_file"]).stat().st_mode & 0o111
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
