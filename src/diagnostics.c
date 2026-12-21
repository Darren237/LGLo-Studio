#include "lglo.h"
#include <stdio.h>
#include <stdarg.h>

static const char *filename = "<stdin>";
static int errors;
void source_name(const char *file) { filename = file; }
int error_count(void) { return errors; }

void diagnostic(Location loc, const char *code, const char *fmt, ...) {
    const char *family = code[0] == 'L' ? "lexicale" :
                         code[0] == 'S' ? "syntaxique" : "sémantique";
    fprintf(stderr, "%s:%d:%d: erreur %s [%s] ", filename, loc.first_line,
            loc.first_column, family, code);
    va_list args;
    va_start(args, fmt);
    vfprintf(stderr, fmt, args);
    va_end(args);
    fputc('\n', stderr);
    errors++;
}
