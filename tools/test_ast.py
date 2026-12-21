"""Check the typed AST against every existing regression case."""
import json
import subprocess
from build import ROOT, BUILD

def walk(n):
    yield n
    for child in n["children"]:
        yield from walk(child)

def verify_ast(exe, results):
    if not __debug__:
        raise RuntimeError("Assertions Python requises")
    kinds = set()
    for test in results:
        cmd = [str(exe), "--ast"]
        if "file" in test:
            cmd.append(test["file"])
        r = subprocess.run(cmd, cwd=ROOT, input=test["source"].encode(),
                           capture_output=True, timeout=10)
        assert r.returncode == test["code"], test["id"]
        if r.returncode:
            assert not r.stdout and r.stderr
            continue
        root = json.loads(r.stdout)
        assert root["kind"] == "Program"
        nodes = list(walk(root))
        decls = {n["ref"]:n for n in nodes if n["kind"] in
                 ("Parameter","Constant","Variable","Procedure","Function")}
        for n in nodes:
            kinds.add(n["kind"])
            assert n["type"] in ("entier","reel","bool","vide")
            span = n["span"]
            assert span[:2] <= span[2:] and min(span) > 0
            if n["kind"] in ("Identifier","Call"):
                declared = decls[n["ref"]]
                assert declared["text"] == n["text"] and declared["type"] == n["type"]
                assert span[:2] >= declared["span"][:2]
        if test["id"] == 2:
            (BUILD / "exemple.ast.json").write_text(json.dumps(root, indent=2)+"\n", encoding="utf8")
    assert len(kinds) == 18, kinds

    def parse(source):
        return json.loads(subprocess.check_output([str(exe), "--ast", "-"],
                          input=source.encode(), cwd=ROOT, timeout=5))
    sample = parse("debut ecrire(1+2*3, (1+2)*3, 7-5-1, 01.200, faux, 1+2.5); fin")
    a,b,c,d,e,f = sample["children"][0]["children"][0]["children"]
    assert a["text"] == "+" and a["children"][1]["text"] == "*"
    assert b["text"] == "*" and b["children"][0]["text"] == "+"
    assert c["children"][0]["text"] == "-"
    assert d["text"] == "01.200" and e["text"] == "faux" and f["type"] == "reel"
    sample = parse("debut var x:entier; procedure p() debut var x:entier; x <-- 2; fin x <-- 3; fin")
    refs = [n["ref"] for n in walk(sample) if n.get("text") == "x"]
    assert refs[0] == refs[-1] and refs[1] == refs[2] and refs[0] != refs[1]
    sample = parse("\ufeffdebut\r\n  ecrire(3);\r\nfin")
    assert next(n for n in walk(sample) if n["kind"]=="Literal")["span"] == [2,10,2,11]
    print("AST OK :",len(results),"entrées,",len(kinds),"sortes de nœuds, priorités, portées et positions")
