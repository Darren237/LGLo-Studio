# Phase 3 · De l’arbre au programme natif

## Construction de l’arbre

Le scanner conserve les lexèmes des littéraux, y compris les zéros et décimales. Les réductions Bison créent les nœuds pendant que les déclarations sont encore visibles. Les objets de l’arbre et les symboles disposent de la même durée de vie. Le frontal ne sérialise aucun arbre si l’analyse échoue.

Chaque nœud expose kind, type, span et children. Le champ text conserve le nom, la valeur littérale ou l’opérateur. La référence ref désigne la ligne et la colonne du nom dans sa déclaration. Elle est unique à l’intérieur d’une unité source et peut changer après édition. Les positions commencent à 1 et la borne finale est exclue.

| Forme | Ordre des enfants |
|---|---|
| Program | Bloc principal |
| Block | Déclarations puis instructions dans l’ordre source |
| Variables | Une feuille Variable par nom |
| Constant | Expression initiale |
| Function, Procedure | Paramètres puis bloc |
| Assign | Cible et expression |
| Read, Write, Call | Cibles ou expressions dans l’ordre source |
| If, While | Condition puis bloc |
| Return | Expression renvoyée |
| Binary | Opérandes gauche et droit |
| Identifier, Literal, Variable, Parameter | Feuilles |

Les commentaires, points-virgules et parenthèses de groupement disparaissent de l’arbre. La structure préserve les priorités et l’associativité. La sortie JSON utilise un parcours itératif. Le lecteur JSON Python et le générateur récursif ont encore des limites de profondeur.

## Du contrôle des types à GCC

1. **src/lglo.l et src/lglo.y** produisent un AST vérifié. Les déclarations et usages de même nom sont distingués par leur position de déclaration.
2. **src/ast.c et src/ast.h** décrivent les 18 formes de nœuds et la sérialisation. L’explorateur est un instantané de cinq exemples. Exécuter tools/explore.py après leur modification.
3. **tools/lower.py** traduit chaque expression en instructions typées à trois adresses. Les temporaires imposent une évaluation de gauche à droite. Les boucles et conditions utilisent des étiquettes et sauts. Les codes G01 et G02 signalent les littéraux hors plage et les divisions par un zéro littéral.
4. **tools/emit_c.py** génère une fonction C par sous-programme et un cadre local par appel. Un lien vers le cadre lexical parent permet les captures, le masquage et la récursion. Les adresses des symboles sont dérivées des positions et ne dépendent pas des noms C.
5. **src/runtime.h** fournit les entrées typées et les contrôles dynamiques. Le code C autonome est transmis à GCC par **tools/compile.py**. Les artefacts passent par un dossier temporaire et ne sont publiés qu’après compilation réussie.

## Vérifications réalisées

- 97 tests de comportement historique et de consolidation, repris sur les mêmes entrées avec --ast. Pour chaque succès, validation des types, des bornes et des références. Pour chaque refus, absence de JSON sur la sortie standard.
- Vérifications complémentaires de précédence, d’associativité, de masquage et de positionnement UTF-8.
- 22 scénarios natifs, dont 19 exécutions et 3 refus de compilation. Les contrôles incluent récursion, capture, ordre d’évaluation, conversions, boucle, lecture, divisions, débordement et initialisation.
- Cinq arbres consultés localement dans Edge. Dépliage, réduction et retour à la déclaration vérifiés.

## Périmètre

Le frontal C reste utilisable seul pour l’analyse. Le pilote Python et GCC sont nécessaires pour créer un exécutable, puis le programme est autonome sur une plateforme compatible. Cette édition n’ajoute ni branche sinon ni moins unaire. Elle ne prouve pas la terminaison, ne borne pas la récursion à l’exécution et n’effectue pas d’analyse générale de toutes les valeurs avant exécution.
