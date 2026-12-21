# LGLo · Conventions retenues en phase 2

## Exemple

~~~text
debut
    fonction positif(x : entier) : bool
    debut
        si x > 0 alors
            retourne vrai;
        fin_si
        retourne faux;
    fin
    ecrire(positif(3));
fin
~~~

Chaque fonction typée doit comporter un retour garanti dans sa séquence principale. Le langage actuel ne possède pas de branche sinon. Le corps d’un si ou d’un tantque peut ne pas être exécuté. Un retour qui s’y trouve ne suffit donc pas à lui seul, même si la condition est écrite vrai. Une fonction imbriquée possède sa propre portée et ses propres retours. Les procédures vides sont valides et ne renvoient pas de valeur. Le bloc principal et les blocs de contrôle peuvent rester vides.

Cette règle est conservatrice et ne tente pas de prouver la terminaison ni d’évaluer les conditions. Elle complète les règles du projet académique. Les 13 observations initiales sont devenues des tests de comportement de cette édition.

## Types et visibilité

- Types entier, reel et bool. Un entier est admis à la place d’un réel. La conversion inverse est refusée.
- Les opérateurs numériques entre deux entiers produisent le type entier, y compris la division. Ce choix concerne le typage. Les expressions ne sont pas évaluées. Ainsi 1 / 0 passe l’analyse de types, puis le pilote de compilation le refuse lors de la génération intermédiaire.
- Pas de moins unaire. Utiliser 0 - 1. Une comparaison d’ordre s’applique aux nombres. Les comparaisons d’ordre chaînées comme 1 < 2 < 3 sont refusées.
- Déclarations avant les instructions. La récursion directe est autorisée. L’appel à un sous-programme déclaré plus tard est refusé. Une fonction s’emploie dans une expression, une procédure comme instruction.
- Un paramètre reste modifiable dans sa portée. Une constante peut être définie à partir d’une expression typée incluant une variable. Toute modification ultérieure par affectation ou lecture est refusée. Une variable lue avant initialisation provoque une erreur à l’exécution.

## Diagnostics

Les lignes et colonnes commencent à 1. Une tabulation compte pour une colonne. Les fins de ligne LF, CRLF et CR sont prises en charge. Une marque UTF-8 initiale ne décale pas la première colonne. Les identificateurs suivent [a-zA-Z_][a-zA-Z0-9_]*. Les caractères accentués sont utilisables dans les commentaires. Un symbole inattendu invalide le fichier même quand l’analyse peut continuer.

| Code | Interprétation |
|---|---|
| L01 | Caractère ou octet non admis |
| S01, S02 | Syntaxe inattendue ou erreur interne du parseur |
| T01, T02 | Nom inconnu ou redéclaré |
| T03, T04 | Cible interdite ou type d’affectation incompatible |
| T05, T06, T07 | Appel incorrect, nombre ou type des arguments |
| T08 | Condition non booléenne |
| T09, T10, T11 | Retour interdit, retour non garanti ou mauvais type |
| T12, T13 | Opération arithmétique ou comparaison incompatible |

La récupération synchronise certaines déclarations et instructions au prochain point-virgule. Un bloc non fermé peut interrompre l’analyse. La position indique le début du symbole concerné ou du premier élément révélant l’erreur, par exemple fin si le séparateur précédent manque.

## Mémoire

Les listes de paramètres, d’arguments et les portées sont dynamiques. Chaque bloc alloué par le code applicatif est enregistré et libéré à la sortie du processus. Le scanner dispose de sa propre destruction. Le modèle actuel analyse un fichier par processus. Une future interface intégrée au même processus devra réinitialiser explicitement le contexte entre deux analyses.

## Exécution native · Phase 3

Les entiers sont signés sur 64 bits. La division de deux entiers tronque vers zéro. Une opération mixte utilise le type double de C. Les dépassements entiers, la division par zéro, les résultats réels non finis et les lectures avant initialisation sont signalés avec la position source.

La lecture consomme une valeur par cible, séparée par des espaces ou des retours à la ligne. Les booléens sont vrai et faux. Le séparateur décimal est le point. La sortie sépare les valeurs par un espace puis termine la ligne. Les arguments sont évalués de gauche à droite avant affichage.
