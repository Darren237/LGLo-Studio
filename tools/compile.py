"""LGLo compiler driver. Never executes the compiled program."""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path
from build import ROOT, BUILD, EXE, build, tool
from lower import Lower, CompileError
from emit_c import generate

def frontend():
    path=BUILD/EXE
    inputs=list((ROOT/'src').glob('*'))+[ROOT/'tools/build.py']
    if not path.exists() or any(p.stat().st_mtime_ns>path.stat().st_mtime_ns for p in inputs):
        return build()
    return path

def compile_file(source, destination):
    if source.suffix.lower()!='.lglo' or not source.is_file():
        raise CompileError('Fichier .lglo introuvable : '+str(source))
    destination=destination.resolve()
    if destination.suffix.lower() not in ('','.exe'):
        raise CompileError('Utiliser un nom sans extension ou .exe.')
    if destination==source.resolve() or destination== (BUILD/EXE).resolve():
        raise CompileError('Choisir une destination distincte.')
    proc=subprocess.run([frontend(),'--ast',source],capture_output=True,timeout=30)
    if proc.returncode:
        raise CompileError(proc.stderr.decode('utf8',errors='replace').strip()+'\nAnalyse interrompue, aucun nouveau programme généré.')
    tree=json.loads(proc.stdout)
    ir=Lower().program(tree)
    code=generate(ir)
    for other in (destination, destination.with_suffix('.c'),destination.with_suffix('.ast.json'),destination.with_suffix('.ir.json')):
        if other.exists() and BUILD.resolve() not in other.parents:
            raise CompileError('Fichier déjà existant hors du répertoire build : '+str(other))
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        temp=Path(tmp)
        c=temp/'program.c'
        c.write_text(code,encoding='utf8')
        target=temp/EXE
        subprocess.run([tool('CC','gcc'),'-std=c11','-Wall','-Wextra','-Werror','-O2',
                        str(c),'-o',str(target)],check=True, timeout=90)
        for ext,obj in [('ast',tree),('ir',ir)]:
            (temp/ext).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
        for name,ext in [('ast','.ast.json'),('ir','.ir.json'),('program.c','.c')]:
            os.replace(temp/name,destination.with_suffix(ext))
        os.replace(target,destination)
    return destination

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='LGLo vers exécutable natif')
    parser.add_argument('source',type=Path)
    parser.add_argument('-o','--output',type=Path)
    args=parser.parse_args()
    dest=args.output or BUILD/'programs'/args.source.stem
    if os.name=='nt' and not dest.suffix:
        dest=Path(str(dest)+'.exe')
    try:
        print('Programme compilé :',compile_file(args.source,dest))
    except (CompileError,OSError,subprocess.SubprocessError,RecursionError) as e:
        sys.exit(str(e))
