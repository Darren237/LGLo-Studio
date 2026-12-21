"""Build in a fresh directory, then publish only a successful build."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
EXE = "lglo.exe" if os.name == "nt" else "lglo"

def tool(key, default):
    configured = os.getenv(key)
    if configured:
        found = shutil.which(configured)
        if not found:
            raise SystemExit(f"{key} introuvable : {configured}")
        return found
    for name in (default, "win_" + default):
        if path := shutil.which(name):
            return path
    fallback = Path("C:/flex_bison") / (default + ".exe")
    if os.name == "nt" and fallback.is_file():
        return str(fallback)
    raise SystemExit(f"Installer {default} ou définir {key}.")

def build():
    bison, flex, cc = tool("BISON", "bison"), tool("FLEX", "flex"), tool("CC", "gcc")
    BUILD.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        for src in (ROOT / "src").iterdir():
            if src.suffix in {".c", ".h", ".l", ".y"}:
                shutil.copyfile(src, work / src.name)
        commands = [
            [bison, "-Wall", "-Werror=conflicts-sr", "-Werror=conflicts-rr",
             "-v", "-d", "-o", "lglo.tab.c", "lglo.y"],
            [flex, "-o", "lex.yy.c", "lglo.l"],
            [cc, "-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2",
             "main.c", "ast.c", "memory.c", "diagnostics.c", "semantics.c",
             "lglo.tab.c", "lex.yy.c", "-o", EXE]
        ]
        for command in commands:
            subprocess.run(command, cwd=work, check=True, timeout=120)
        for file in ("lglo.output", EXE):
            os.replace(work / file, BUILD / file)
    print("OK", BUILD / EXE, flush=True)
    return BUILD / EXE

if __name__ == "__main__":
    try:
        build()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
