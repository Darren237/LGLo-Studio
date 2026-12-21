![LGLo Studio — French syntax. Native code.](docs/assets/banner.svg)

[Français](README.fr.md) · [Architecture](docs/Architecture.md) · [Language guide (FR)](docs/Langage.md) · [Release notes](CHANGELOG.md)

# LGLo Studio

[![Windows CI](https://github.com/Darren237/LGLo-Studio/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/Darren237/LGLo-Studio/actions/workflows/quality.yml) · [Downloads](https://github.com/Darren237/LGLo-Studio/releases)

LGLo Studio is a local IDE and compiler for a small language with French keywords. Write a recursive function, inspect its syntax tree, and follow the same program through intermediate instructions and C to a native Windows executable.

I built LGLo as a formal languages project and extended it with a native compiler and a browser-based development environment. **[Darren Mpacko Ngole](https://github.com/Darren237)**

![A recursive factorial function, its syntax tree and the result 120](docs/Studio.png)

## Try it in two minutes

1. Open [factorielle.lglo](examples/factorielle.lglo). Select a node in **AST** to jump to its source. Switch to **IR** and **C** to see how recursion is translated.
2. Press **F5**. The console prints **120**. Select **.exe** to download the Windows program.
3. Open [somme.lglo](examples/somme.lglo). Run it, enter **8** and **13** separately and check that the console prints **21**.

~~~text
debut
    var premier, second : entier;
    lire(premier);
    lire(second);
    ecrire(premier + second);
fin
~~~

[Interactive console](docs/Studio-console.png) · [Light theme](docs/Studio-clair.png) · [Studio guide (FR)](docs/Studio.md)

## Run on Windows x64

**From the Windows archive** — Extract the entire archive into a writable folder. Install Python 3.10+ and GCC with C11 support (tested with MSYS2 UCRT64). Run **LGLo Studio.cmd** and keep its window open. The archive includes the editor and LGLo front end.

**From a Git checkout** — Also install Flex 2.6.4, Bison 3.7.4+ and Node.js 22 with npm. Run these commands from the repository root in PowerShell. Stop if any command fails.

~~~powershell
npm.cmd ci --prefix studio
npm.cmd run build --prefix studio
python tools/build.py
python tools/studio.py
~~~

The server listens on `127.0.0.1:47321` by default. **Run trusted programs only.** Generated executables run with your account permissions. Drafts are stored in the browser. Use **Ctrl + S** to download a source file.

## Use the compiler directly

~~~powershell
python tools/compile.py examples/factorielle.lglo
if ($LASTEXITCODE -eq 0) { .\build\programs\factorielle.exe }
~~~

Inspect the matching `.ast.json`, `.ir.json` and `.c` files in `build/programs/`. An earlier successful build can survive a failed compilation. Always check the exit code.

[Compiler pipeline](docs/Architecture.md)

## Verification

| Local Windows checks for 0.5.0 | Coverage |
| --- | --- |
| 97 front-end cases | Lexing, parsing, diagnostics, scopes and AST positions |
| 22 native scenarios | Generated code, runtime errors and expected compilation failures |
| 8 Studio tests | Input, cancellation, resource limits and invalid requests |
| Edge walkthrough | Extracted bundle, downloads, editing and interactive execution |

[Reproduce the checks](docs/Verification.md) · [Design details (FR)](docs/Phase-3.md) · [Validation report (FR)](docs/Phase-5.md)

## Rights

No open-source license has been selected for the original project. See [rights and dependencies](NOTICE.md) and the [third-party notices](studio/THIRD-PARTY.txt).
