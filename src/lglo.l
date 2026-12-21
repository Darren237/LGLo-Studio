%option noyywrap nounput noinput nodefault never-interactive
%{
#include "lglo.tab.h"
#include <string.h>
static int line = 1, column = 1;
static void advance(const char *s, int length) {
    yylloc.first_line = line;
    yylloc.first_column = column;
    for (int i=0; i<length; ++i) {
        unsigned char ch = (unsigned char)s[i];
        if (ch == '\r' || ch == '\n') {
            if (ch == '\r' && i+1<length && s[i+1]=='\n') ++i;
            ++line;
            column = 1;
        } else if ((ch & 0xc0) != 0x80 || i == 0) {
            ++column;
        }
    }
    yylloc.last_line = line;
    yylloc.last_column = column;
}
#define YY_USER_ACTION advance(yytext, yyleng);
%}
UTF8 ([\xc2-\xdf][\x80-\xbf]|[\xe0-\xef][\x80-\xbf]{2}|[\xf0-\xf4][\x80-\xbf]{3})
%%
\xef\xbb\xbf        { if (line==1 && yylloc.first_column==1) column=1; else diagnostic(yylloc,"L01","Marque UTF-8 inattendue."); }
[ \t\r\n]+          ;
"//"[^\r\n]*        ;
"debut"             { return TOK_DEBUT; }
"fin"               { return TOK_FIN; }
"var"               { return TOK_VAR; }
"const"             { return TOK_CONST; }
"entier"            { return TOK_ENTIER; }
"reel"              { return TOK_REEL; }
"bool"              { return TOK_BOOL; }
"fonction"          { return TOK_FONCTION; }
"procedure"         { return TOK_PROCEDURE; }
"lire"              { return TOK_LIRE; }
"ecrire"            { return TOK_ECRIRE; }
"si"                { return TOK_SI; }
"alors"             { return TOK_ALORS; }
"fin_si"            { return TOK_FIN_SI; }
"tantque"           { return TOK_TANTQUE; }
"faire"             { return TOK_FAIRE; }
"fin_tantque"       { return TOK_FIN_TANTQUE; }
"retourne"          { return TOK_RETOURNE; }
"vrai"              { yylval.name = copy_text(yytext, (size_t)yyleng); return TOK_BOOL_LIT; }
"faux"              { yylval.name = copy_text(yytext, (size_t)yyleng); return TOK_BOOL_LIT; }

"<--"               { return TOK_AFFECT; }
"=="                { return TOK_EQ; }
"!="                { return TOK_NEQ; }
"<="                { return TOK_LE; }
">="                { return TOK_GE; }
"<"                 { return TOK_LT; }
">"                 { return TOK_GT; }

";"                 { return TOK_PTVIRG; }
","                 { return TOK_VIRG; }
":"                 { return TOK_DEUXPTS; }
"("                 { return TOK_PARO; }
")"                 { return TOK_PARF; }
"="                 { return TOK_EGAL; }

"+"                 { return '+'; }
"-"                 { return '-'; }
"*"                 { return '*'; }
"/"                 { return '/'; }

[0-9]+"."[0-9]+     { yylval.name = copy_text(yytext, (size_t)yyleng); return TOK_NOMBRE_REEL; }
[0-9]+              { yylval.name = copy_text(yytext, (size_t)yyleng); return TOK_NOMBRE_ENTIER; }
[a-zA-Z_][a-zA-Z0-9_]* { yylval.name = copy_text(yytext, (size_t)yyleng); return TOK_IDENT; }
{UTF8}              { diagnostic(yylloc, "L01", "Caractère non admis : '%s'.", yytext); }
.                   {
                        unsigned char c = (unsigned char)yytext[0];
                        if (c >= 32 && c < 127)
                            diagnostic(yylloc, "L01", "Caractère inconnu : '%c'.", c);
                        else
                            diagnostic(yylloc, "L01", "Octet non admis : 0x%02X.", (unsigned)c);
                    }
<<EOF>>             { advance("", 0); return 0; }
%%
