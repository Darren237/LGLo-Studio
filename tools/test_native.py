"""Only run the trusted examples and fixed test programs below."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os, subprocess, tempfile, json
from build import ROOT, BUILD
from compile import compile_file, frontend
from lower import CompileError

def verify_native():
    if not __debug__:
        raise RuntimeError('Assertions Python requises')
    frontend()
    scenarios = [
        ('test',None,[('41','42\n'),('-1','0\n'),('abc',3),('9223372036854775807',3)]),
        ('factorielle',None,[('','120\n')]),
        ('portees',None,[('','10 100\n')]),
        ('tests_valides',None,[('','0 1 3.5 vrai\n1 vrai\n2 vrai\n\n')]),
        ('retour',None,[('','1\n')]),
        ('types','var a : entier; var b : reel; var c : bool; lire(a,b,c); ecrire(a/2, a/b, c, a>=b, c==faux);',
         [('7 2 vrai','3 3.5 vrai vrai faux\n'),('-7 2 faux','-3 -3.5 faux faux vrai\n'),
          ('1 0 vrai',3),('2 3 peutetre',3),('1',3)]),
        ('ordre','var x:entier; fonction inc():entier debut x <-- x+1; retourne x; fin x <-- 0; ecrire(x,inc(),inc()*10+inc(),x);',
         [('', '0 1 23 3\n')]),
        ('boucle','var n : entier; var t : entier; lire(n); t <-- 0; tantque n > 0 faire t <-- t + n; n <-- n - 1; fin_tantque ecrire(t);',
         [('5','15\n'),('0','0\n')]),
        ('noninit','var x : entier; ecrire(x);',[('',3)]),
        ('promotion','fonction g(r:reel):reel debut retourne r/2; fin ecrire(g(5),009,1+2*3,(1+2)*3,2!=3,2<=3);',
         [('', '2.5 9 7 9 vrai vrai\n')]),
        ('vide','procedure p() debut fin p();',[('','')]),
        ('divzero','ecrire(1 / 0);','G02'),
        ('overflow','ecrire(9223372036854775808);','G01'),
        ('retour_incomplet',None,'Analyse interrompue'),
    ]
    def check(spec):
        name,body,examples=spec
        with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
            folder=Path(tmp)
            if body is None:
                src=ROOT/'examples'/(name+'.lglo')
            else:
                src=folder/(name+'.lglo')
                src.write_text('debut '+body+' fin',encoding='utf8')
            target=folder/('native.exe' if os.name=='nt' else 'native')
            if isinstance(examples,str):
                try:
                    compile_file(src,target)
                except CompileError as exc:
                    assert examples in str(exc) and not target.exists()
                    return [(name,'compile',examples)]
                raise AssertionError(name)
            compile_file(src,target)
            assert json.loads(target.with_suffix('.ir.json').read_text())['version']==1
            rows=[]
            for inp,expected in examples:
                r=subprocess.run([target],input=inp.encode(),capture_output=True,timeout=5)
                if isinstance(expected,int):
                    assert r.returncode==expected and b"erreur d'execution" in r.stderr,(name,r)
                else:
                    assert r.returncode==0 and r.stdout.decode().replace('\r\n','\n')==expected,(name,r)
                rows.append((name,inp,expected))
            return rows
    with ThreadPoolExecutor(max_workers=3) as pool:
        records=[r for group in pool.map(check,scenarios) for r in group]
    (BUILD/'native.json').write_text(json.dumps(records,indent=2),encoding='utf8')
    print("Natif OK :",len(records),"scénarios dont 3 refus de compilation")

if __name__=='__main__':
    verify_native()
