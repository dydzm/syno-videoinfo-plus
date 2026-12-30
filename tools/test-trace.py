"""Test the exact release ZIP with a temporary marker root in place of /tmp."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess

with TemporaryDirectory() as tmp, ZipFile("dist/UploadCheck.zip") as z:
    assert z.namelist()==["UploadCheck/","UploadCheck/INFO","UploadCheck/loader.sh"]
    assert z.testzip() is None
    assert json.loads(z.read("UploadCheck/INFO"))["id"] == "UploadCheck"
    assert z.getinfo("UploadCheck/loader.sh").external_attr >> 16 & 0o111
    z.extractall(tmp)
    entry=Path(tmp)/"UploadCheck/loader.sh"
    entry.write_text(entry.read_text().replace("/tmp/vip022.",tmp+"/vip022."))
    entry.chmod(0o755)
    for i in range(6):
        title="Parasite" if i==0 else "Private title"
        out=subprocess.check_output([str(entry),"--lang","krn","--input",json.dumps(dict(title=title))])
        assert bool(json.loads(out)["result"]) == (i==0)
    names=[p.name for p in Path(tmp).glob("vip022.*") if p.is_dir()]
    assert len(names)==4 and all("Private" not in n for n in names)
    assert sum("x-yes.info-yes.match-yes.lang-krn" in n for n in names)==1
    assert sum("match-no" in n for n in names)==3
    print("Upload marker and output tests passed")
