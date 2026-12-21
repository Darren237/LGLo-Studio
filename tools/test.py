"""Regression suite. A build failure always prevents execution."""
from build import ROOT, BUILD, build
import json
import re
import subprocess
import sys
from collections import Counter

cases = json.loads((ROOT / "tests/audit.json").read_text(encoding="utf8"))

def add(name, source, diagnostics="", locations="", file=None, status=None):
    test = dict(id=len(cases) + 1, name=name, source=source, group="Consolidation",
                diagnostics=diagnostics.split(), locations=locations.split(),
                code=int(bool(diagnostics)) if status is None else status)
    if file:
        test["file"] = file
    cases.append(test)

add("Démo complète", "", file="examples/test.lglo")
add("Exemple valide", "", file="examples/tests_valides.lglo")
add("Exemple invalide", "", "T11 T09 T03 T01 T06 T07 T08",
    "7:9 12:9 16:5 17:5 18:5 19:13 20:8", file="examples/tests_semantiques.lglo")
add("Ancien exemple incomplet", "debut\n    var x, y : entier\n    \nfin\n", "S01", "4:1")
add("UTF-8 et CRLF", "\ufeffdebut\r\n\t@ ;\r\nfin", "L01", "2:2")
add("Deux caractères invalides", "debut é@ fin", "L01 L01", "1:7 1:8")
add("Commentaires et CR seul", "debut // note\r  x <-- 1;\rfin", "T01", "2:3")
add("Erreur en fin de fichier", "debut\n", "S01", "2:1")
add("Fichier vide", "", "S01", "1:1")
add("Pas de cascade arithmétique", "debut ecrire(x + 1); fin", "T01", "1:14")
add("Deux erreurs syntaxiques", "debut\necrire(,);\necrire(,);\nfin", "S01 S01", "2:8 3:8")
add("Reprise après une déclaration", "debut var : entier;\nx <-- 1;\nfin", "S01 T01", "1:11 2:1")
add("Reprise après une lecture", "debut lire();\necrire(inconnu);\nfin", "S01 T01", "1:12 2:8")
add("Position de la deuxième variable", "debut var a, a : entier; fin", "T02", "1:14")
add("Retour de secours", "debut fonction f(b:bool):entier debut si b alors retourne 1; fin_si retourne 0; fin fin")
add("Retour interne insuffisant", "debut fonction f():entier debut fonction g():entier debut retourne 1; fin fin fin", "T10", "1:16")
add("Portées imbriquées", "debut fonction f():bool debut procedure p() debut fin retourne vrai; fin fin")
add("Mauvais type après procédure interne", "debut fonction f():bool debut procedure p() debut fin retourne 2; fin fin", "T11")
add("Double retour conditionnel", "debut fonction f(b:bool):entier debut si b alors retourne 1; fin_si si b alors retourne 2; fin_si fin fin", "T10")
add("Paramètre et argument distincts", "debut procedure p(x:entier,y:reel) debut fin\np(2, faux); fin", "T07", "2:6")
add("Sortie booléenne", "debut ecrire(vrai != faux); fin")
add("Un commentaire ne vaut pas un retour", "debut fonction f():entier debut // retourne 1;\nfin fin", "T10")
add("Fichier absent", "", file="build/absent-ne-pas-creer.lglo", status=2)
add("Démonstration du retour", "", file="examples/retour.lglo")
add("Démonstration du diagnostic", "", "T10", file="examples/retour_incomplet.lglo")

def main():
    exe = build()
    results = []
    for c in cases:
        cmd = [str(exe)]
        if "file" in c:
            cmd.append(c["file"])
        proc = subprocess.run(cmd, cwd=ROOT, input=c["source"].encode(),
                              capture_output=True, timeout=10)
        stderr = proc.stderr.decode("utf8", errors="replace")
        stdout = proc.stdout.decode("utf8", errors="replace")
        seen = re.findall(r":(\d+:\d+): erreur \S+ \[([LST]\d+)\]", stderr)
        matches = (proc.returncode == c["code"] and
                   [code for _, code in seen] == c["diagnostics"] and
                   (not c.get("locations") or [p for p, _ in seen] == c["locations"]) and
                   (not stdout if c["code"] else "réussie" in stdout and not stderr))
        results.append({**c, "actual":proc.returncode, "stderr":stderr,
                        "stdout":stdout, "passed":matches})
        if not matches:
            print("ECHEC", c["id"], c["name"], c["diagnostics"], stderr[:500])
    output = json.dumps(results, ensure_ascii=False, indent=2)
    (BUILD / "results.json").write_text(output, encoding="utf8")
    passed = sum(r["passed"] for r in results)
    print(f"{passed}/{len(cases)} tests OK", dict(Counter(r["group"] for r in results if r["passed"])))
    if passed != len(cases): return 1
    from test_ast import verify_ast
    verify_ast(exe, results)
    from test_native import verify_native
    verify_native()
    return 0

if __name__ == "__main__":
    sys.exit(main())
