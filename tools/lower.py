"""Convert a checked LGLo AST into typed, three-address instructions."""
import math

class CompileError(Exception):
    pass

def key(node):
    return 's' + node['ref'].replace(':', '_')

def location(node):
    return ':'.join(map(str,node['span'][:2]))

class Lower:
    def __init__(self):
        self.functions = []
        self.symbols = {}

    def program(self, tree):
        self.routine('main', None, 'vide', [], tree['children'][0])
        return {'version':1, 'symbols':self.symbols, 'functions':self.functions}

    def routine(self, ident, parent, result, params, body):
        fn = dict(id=ident,parent=parent,result=result,params=[],locals=[],code=[])
        self.functions.append(fn)
        for param in params:
            fn['params'].append(key(param))
            self.bind(fn, param)
        for n in body['children']:
            if n['kind'] in ('Function','Procedure'):
                self.routine(key(n),ident,n['type'],n['children'][:-1],n['children'][-1])
            elif n['kind']=='Variables':
                for child in n['children']:
                    self.bind(fn, child)
            elif n['kind']=='Constant':
                self.bind(fn,n)
                self.emit(fn,n,'store',key(n),self.expr(fn,n['children'][0]))
            else:
                self.statement(fn,n)

    def bind(self, fn, n):
        self.symbols[key(n)] = dict(owner=fn['id'],type=n['type'],name=n['text'])
        fn['locals'].append(key(n))

    def emit(self, fn, n, op, *args, result=None):
        ins = dict(op=op,args=list(args),at=location(n))
        if result:
            ins.update(dest='t'+str(len(fn['code'])),type=result)
        fn['code'].append(ins)
        return ins.get('dest')

    def expr(self, fn, n):
        kind,children,ty=n['kind'],n['children'],n['type']
        if kind=='Literal':
            raw=n['text']
            if ty=='entier':
                raw=raw.lstrip('0') or '0'
                if len(raw)>19 or int(raw)>2**63-1:
                    raise CompileError(location(n)+' [G01] Entier hors plage.')
            elif ty=='reel':
                if not math.isfinite(float(raw)):
                    raise CompileError(location(n)+' [G01] Réel hors plage.')
                raw=repr(float(raw))
            else:
                raw='1' if raw=='vrai' else '0'
            return self.emit(fn,n,'literal',raw,result=ty)
        if kind=='Identifier':
            return self.emit(fn,n,'load',key(n),result=ty)
        if kind=='Call':
            args=[self.expr(fn,x) for x in children]
            return self.emit(fn,n,'call',key(n),*args,result=ty if ty!='vide' else None)
        if kind=='Binary':
            left,right=children
            if n['text']=='/' and right['kind']=='Literal' and not right['text'].strip('0.'):
                raise CompileError(location(right)+' [G02] Division par zéro.')
            a=self.expr(fn,left)
            b=self.expr(fn,right)
            return self.emit(fn,n,'binary',n['text'],a,b,result=ty)
        raise CompileError('Expression inconnue : '+kind)

    def statement(self, fn, n):
        kind,children=n['kind'],n['children']
        if kind=='Assign':
            self.emit(fn,n,'store',key(children[0]),self.expr(fn,children[1]))
        elif kind=='Read':
            for x in children:
                self.emit(fn,x,'read',key(x))
        elif kind=='Write':
            values=[self.expr(fn,x) for x in children]
            self.emit(fn,n,'write',*values)
        elif kind=='Call':
            self.expr(fn,n)
        elif kind=='Return':
            self.emit(fn,n,'return',self.expr(fn,children[0]))
        elif kind in ('If','While'):
            label='L'+str(len(fn['code']))
            if kind=='While':
                self.emit(fn,n,'label',label)
            cond=self.expr(fn,children[0])
            self.emit(fn,n,'unless',cond,label+'end')
            for child in children[1]['children']:
                self.statement(fn,child)
            if kind=='While':
                self.emit(fn,n,'jump',label)
            self.emit(fn,n,'label',label+'end')
        else:
            raise CompileError('Instruction inconnue : '+kind)
