# Compte rendu

## Ce que je pense avoir bien fait

- Le fait d'automatiser les contrôles dans `tests_qualite.py` (exécution des tests, couverture, ruff, pdoc3, cibles make) a servi de garde-fou : chaque régression était visible immédiatement.
- Le découpage en modules (géométrie, sérialisation, API) a aussi facilité les tests ciblés et la génération de la documentation.
- J'ai couvert les cas d'erreur et les cas limites (entrées invalides, flux binaires tronqués, identifiants inexistants), et pas seulement le « happy path », ce qui rend les tests plus robustes.
- J'ai utilisé les tests paramétrés de pytest (`parametrize`) pour tester plusieurs jeux de données avec le même code de test, ce qui évite la duplication et rend les cas plus lisibles.
- L'utilisation des librairies NumPy et SciPy à permis de laisser la tâche d'un algorithme très complexe à du code bien plus adapté que ce que j'aurais pu faire moi même, mais j'ai donc enfreint une règle pour cela, dont je ne me suis apercu que trop tard.

## Ce que je pense avoir mal fait

- J'ai utilisé des librairies externes comme NumPy et SciPy pour faciliter l'implémentation de certaines partie du code, mais cela va contre les règles imposés lors du TP. Comme je ne m'en suis apercu que trop tard, je prefère assumer mon erreur et laisser le code tel quel, qu'essayer de corriger à la va vite le projet et d'obtenir de nouvelles erreurs en même temps.
- Le `PLAN.md` et les tests ont divergé : le plan annonçait une réponse binaire, des codes 400/503 et un format d'erreur `{code, message}`, alors que l'API implémentée renvoie du JSON, du 404/500 et une clé `error`. Cette divergence correspond mieux à l'architecture du projet, mais elle ne correspond pas au plan initialement dessiné.
- Le format binaire utilise des doubles (16 octets par point) au lieu de floats (8 octets).
- Les tests unitaires vérifient que les indices des triangles sont valides, mais pas que la triangulation est réellement de Delaunay (cercle vide, aire, orientation), ce qui donne une bonne couverture sans vraiment prouver la justesse du calcul.
- Les tests de communication injectent directement les points dans le stockage du service et simulent la triangulation : ils ne testent pas un vrai échange avec le PointSetManager, donc les cas 404/503 ne sont pas vraiment représentatifs.
- Les tests de performance utilisent des seuils absolus et un seul type de jeu de points (un cercle), mesurés sur ma machine : ils sont fragiles et peu représentatifs de données réelles.
- `pyproject.toml` était incomplet : le marqueur `performance` n'était pas déclaré (avertissement pytest) et le rapport de couverture incluait les fichiers de test. Ce dernier point gonflait artificiellement les « miss » de `tests_performance.py`, puisque ces tests sont volontairement exclus de la mesure. J'ai limité la couverture à `src` avec `[tool.coverage.run] source = ["src"]`.
- J'ai attendu la toute fin du projet pour rédiger ce compte rendu.

## Qualité du plan

Je considère mon plan comme **moyen** : il est solide sur la structure, mais trop vague sur les critères concrets, ce qui a laissé de la place à des interprétations divergentes entre le plan, les tests et l'implémentation.

- Points forts : il couvre les six dimensions attendues (unitaires, binaire, API, communication, performance, qualité), prévoit des cas d'erreur (moins de trois points, points dégénérés, 404/503) et sépare clairement les tests de performance du reste.
- Points faibles : il reste au niveau descriptif (« vérifier que… ») sans fixer de critères mesurables (format binaire exact, codes HTTP, seuils, tailles de jeux), il ne s'appuie pas explicitement sur les spécifications OpenAPI, et il omet la justesse géométrique (cercle vide, aire) ainsi que les cas limites (NaN, content-type). Il ne dit rien non plus sur la stratégie de couverture.

Avec le recul, un plan plus précis sur ces points m'aurait fait gagner du temps et évité l'écart entre ce que j'avais annoncé et ce que j'ai livré.

## Ce que je ferais autrement

- Je reviendrais plus régulièrement sur le sujet pour m'assurer que je respecte bien toutes les règles établies
- Je testerais le `Makefile` et la couverture dès la mise en place, et pas seulement le code. 
- Je relirais les spécifications OpenAPI avant d'écrire l'API, pour éviter l'écart entre le plan et l'implémentation. 
- J'écrirais le compte rendu au fur et à mesure que le projet avance.
- Je me limiterais au périmètre du sujet plutôt que d'accumuler des tests dont certains ne vérifient que la forme.

## Bilan

Au final, le projet remplit l'essentiel : il fonctionne, l'ensemble des tests passe, la couverture du code source est complète et les contrôles de qualité (ruff, pdoc3, cibles make) sont au vert. Les points les plus solides restent l'automatisation de ces contrôles dans `tests_qualite.py`, la couverture des cas d'erreur et des cas limites, ainsi que le découpage en modules qui a rendu les tests et la documentation plus simples.

Le bilan reste cependant nuancé. Le plan était bon sur la structure mais trop vague sur les critères concrets, ce qui a laissé s'installer des écarts entre ce que j'avais annoncé, ce que j'ai testé et ce que j'ai implémenté (API en JSON au lieu de la spécification, format binaire en doubles, communication simulée plutôt que réelle). J'assume en particulier l'usage de NumPy et SciPy, contraire aux règles du sujet : c'est mon erreur principale, et je préfère la reconnaître plutôt que de la masquer. Par manque de temps, j'ai choisi de livrer un ensemble cohérent plutôt que de corriger à la hâte des points qui auraient pu en introduire d'autres.

Avec le recul, je retiens surtout que des tests nombreux et une couverture élevée ne suffisent pas s'ils ne vérifient pas la bonne propriété, et qu'un plan avec des critères mesurables, une relecture régulière du sujet et des spécifications OpenAPI m'aurait évité la plupart de ces écarts.
