#include "ast.h"

Node *node(NodeKind kind, DataType type, const char *text, Location loc) {
    Node *n = allocate(sizeof *n);
    *n = (Node){.kind=kind, .type=type, .text=text, .loc=loc};
    return n;
}

Node *bound_node(NodeKind kind, const char *name, Location loc) {
    Node *n = node(kind, TYPE_ERROR, name, loc);
    n->binding = binding_of(name, &n->type);
    return n;
}

Nodes push_node(Nodes list, Node *child) {
    if (!child) return list;
    if (list.last) list.last->next = child;
    else list.first = child;
    list.last = child;
    return list;
}

Node *attach(Node *parent, Nodes children) {
    for (Node *child = children.first; child; child = child->next) {
        child->parent = parent;
        parent->children = push_node(parent->children, child);
    }
    return parent;
}

Node *add_child(Node *parent, Node *child) {
    return attach(parent, push_node((Nodes){0}, child));
}

Node *block(Nodes declarations, Nodes statements, Location loc) {
    Node *body = node(BLOCK, TYPE_VOID, NULL, loc);
    return attach(attach(body, declarations), statements);
}

Node *binary(const char *op, DataType type, Node *left, Node *right, Location loc) {
    Node *n = node(BINARY, type, op, loc);
    return add_child(add_child(n, left), right);
}

Nodes named_nodes(NodeKind kind, List names) {
    Nodes result = {0};
    for (Item *i = names.first; i; i = i->next)
        result = push_node(result, bound_node(kind, i->name, i->loc));
    return result;
}

Arguments add_argument(Arguments args, Node *expr, Location loc) {
    args.types = append(args.types, NULL, expr->type, loc);
    args.nodes = push_node(args.nodes, expr);
    return args;
}

static const char *const kinds[] = {
    "Program", "Block", "Variables", "Variable", "Constant", "Function", "Procedure",
    "Parameter", "Assign", "Read", "Write", "If", "While", "Return", "Call",
    "Identifier", "Literal", "Binary"
};

static void quoted(FILE *out, const char *s) {
    fputc('"', out);
    for (; *s; ++s) {
        unsigned char c = (unsigned char)*s;
        if (c < 32) fprintf(out, "\\u%04x", (unsigned)c);
        else {
            if (c == '"' || c == '\\') fputc('\\', out);
            fputc(c, out);
        }
    }
    fputc('"', out);
}

/* Parent links allow left-associative expressions of arbitrary length
   without a recursive C call for each operation. */
int export_ast(FILE *out, const Node *n) {
    static const char *const types[] = {"entier", "reel", "bool", "vide", "erreur"};
    if (!n) return 2;
    for (;;) {
        Location l = n->loc;
        fprintf(out, "{\"kind\":\"%s\",\"type\":\"%s\",\"span\":[%d,%d,%d,%d]",
                kinds[n->kind], types[n->type], l.first_line, l.first_column,
                l.last_line, l.last_column);
        if (n->text) { fputs(",\"text\":", out); quoted(out, n->text); }
        if (n->binding.first_line)
            fprintf(out, ",\"ref\":\"%d:%d\"", n->binding.first_line, n->binding.first_column);
        fputs(",\"children\":[", out);
        if (n->children.first) { n = n->children.first; continue; }
        for (;;) {
            fputs("]}", out);
            if (n->next) { n = n->next; fputc(',', out); break; }
            n = n->parent;
            if (!n) {
                fputc('\n', out);
                return fflush(out) || ferror(out) ? 2 : 0;
            }
        }
    }
}
