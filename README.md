# Triodeis

Un jeu de dés rapide, de 2 à 5 joueurs, contre des robots. Le dépôt contient aussi le calcul de la meilleure stratégie à 3 joueurs.

**Jouer en ligne : https://alskuu.github.io/triodeis/**

## Jouer

Le jeu se joue en ligne avec le lien ci-dessus. Il marche aussi hors ligne : ouvrir `index.html` dans un navigateur, il n'y a rien à installer.

### Règles

- Chaque dé a 3 faces turquoise, 2 violettes et 1 jaune. Au premier lancer, on lance les 5 dés, puis on relance ceux qu'on veut.
- Cinq dés de la même couleur donnent le pion de cette couleur, au centre ou chez un adversaire. On repart ensuite avec 5 dés.
- La manche s'arrête quand il n'y a plus de pion au centre. Les pions détenus à ce moment-là rapportent 1 (turquoise), 2 (violet) et 3 (jaune) points.
- Tout le monde part de 0. La partie s'arrête à la fin de la manche où un joueur atteint 25 points, et le meilleur total gagne.

### Commandes

| Touche | Action |
|---|---|
| Espace | Lancer |
| 1 à 5 | Garder ou relâcher un dé |
| T, V, J | Viser une couleur : ses dés sont gardés à chaque lancer |
| P | Pause (temps réel) |

### Réglages

- **Joueurs** : de 2 à 5, toi compris.
- **Mode** : en temps réel, chacun lance quand il veut. En tour par tour, tout le monde lance en même temps, et on peut attendre un lancer.
- **Adversaires** : Débutant, Intermédiaire, Fort ou Expert.
- **Vitesse des robots** : par défaut, ils suivent ton rythme.

## L'analyse

Attention, cette partie dévoile une bonne stratégie.

Le dossier `analyse/` contient un modèle exact d'une manche à 3 joueurs qui lancent au même rythme. Il faut Python, `numpy`, `scipy`, et `gcc` pour les simulations.

```
cd analyse
pip install -r requirements.txt
python comparer.py     # tournoi entre stratégies, environ 30 s
python resoudre.py     # recalcule equilibre.json, quelques minutes
```

| Fichier | Rôle |
|---|---|
| `modele.py` | Probabilités, prises de pions, valeur exacte de chaque situation |
| `strategies.py` | Les stratégies simples |
| `resoudre.py` | Recherche de l'équilibre approché |
| `simulation.c`, `comparer.py` | Parties complètes simulées |
| `equilibre.json` | Stratégie d'équilibre, recopiée dans `index.html` |

### Une règle simple et efficace

1. Au moins 2 jaunes : viser le jaune.
2. Sinon, au moins 3 violets : viser le violet.
3. Sinon, 4 turquoises : viser le turquoise.
4. Sinon : viser le violet.

Avec le violet ou le jaune déjà en main, viser le jaune si on a 2 jaunes et qu'on ne l'a pas encore, sinon la couleur la plus rapide.

Résultats à 3 joueurs contre deux adversaires identiques (2 points par manche et 33 % de victoires seraient neutres) :

| Les adversaires visent | Points par manche | Victoires |
|---|---|---|
| La couleur la plus rapide | 3,25 | 99,8 % |
| Toujours le violet d'abord | 3,33 | 99 % |
| Le meilleur rapport points / temps | 2,60 | 85 % |
| Toujours le jaune d'abord | 2,74 | 80 % |
| L'équilibre calculé | 1,94 | 29 % |

### Limites

- Le modèle suppose que tous les joueurs lancent au même rythme.
- L'équilibre est approché : un joueur qui verrait et exploiterait tous les dés adverses gagnerait encore environ 0,15 point par manche.
- Il est calculé pour 3 joueurs. Le jeu réutilise la même stratégie à 2, 4 et 5 joueurs, où elle n'est pas optimale.

## Crédits et licence

Le principe du jeu est inspiré de *Caramba*, de Haim Shafir, édité par AMIGO. Triodeis est un projet amateur gratuit, sans lien avec l'auteur ni l'éditeur. Les textes, les dessins et le code sont originaux, sauf les polices : Dela Gothic One et Familjen Grotesk (licence OFL 1.1, voir `POLICES.txt`).

Code sous licence MIT, voir `LICENSE`.