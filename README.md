# Cartes Mémoire

Un outil libre de cartes de révision en français. Créez des cartes question-réponse et révisez-les à intervalles espacés depuis votre terminal. Les paquets sont enregistrés localement au format JSON. Aucune dépendance externe n’est nécessaire à l’exécution.

## Démarrage

Python 3.10 ou plus récent est nécessaire. Depuis la racine du dépôt, lancez

```sh
python -m cartes_memoire add --question "Capitale de la France ?" --answer "Paris"
python -m cartes_memoire list
python -m cartes_memoire review
```

Pendant une révision, appuyez sur Entrée pour afficher la réponse, puis choisissez **b** si vous l’avez retenue, **r** pour la revoir ou **q** pour quitter. Chaque réponse évaluée est enregistrée immédiatement.

Le paquet par défaut est `cartes.json`. Pour utiliser un autre fichier, placez `--deck` avant la commande

```sh
python -m cartes_memoire --deck anglais.json add --question "Book" --answer "Livre"
python -m cartes_memoire --deck anglais.json review
```

Vous pouvez aussi installer la commande dans un environnement virtuel avec `python -m pip install .`, puis utiliser `cartes-memoire` à la place de `python -m cartes_memoire`.

## Calendrier

Une nouvelle carte est disponible immédiatement. Une réponse retenue programme la prochaine révision après au moins un jour. L’intervalle double ensuite jusqu’à 365 jours. Une réponse à revoir ramène l’intervalle à un jour et remet la série à zéro.

## Développement

```sh
python -m unittest discover -s tests -v
```

Le module `core.py` contient le modèle, la lecture et l’écriture des paquets et le calcul des dates. Le module `cli.py` gère les commandes. Les tests utilisent uniquement la bibliothèque standard.

## Licence

Le projet est distribué sous licence MIT. Consultez [LICENSE](LICENSE).
