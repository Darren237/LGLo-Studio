"""Generate GCC C11 with lexical links for nested subprograms."""
from build import ROOT

TYPES={'entier':'int64_t','reel':'double','bool':'bool','vide':'void'}

def generate(ir):
    symbols=ir['symbols']
    routines={f['id']:f for f in ir['functions']}
    out=[(ROOT/'src/runtime.h').read_text(encoding='utf8')]
    emit=out.append

    def signature(f):
        if not f['parent']:
            return 'int main(void)'
        args=['struct frame_'+f['parent']+' *up']
        args.extend(TYPES[symbols[p]['type']]+' arg_'+p for p in f['params'])
        return TYPES[f['result']]+' fn_'+f['id']+'('+', '.join(args)+')'

    for f in routines.values():
        emit('struct frame_'+f['id']+' {')
        if f['parent']:
            emit('    struct frame_'+f['parent']+' *up;')
        else:
            emit('    char reserved;')
        for s in f['locals']:
            emit('    '+TYPES[symbols[s]['type']]+' '+s+'; bool set_'+s+';')
        emit('};')
        emit(signature(f)+';')

    for f in routines.values():
        def owner(dest):
            name=f['id']
            path='(&frame)'
            while name!=dest:
                name=routines[name]['parent']
                path+='->up'
            return path
        emit('\n'+signature(f)+' {')
        emit('    struct frame_'+f['id']+' frame = {0};')
        emit('    (void)frame;')
        if f['parent']:
            emit('    frame.up = up;')
        for s in f['params']:
            emit(f'    frame.{s} = arg_{s}; frame.set_{s} = true;')
        temps={}
        for ins in f['code']:
            op,args=ins['op'],ins['args']
            at='"'+ins['at']+'"'
            def line(text):
                emit('    '+text+';')
            def result(value):
                if 'dest' in ins:
                    temps[ins['dest']]=ins['type']
                    line(TYPES[ins['type']]+' '+ins['dest']+' = '+value)
                else:
                    line(value)
            if op=='literal':
                result(args[0])
            elif op in ('load','store','read'):
                s=args[0]
                symbol=symbols[s]
                ptr=owner(symbol['owner'])+'->'
                if op=='load':
                    line(f'if (!{ptr}set_{s}) fail({at}, "variable non initialisee : {symbol["name"]}")')
                    result(ptr+s)
                else:
                    value=args[1] if op=='store' else 'read_'+symbol['type']+'('+at+')'
                    line(ptr+s+' = '+value)
                    line(ptr+'set_'+s+' = true')
            elif op=='binary':
                operator,a,b=args
                if operator in ('+','-','*','/'):
                    name='integer_op' if ins['type']=='entier' else 'real_op'
                    result(f"{name}('{operator}', {a}, {b}, {at})")
                else:
                    result(f'{a} {operator} {b}')
            elif op=='call':
                link=owner(routines[args[0]]['parent'])
                result('fn_'+args[0]+'('+', '.join([link,*args[1:]])+')')
            elif op=='write':
                for i,v in enumerate(args):
                    if i: line("putchar(' ')")
                    if temps[v]=='bool':
                        line(f'fputs({v} ? "vrai" : "faux", stdout)')
                    elif temps[v]=='entier':
                        line(f'printf("%" PRId64, {v})')
                    else:
                        line(f'printf("%.15g", {v})')
                line(r"putchar('\n')")
                line('if (getenv("LGLO_INTERACTIVE")) fflush(stdout)')
            elif op=='return': line('return '+args[0])
            elif op=='unless': line(f'if (!{args[0]}) goto {args[1]}')
            elif op=='jump': line('goto '+args[0])
            elif op=='label': emit(args[0]+': ;')
            else: raise ValueError(op)
        if not f['parent']: line('return 0')
        emit('}')
    return '\n'.join(out)+'\n'
