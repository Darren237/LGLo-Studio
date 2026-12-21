#include "lglo.h"
#include "lglo.tab.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#include <fcntl.h>
#include <io.h>
static UINT previous_cp;
static void reset_console(void) { SetConsoleOutputCP(previous_cp); }
#endif
extern FILE *yyin;
int yylex_destroy(void);

int main(int argc, char **argv) {
#ifdef _WIN32
    if (_isatty(_fileno(stderr)) || _isatty(_fileno(stdout))) {
        previous_cp = GetConsoleOutputCP();
        if (previous_cp && atexit(reset_console) == 0) SetConsoleOutputCP(CP_UTF8);
    }
    _setmode(_fileno(stdin), _O_BINARY);
#endif
    bool json = argc > 1 && !strcmp(argv[1], "--ast");
    if (json) { --argc; ++argv; }
    if (argc > 2 || (argc == 2 && !strncmp(argv[1], "--", 2))) {
        fputs("Usage : lglo [--ast] [programme.lglo | -]\n", stderr);
        return 2;
    }
    FILE *input = stdin;
    if (argc == 2 && strcmp(argv[1], "-") != 0) {
        input = fopen(argv[1], "rb");
        if (!input) { perror(argv[1]); return 2; }
        source_name(argv[1]);
    }
    if (atexit(release_all) != 0) return 2;
    yyin = input;
    Node *root = NULL;
    int status = yyparse(&root);
    int io_error = ferror(input);
    yylex_destroy();
    if (input != stdin) fclose(input);
    if (io_error || status == 2) return 2;
    if (status || error_count()) {
        fprintf(stderr, "Analyse refusée : %d erreur(s).\n", error_count());
        return 1;
    }
    if (json) return export_ast(stdout, root);
    puts("Analyse lexicale, syntaxique et sémantique réussie.");
    return 0;
}
