"""Build local source and Windows archives from explicit project paths."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import json
import hashlib
import sys

from build import ROOT
from compile import frontend


VERSION = json.loads((ROOT / "studio/package.json").read_text(encoding="utf8"))["version"]


def bundle(output, kind, entries):
    path = output / f"LGLo-Studio-{VERSION}-{kind}.zip"
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        for entry in entries:
            base = ROOT / entry
            if not base.exists():
                raise FileNotFoundError(base)
            files = sorted(base.rglob("*")) if base.is_dir() else [base]
            for p in files:
                if p.is_dir() or "__pycache__" in p.parts or p.suffix == ".pyc":
                    continue
                dest = p.relative_to(ROOT)
                if kind == "Windows-x64" and p.name == "Windows.txt":
                    dest = Path("LIRE-MOI.txt")
                archive.write(p, Path("LGLo") / dest)
    with ZipFile(path) as archive:
        if archive.testzip() or "LGLo/studio/dist/index.html" not in archive.namelist():
            raise RuntimeError("Archive invalide")
    print(path.name)
    return hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT/"artifacts")
    output = parser.parse_args().output.resolve()
    output.mkdir(exist_ok=True, parents=True)
    sums = []
    def package(kind, entries):
        sums.append(bundle(output, kind, entries))
    shared = ["NOTICE.md","licenses/native","studio/dist","studio/THIRD-PARTY.txt","examples","LGLo Studio.cmd"]
    if sys.platform == "win32":
        frontend()
        tools = ["studio","live","build","compile","emit_c","lower"]
        package("Windows-x64",shared+["tools/"+name+".py" for name in tools]+[
            "src/runtime.h","build/lglo.exe","docs/Windows.txt","docs/Studio.md","docs/Langage.md"])
    package("Sources",shared+[".github",".gitattributes","README.fr.md","CHANGELOG.md","src","tools","tests","docs","studio/src","studio/public",
        "studio/index.html","studio/tsconfig.json","studio/package.json","studio/package-lock.json",
        ".gitignore","build.ps1","compile.ps1","run-tests.ps1","Demo.cmd","README.md"])
    (output / "SHA256SUMS").write_text("\n".join(sums)+"\n", encoding="utf8")
