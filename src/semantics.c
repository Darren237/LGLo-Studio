#include "lglo.h"
#include <string.h>

/* A declaration belongs to its enclosing scope. Parameters belong to the body. */
typedef struct Symbol {
    const char *name;
    Kind kind;
    DataType type;
    List params;
    Location loc;
    struct Symbol *next;
} Symbol;
typedef struct Scope {
    struct Scope *parent;
    Symbol *locals;
    const char *name;
    DataType result;
    Location loc;
} Scope;

static Scope global;
static Scope *current = &global;

static const char *type_name(DataType type) {
    static const char *labels[] = {"entier", "reel", "bool", "vide", "invalide"};
    return labels[type];
}

static bool accepts(DataType expected, DataType actual) {
    return expected == TYPE_ERROR || actual == TYPE_ERROR || expected == actual ||
           (expected == TYPE_REAL && actual == TYPE_INT);
}

List append(List list, const char *name, DataType type, Location loc) {
    Item *item = allocate(sizeof *item);
    *item = (Item){name, type, loc, NULL};
    if (list.last) list.last->next = item;
    else list.first = item;
    list.last = item;
    list.count++;
    return list;
}

static Symbol *local(Scope *scope, const char *name) {
    for (Symbol *s = scope->locals; s; s = s->next)
        if (!strcmp(s->name, name)) return s;
    return NULL;
}

static Symbol *lookup(const char *name, Location loc) {
    for (Scope *scope = current; scope; scope = scope->parent) {
        Symbol *s = local(scope, name);
        if (s) return s;
    }
    diagnostic(loc, "T01", "Identificateur non déclaré : '%s'.", name);
    return NULL;
}

static Symbol *insert(const char *name, Kind kind, DataType type, Location loc) {
    if (local(current, name)) {
        diagnostic(loc, "T02", "'%s' est déjà déclaré dans cette portée.", name);
        return NULL;
    }
    Symbol *s = allocate(sizeof *s);
    *s = (Symbol){name, kind, type, {0}, loc, current->locals};
    current->locals = s;
    return s;
}

void declare(const char *name, Kind kind, DataType type, Location loc) {
    insert(name, kind, type, loc);
}

void variables(List names, DataType type) {
    for (Item *i = names.first; i; i = i->next) declare(i->name, VARIABLE, type, i->loc);
}

void open_subprogram(const char *name, DataType type, List params, Location loc) {
    Symbol *s = insert(name, type == TYPE_VOID ? PROCEDURE : FUNCTION, type, loc);
    if (s) s->params = params;
    Scope *child = allocate(sizeof *child);
    *child = (Scope){current, NULL, name, type, loc};
    current = child;
    for (Item *p = params.first; p; p = p->next)
        declare(p->name, PARAMETER, p->type, p->loc);
}

void close_subprogram(bool returns) {
    if (current->result != TYPE_VOID && !returns)
        diagnostic(current->loc, "T10", "Un chemin de la fonction '%s' peut atteindre la fin sans retourner de valeur.", current->name);
    current = current->parent;
}

void check_return(DataType type, Location loc) {
    if (current == &global)
        diagnostic(loc, "T09", "'retourne' hors fonction.");
    else if (current->result == TYPE_VOID)
        diagnostic(loc, "T09", "Une procédure ne retourne pas de valeur.");
    else if (!accepts(current->result, type))
        diagnostic(loc, "T11", "Retour de '%s' : %s attendu, %s reçu.",
                   current->name, type_name(current->result), type_name(type));
}

static Symbol *target(const char *name, Location loc) {
    Symbol *s = lookup(name, loc);
    if (s && s->kind != VARIABLE && s->kind != PARAMETER) {
        diagnostic(loc, "T03", "Modification interdite pour '%s' (%s).", name,
                   s->kind == CONSTANT ? "constante" : "sous-programme");
        return NULL;
    }
    return s;
}

void assignment(const char *name, DataType type, Location loc) {
    Symbol *s = target(name, loc);
    if (s && !accepts(s->type, type))
        diagnostic(loc, "T04", "Affectation à '%s' : %s attendu, %s reçu.",
                   name, type_name(s->type), type_name(type));
}

void read_names(List names) {
    for (Item *i = names.first; i; i = i->next) target(i->name, i->loc);
}

DataType identifier(const char *name, Location loc) {
    Symbol *s = lookup(name, loc);
    if (!s) return TYPE_ERROR;
    if (s->kind == FUNCTION || s->kind == PROCEDURE) {
        diagnostic(loc, "T05", "L’appel de '%s' exige des parenthèses.", name);
        return TYPE_ERROR;
    }
    return s->type;
}

DataType call(const char *name, List args, bool expression, Location loc) {
    Symbol *s = lookup(name, loc);
    if (!s) return TYPE_ERROR;
    if (s->kind != (expression ? FUNCTION : PROCEDURE)) {
        diagnostic(loc, "T05", "'%s' ne désigne pas une %s.", name, expression ? "fonction" : "procédure");
        return TYPE_ERROR;
    }
    if (s->params.count != args.count) {
        diagnostic(loc, "T06", "'%s' attend %zu argument(s), %zu reçu(s).", name, s->params.count, args.count);
        return TYPE_ERROR;
    }
    Item *param = s->params.first;
    size_t index = 1;
    bool valid = true;
    for (Item *a = args.first; a; a = a->next, param = param->next, ++index) {
        if (!accepts(param->type, a->type)) {
            diagnostic(a->loc, "T07", "Argument %zu de '%s' : %s attendu, %s reçu.",
                       index, name, type_name(param->type), type_name(a->type));
            valid = false;
        }
    }
    return valid ? s->type : TYPE_ERROR;
}

DataType arithmetic(DataType a, DataType b, Location loc) {
    if (a == TYPE_ERROR || b == TYPE_ERROR) return TYPE_ERROR;
    if (a == TYPE_BOOL || b == TYPE_BOOL) {
        diagnostic(loc, "T12", "Deux opérandes numériques sont requis.");
        return TYPE_ERROR;
    }
    return (a == TYPE_REAL || b == TYPE_REAL) ? TYPE_REAL : TYPE_INT;
}

DataType comparison(DataType a, DataType b, bool equality, Location loc) {
    if (a == TYPE_ERROR || b == TYPE_ERROR) return TYPE_ERROR;
    if ((equality && a == b) || (a != TYPE_BOOL && b != TYPE_BOOL)) return TYPE_BOOL;
    diagnostic(loc, "T13", "Comparaison non définie entre %s et %s.", type_name(a), type_name(b));
    return TYPE_ERROR;
}

void condition(DataType type, Location loc) {
    if (type != TYPE_BOOL && type != TYPE_ERROR)
        diagnostic(loc, "T08", "Condition booléenne attendue, %s reçu.", type_name(type));
}

Location binding_of(const char *name, DataType *type) {
    for (Scope *scope = current; scope; scope = scope->parent) {
        Symbol *s = local(scope, name);
        if (s) {
            if (type) *type = s->type;
            return s->loc;
        }
    }
    return (Location){0};
}
