#ifndef LGLO_H
#define LGLO_H
#include <stdbool.h>
#include <stddef.h>

typedef struct {
    int first_line, first_column, last_line, last_column;
} Location;

typedef enum { TYPE_INT, TYPE_REAL, TYPE_BOOL, TYPE_VOID, TYPE_ERROR } DataType;
typedef enum { VARIABLE, CONSTANT, PARAMETER, FUNCTION, PROCEDURE } Kind;
typedef struct Item {
    const char *name;
    DataType type;
    Location loc;
    struct Item *next;
} Item;
typedef struct { Item *first, *last; size_t count; } List;

/* All objects live until the end of this analysis, including discarded tokens. */
void *allocate(size_t size);
char *copy_text(const char *s, size_t len);
void release_all(void);
void diagnostic(Location loc, const char *code, const char *fmt, ...);
int error_count(void);
void source_name(const char *file);

List append(List list, const char *name, DataType type, Location loc);
void declare(const char *name, Kind kind, DataType type, Location loc);
Location binding_of(const char *name, DataType *type);
void variables(List names, DataType type);
void open_subprogram(const char *name, DataType type, List params, Location loc);
void close_subprogram(bool returns);
void check_return(DataType type, Location loc);
void assignment(const char *name, DataType type, Location loc);
void read_names(List names);
DataType identifier(const char *name, Location loc);
DataType call(const char *name, List args, bool expression, Location loc);
DataType arithmetic(DataType left, DataType right, Location loc);
DataType comparison(DataType left, DataType right, bool equality, Location loc);
void condition(DataType type, Location loc);
#endif
