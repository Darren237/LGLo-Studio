#ifndef LGLO_AST_H
#define LGLO_AST_H
#include "lglo.h"
#include <stdio.h>

typedef enum {
    PROGRAM, BLOCK, VAR_GROUP, VAR_NAME, CONST_DECL, FUNC_DECL, PROC_DECL,
    PARAM_DECL, ASSIGN, READ_STMT, WRITE_STMT, IF_STMT, WHILE_STMT,
    RETURN_STMT, INVOKE, REFERENCE, LITERAL, BINARY
} NodeKind;

typedef struct Node Node;
typedef struct { Node *first, *last; } Nodes;
struct Node {
    NodeKind kind;
    DataType type;
    const char *text;
    Location loc;
    Location binding;
    Nodes children;
    Node *next;
    Node *parent;
};
typedef struct { Nodes nodes; List types; } Arguments;
typedef struct { Nodes nodes; bool returns; } Statements;

Node *node(NodeKind kind, DataType type, const char *text, Location loc);
Node *bound_node(NodeKind kind, const char *name, Location loc);
Node *binary(const char *op, DataType type, Node *left, Node *right, Location loc);
Nodes push_node(Nodes list, Node *child);
Node *attach(Node *parent, Nodes children);
Node *add_child(Node *parent, Node *child);
Node *block(Nodes declarations, Nodes statements, Location loc);
Nodes named_nodes(NodeKind kind, List names);
Arguments add_argument(Arguments args, Node *expr, Location loc);
int export_ast(FILE *stream, const Node *root);
#endif
