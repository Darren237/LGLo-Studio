# LGLo Studio · Guide de prise en main

Lancez **LGLo Studio.cmd** depuis le dossier LGLo. Gardez la fenêtre de commande ouverte. Si le navigateur ne démarre pas, ouvrez l’adresse affichée dans la fenêtre. Fermez le serveur avec Ctrl + C après utilisation.

L’interface, les polices, les exemples et le compilateur fonctionnent localement. Les prérequis Python, GCC, Flex et Bison sont détaillés dans le README des sources. Le premier lancement peut reconstruire le compilateur. Les archives de distribution incluent studio/dist. Après un clonage Git, reconstruisez l’interface avec npm ci puis npm run build dans studio avant le lancement. Dans la distribution Windows, le compilateur LGLo est inclus. Seuls Python et GCC restent nécessaires.

## Démonstration en trois programmes

1. Ouvrez **factorielle.lglo**. Sélectionnez un nœud de l’arbre pour atteindre son instruction. Appuyez sur **F5**. La console affiche **120**. Le bouton **.exe** télécharge le programme Windows.
2. Ouvrez **test.lglo**. Appuyez sur **F5**. Quand la console demande une valeur, saisissez **41** puis validez avec Entrée. Le programme lit l’entier et affiche **42**. Essayez ensuite **somme.lglo** avec **8** puis **13** pour obtenir **21**. Le bouton Arrêter interrompt le programme interactif. Pour automatiser une série de lectures, remplissez plutôt l’onglet Entrée avant le lancement, une valeur par ligne. Videz cet onglet pour réactiver la saisie interactive.
3. Ouvrez **tests_semantiques.lglo**, puis **Diagnostics**. L’exemple d’origine contient sept erreurs volontaires. Cliquez sur la première pour retrouver la ligne 7. Le menu Fichier permet de restaurer l’exemple après modification.

## Repères

- **Ctrl + S** télécharge le source. L’ouverture importe une copie et laisse intact le fichier original. Les brouillons sont enregistrés dans le stockage local du navigateur pour cette adresse et ce port. Ils peuvent disparaître si les données sont effacées. Téléchargez vos travaux importants.
- **Ctrl + Maj + B** génère un programme natif sans le lancer. Le téléchargement reste disponible jusqu’à la prochaine modification, compilation ou ouverture.
- **AST** représente les relations entre les instructions. Les blocs non vides sont regroupés pour alléger le dessin. Le compteur inclut tous les nœuds originaux. Les grands arbres s’ouvrent en liste. Les deux vues proposent des branches repliables.
- **Symboles** recense les déclarations. **IR** affiche les instructions intermédiaires en JSON. **C** présente le code transmis à GCC.
- **Affichage** règle la taille du texte. Le soleil ou la lune change le thème.

## Fonctionnement et limites

Le serveur écoute uniquement sur 127.0.0.1, port 47321 par défaut. Une modification déclenche une analyse après 450 ms de pause. Seule une demande explicite lance GCC pour produire le programme de l’utilisateur. Les fichiers de compilation temporaires sont supprimés après traitement.

Exécutez uniquement des programmes de confiance. Le processus natif utilise les droits du compte Windows et ne dispose pas d’un bac à sable. L’exécution est limitée à 5 secondes et à 128 Kio de sortie. Le source accepte 128 Kio et l’entrée 32 Kio. En mode interactif, chaque lecture dispose de 90 secondes supplémentaires. En mode préparé, la console reçoit le résultat à la fin du processus.

## Développement depuis l’archive Sources

Depuis studio, utilisez `npm ci` puis `npm run build` pour reconstruire l’interface. Depuis la racine, `python tools/studio.py --no-browser --port 47322` lance un serveur de test. Le navigateur doit ouvrir l’adresse du serveur pour communiquer avec le compilateur.

Le scénario `node tests/studio.mjs` utilise Edge et playwright-core, à installer séparément ou à référencer par la variable PLAYWRIGHT_CORE. Définissez LGLO_PYTHON si nécessaire. Le scénario ouvre un profil temporaire et actualise les trois captures dans docs. Les licences des composants de l’interface figurent dans studio/THIRD-PARTY.txt.
