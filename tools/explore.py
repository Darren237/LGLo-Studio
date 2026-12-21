"""Create an offline AST explorer from the project's examples."""
import json, subprocess
from build import ROOT
from compile import frontend

def create():
    parser = frontend()
    entries = []
    for name in ('factorielle','test','tests_valides','portees','retour'):
        source=ROOT/'examples'/(name+'.lglo')
        tree=json.loads(subprocess.check_output([parser,'--ast',source],timeout=10))
        entries.append(dict(file=source.name,code=source.read_text(encoding='utf8'),tree=tree))
    page=(ROOT/'tools/viewer.html').read_text(encoding='utf8')
    payload=json.dumps(entries,ensure_ascii=False).replace('<',r'\u003c')
    (ROOT/'docs/Explorateur.html').write_text(page.replace('/*EXAMPLES*/[]',payload),encoding='utf8')
    print('OK docs/Explorateur.html')

if __name__=='__main__':
    create()
