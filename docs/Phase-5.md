# LGLo Studio 0.5.0 · Validation et démonstration

Darren Mpacko Ngole · 21 décembre 2026

## Démonstration en trois minutes

1. **De la source au programme natif** — Ouvrir factorielle.lglo. Cliquer sur la fonction dans l’arbre, puis montrer la table des symboles, les instructions intermédiaires et le C généré. Revenir à l’arbre et lancer F5. Vérifier 120 puis télécharger le programme Windows.
2. **Lecture interactive** — Ouvrir somme.lglo et lancer F5. Saisir 8, valider, saisir 13 puis valider. Montrer le résultat 21. Relancer le programme et utiliser Arrêter pendant la première lecture.
3. **Diagnostic** — Ouvrir tests_semantiques.lglo. Cliquer sur la première des sept erreurs et expliquer la différence entre le type entier déclaré et la valeur booléenne retournée. Remplacer le programme par un exemple valide, puis restaurer le fichier via le menu Fichier.

![Console interactive](Studio-console.png)

## Résultats observés sous Windows x64

| Vérification | Résultat |
|---|---|
| Analyse lexicale, syntaxique et sémantique | 97 cas réussis sur 97 |
| AST sur le même corpus | Positions, priorités, portées et 18 catégories de nœuds vérifiées |
| Compilation native | 22 scénarios réussis dont trois refus attendus |
| Robustesse de Studio | 8 tests réussis sur 8 |
| Interface TypeScript et production Vite | Compilation réussie |
| Edge sur l’archive Windows extraite | Parcours de bout en bout réussi |

Le scénario Edge vérifie le refus des appels sans autorisation, la factorielle, le téléchargement de l’exécutable, les vues de l’inspecteur, la lecture de 41 en mode interactif et préparé, l’arrêt, les deux lectures de somme.lglo, les sept diagnostics et la conservation du brouillon après actualisation. Les captures proviennent de cette exécution.

Les huit tests complémentaires couvrent deux lectures successives, une saisie invalide, l’expiration de la saisie, l’arrêt demandé, une boucle infinie, une sortie excessive, les limites de taille et les requêtes ou programmes refusés. Les tests de délai emploient des durées réduites.

## Reproduire les vérifications dans les sources

Utiliser Python 3.10 ou supérieur, GCC, Flex et Bison. Les commandes suivantes sont lancées à la racine du projet. Node.js et les dépendances de développement servent à reconstruire l’interface. Le scénario Edge nécessite playwright-core comme décrit dans le [guide](Studio.md).

~~~powershell
python tools/test.py
python tools/test_studio.py
npm.cmd --prefix studio ci
npm.cmd --prefix studio run build
node tests/studio.mjs
python tools/release.py
~~~

Pour tester une extraction distincte, faire pointer LGLO_TEST_ROOT sur son dossier LGLo avant de lancer le scénario Edge. Ce test utilise un profil temporaire et écrit les captures dans le sous-dossier docs de cette copie.

## Périmètre

L’archive Windows a été extraite dans un répertoire neuf sur le PC de développement, avec Python 3.14 et GCC UCRT64 disponibles. Un second PC et les autres systèmes d’exploitation restent à vérifier. La distribution est une archive à extraire, sans installateur ni signature. Le processus natif possède les droits de l’utilisateur. Les limites de durée et de volume ne constituent pas un confinement. Utiliser uniquement des sources de confiance.
