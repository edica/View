"""Resolve wheels in the GNOME SDK; verify PyPI metadata and lock exact hashes."""
import hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path
from email.parser import BytesParser
from urllib.request import urlopen
from urllib.parse import quote, urlsplit
def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def identity(p):
    if not re.fullmatch(r"[A-Za-z0-9_.+!-]+\.whl", p.name) or p.is_symlink():
        raise ValueError(f"Invalid wheel: {p.name}")
    with zipfile.ZipFile(p) as z:
        meta = [i for i in z.infolist() if i.filename.endswith(".dist-info/METADATA")]
        if len(meta) != 1 or meta[0].file_size > 4_000_000:
            raise ValueError("Invalid wheel metadata")
        m = BytesParser().parsebytes(z.read(meta[0]))
    n, v = re.sub(r"[-_.]+", "-", m["Name"]).lower(), m["Version"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", n) or not re.fullmatch(r"[A-Za-z0-9.!+_-]+", v):
        raise ValueError("Invalid package identity")
    return n, v
def lock_text(rows):
    return "".join(f"{r['name']}=={r['version']} --hash=sha256:{r['sha256']}\n" for r in rows)
def verify(root):
    rows = json.loads((root/"dependencies.json").read_text())["packages"]
    if not rows or len({r["name"] for r in rows}) != len(rows):
        raise ValueError("Empty or duplicate package lock")
    expected = set()
    for r in rows:
        filename = r["filename"]
        if not re.fullmatch(r"[A-Za-z0-9_.+!-]+\.whl", filename) or filename in expected:
            raise ValueError("Invalid wheel filename")
        p = root/"wheels"/filename
        expected.add(filename)
        if identity(p) != (r["name"], r["version"]) or digest(p) != r["sha256"]:
            raise ValueError(f"Wheel mismatch: {filename}")
    if {p.name for p in (root/"wheels").iterdir()} != expected or (root/"requirements.lock").read_text() != lock_text(rows):
        raise ValueError("Unexpected files or modified lock")
    print(f"Verified {len(rows)} wheels.")
def prepare(root):
    wheels = root/"wheels"
    wheels.mkdir()
    subprocess.run([sys.executable,"-I","-m","pip","--isolated","download","--disable-pip-version-check","--no-cache-dir","--index-url","https://pypi.org/simple","--only-binary=:all:","--dest",str(wheels),"-r",str(root/"requirements.txt"),"-r",str(root/"requirements-ocr.txt"),"-r",str(root/"requirements-translate.txt")],check=True)
    rows=[]
    for p in sorted(wheels.iterdir()):
        n,v=identity(p)
        with urlopen(f"https://pypi.org/pypi/{quote(n,safe='')}/{quote(v,safe='')}/json",timeout=60) as response:
            if urlsplit(response.geturl()).hostname != "pypi.org":
                raise ValueError("Unexpected PyPI redirect")
            data=json.load(response)
        candidates=[r for r in data["urls"] if r["filename"]==p.name and r["packagetype"]=="bdist_wheel" and not r.get("yanked")]
        if len(candidates)!=1:
            raise ValueError(f"Missing/yanked wheel: {p.name}")
        r=candidates[0]
        if urlsplit(r["url"]).scheme!="https" or urlsplit(r["url"]).hostname!="files.pythonhosted.org" or digest(p)!=r["digests"]["sha256"]:
            raise ValueError(f"PyPI mismatch: {p.name}")
        rows.append(dict(name=n,version=v,filename=p.name,sha256=digest(p),url=r["url"]))
    rows.sort(key=lambda r:r["name"])
    (root/"dependencies.json").write_text(json.dumps({"python":sys.version.split()[0],"packages":rows},indent=2)+"\n")
    (root/"requirements.lock").write_text(lock_text(rows))
    verify(root)
if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1] not in ("prepare","verify"):
        raise SystemExit("Usage: lock.py prepare|verify DIRECTORY")
    (prepare if sys.argv[1]=="prepare" else verify)(Path(sys.argv[2]).resolve())
