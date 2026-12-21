%code requires {
#include "ast.h"
}
%code {
int yylex(void);
void yyerror(Node **root, const char *message);
}
%define api.location.type {Location}
%define api.token.prefix {TOK_}
%locations
%parse-param {Node **root}
%define parse.error custom
%define parse.lac full
%union {
    const char *name;
    DataType type;
    List list;
    Node *node;
    Nodes nodes;
    Arguments args;
    Statements statements;
}
%token DEBUT "debut" FIN "fin" VAR "var" CONST "const"
%token ENTIER "entier" REEL "reel" BOOL "bool"
%token FONCTION "fonction" PROCEDURE "procedure" LIRE "lire" ECRIRE "ecrire"
%token SI "si" ALORS "alors" FIN_SI "fin_si"
%token TANTQUE "tantque" FAIRE "faire" FIN_TANTQUE "fin_tantque"
%token RETOURNE "retourne"
%token AFFECT "<--" EQ "==" NEQ "!=" LT "<" GT ">" LE "<=" GE ">="
%token PTVIRG ";" VIRG "," DEUXPTS ":" PARO "(" PARF ")" EGAL "="
%token <name> BOOL_LIT "booleen" NOMBRE_ENTIER "nombre entier" NOMBRE_REEL "nombre reel"
%token <name> IDENT "identificateur"
%type <type> type
%type <list> names params param_list
%type <args> args expr_list
%type <statements> statements
%type <nodes> declarations
%type <node> statement declaration header expr
%left EQ NEQ LT GT LE GE
%left '+' '-'
%left '*' '/'
%%
program:
    DEBUT declarations statements FIN {
        *root = add_child(node(PROGRAM, TYPE_VOID, NULL, @$), block($2, $3.nodes, @$));
    }
;
declarations:
    %empty { $$ = (Nodes){0}; }
  | declarations declaration { $$ = push_node($1, $2); }
;
declaration:
    VAR names DEUXPTS type PTVIRG {
        variables($2, $4);
        $$ = attach(node(VAR_GROUP, $4, NULL, @$), named_nodes(VAR_NAME, $2));
    }
  | CONST IDENT EGAL expr PTVIRG {
        declare($2, CONSTANT, $4->type, @2);
        $$ = add_child(bound_node(CONST_DECL, $2, @$), $4);
    }
  | header DEBUT declarations statements FIN {
        Location body = @2;
        body.last_line = @5.last_line;
        body.last_column = @5.last_column;
        $$ = add_child($1, block($3, $4.nodes, body));
        $$->loc = @$;
        close_subprogram($4.returns);
    }
  | VAR error PTVIRG { yyerrok; $$ = NULL; }
  | CONST error PTVIRG { yyerrok; $$ = NULL; }
;
header:
    FONCTION IDENT PARO params PARF DEUXPTS type {
        open_subprogram($2, $7, $4, @2);
        $$ = attach(node(FUNC_DECL, $7, $2, @$), named_nodes(PARAM_DECL, $4));
        $$->binding = @2;
    }
  | PROCEDURE IDENT PARO params PARF {
        open_subprogram($2, TYPE_VOID, $4, @2);
        $$ = attach(node(PROC_DECL, TYPE_VOID, $2, @$), named_nodes(PARAM_DECL, $4));
        $$->binding = @2;
    }
;
type: ENTIER { $$ = TYPE_INT; } | REEL { $$ = TYPE_REAL; } | BOOL { $$ = TYPE_BOOL; } ;
names:
    IDENT { $$ = append((List){0}, $1, TYPE_VOID, @1); }
  | names VIRG IDENT { $$ = append($1, $3, TYPE_VOID, @3); }
;
params: %empty { $$ = (List){0}; } | param_list ;
param_list:
    IDENT DEUXPTS type { $$ = append((List){0}, $1, $3, @1); }
  | param_list VIRG IDENT DEUXPTS type { $$ = append($1, $3, $5, @3); }
;
args: %empty { $$ = (Arguments){0}; } | expr_list ;
expr_list:
    expr { $$ = add_argument((Arguments){0}, $1, @1); }
  | expr_list VIRG expr { $$ = add_argument($1, $3, @3); }
;
statements:
    %empty { $$ = (Statements){0}; }
  | statements statement {
        $$.nodes = push_node($1.nodes, $2);
        $$.returns = $1.returns || ($2 && $2->kind == RETURN_STMT);
    }
;
statement:
    IDENT AFFECT expr PTVIRG {
        assignment($1, $3->type, @1);
        $$ = node(ASSIGN, TYPE_VOID, NULL, @$);
        add_child($$, bound_node(REFERENCE, $1, @1));
        add_child($$, $3);
    }
  | LIRE PARO names PARF PTVIRG {
        read_names($3);
        $$ = attach(node(READ_STMT, TYPE_VOID, NULL, @$), named_nodes(REFERENCE, $3));
    }
  | ECRIRE PARO args PARF PTVIRG {
        $$ = attach(node(WRITE_STMT, TYPE_VOID, NULL, @$), $3.nodes);
    }
  | SI expr ALORS statements FIN_SI {
        condition($2->type, @2);
        $$ = add_child(node(IF_STMT, TYPE_VOID, NULL, @$), $2);
        add_child($$, block((Nodes){0}, $4.nodes, @4));
    }
  | TANTQUE expr FAIRE statements FIN_TANTQUE {
        condition($2->type, @2);
        $$ = add_child(node(WHILE_STMT, TYPE_VOID, NULL, @$), $2);
        add_child($$, block((Nodes){0}, $4.nodes, @4));
    }
  | IDENT PARO args PARF PTVIRG {
        call($1, $3.types, false, @1);
        $$ = attach(bound_node(INVOKE, $1, @$), $3.nodes);
    }
  | RETOURNE expr PTVIRG {
        check_return($2->type, @1);
        $$ = add_child(node(RETURN_STMT, TYPE_VOID, NULL, @$), $2);
    }
  | PTVIRG { $$ = NULL; }
  | error PTVIRG { yyerrok; $$ = NULL; }
;
expr:
    PARO expr PARF { $$ = $2; }
  | IDENT { $$ = node(REFERENCE, identifier($1, @1), $1, @$); $$->binding = binding_of($1, NULL); }
  | IDENT PARO args PARF {
        $$ = attach(node(INVOKE, call($1, $3.types, true, @1), $1, @$), $3.nodes);
        $$->binding = binding_of($1, NULL);
    }
  | NOMBRE_ENTIER { $$ = node(LITERAL, TYPE_INT, $1, @$); }
  | NOMBRE_REEL { $$ = node(LITERAL, TYPE_REAL, $1, @$); }
  | BOOL_LIT { $$ = node(LITERAL, TYPE_BOOL, $1, @$); }
  | expr '+' expr { $$ = binary("+", arithmetic($1->type, $3->type, @2), $1, $3, @$); }
  | expr '-' expr { $$ = binary("-", arithmetic($1->type, $3->type, @2), $1, $3, @$); }
  | expr '*' expr { $$ = binary("*", arithmetic($1->type, $3->type, @2), $1, $3, @$); }
  | expr '/' expr { $$ = binary("/", arithmetic($1->type, $3->type, @2), $1, $3, @$); }
  | expr EQ expr { $$ = binary("==", comparison($1->type, $3->type, true, @2), $1, $3, @$); }
  | expr NEQ expr { $$ = binary("!=", comparison($1->type, $3->type, true, @2), $1, $3, @$); }
  | expr LT expr { $$ = binary("<", comparison($1->type, $3->type, false, @2), $1, $3, @$); }
  | expr GT expr { $$ = binary(">", comparison($1->type, $3->type, false, @2), $1, $3, @$); }
  | expr LE expr { $$ = binary("<=", comparison($1->type, $3->type, false, @2), $1, $3, @$); }
  | expr GE expr { $$ = binary(">=", comparison($1->type, $3->type, false, @2), $1, $3, @$); }
;
%%
#include <stdio.h>
static const char *label(yysymbol_kind_t token) {
    return token == YYSYMBOL_YYEOF ? "fin du fichier" : yysymbol_name(token);
}

static int yyreport_syntax_error(const yypcontext_t *context, Node **root) {
    (void)root;
    yysymbol_kind_t expected[YYNTOKENS];
    int count = yypcontext_expected_tokens(context, expected, YYNTOKENS);
    if (count < 0) return 2;
    char hint[320] = "";
    size_t used = 0;
    for (int i=0; i<count && i<5; ++i) {
        int n = snprintf(hint + used, sizeof hint - used, "%s%s",
                         i ? ", " : " Attendu : ", label(expected[i]));
        if (n < 0 || (size_t)n >= sizeof hint - used) break;
        used += (size_t)n;
    }
    diagnostic(*yypcontext_location(context), "S01", "Élément inattendu : %s.%s%s",
               label(yypcontext_token(context)), hint, count > 5 ? "…" : "");
    return 0;
}

void yyerror(Node **root, const char *message) { (void)root; diagnostic(yylloc, "S02", "%s", message); }
