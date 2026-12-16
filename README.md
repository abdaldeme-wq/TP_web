# Pokédex — API REST (FastAPI)

Backend d'un Pokédex de la **première génération** (151 Pokémon), réalisé dans le cadre du TP
« Développer un Pokédex avec une API REST » (ENSEA, FISA 3A).

Technologies : **Python, FastAPI, Pydantic, SQLite, requests** et **[PokéAPI](https://pokeapi.co/)**.

Le Pokédex est vide au départ : un Pokémon n'est récupéré sur PokéAPI qu'au moment où un
utilisateur demande son **scan**, puis il est enregistré dans SQLite.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python create_database.py
```

## Lancement

```bash
fastapi dev main.py
```

Documentation interactive : http://127.0.0.1:8000/docs

## Routes

| Méthode | Route | Description | Protégée |
|---|---|---|---|
| GET | `/health` | État de l'API : `{"status": "ok"}` | Non |
| GET | `/pokemons` | Liste des Pokémon enregistrés dans SQLite | Non |
| GET | `/pokemons/{number}` | Fiche d'un Pokémon enregistré (404 s'il est absent) | Non |
| GET | `/pokemons/{number}/scan` | Récupère un Pokémon (et sa chaîne d'évolution) sur PokéAPI et l'enregistre | **Oui** |
| GET | `/pokemons/{number}/evolutions` | Chaîne d'évolution complète lue dans SQLite (`?` pour les non découverts, 404 si absent) | Non |
| GET | `/stats` | Découverts, restants (sur 151) et pourcentage de complétion | Non |
| GET | `/stats/types` | Nombre de Pokémon par type | Non |
| GET | `/stats/records` | Plus grand, plus lourd et plus grand numéro découverts | Non |
| GET | `/search` | Recherche : `name`, `type`, `min_height`/`max_height` (cm), `min_weight`/`max_weight` (kg) | Non |
| GET | `/pokemons/{number}/attacks` | Attaques d'un Pokémon enregistré (404 s'il est absent) | Non |
| GET | `/attacks/{attack_id}/pokemons` | Pokémon enregistrés qui possèdent cette attaque (404 si l'attaque est inconnue) | Non |
| GET | `/balls/scan` | Récupère les Balls de Pokémon Rouge/Bleu sur PokéAPI et les enregistre | **Oui** |
| GET | `/balls` | Liste des Balls enregistrées dans SQLite | Non |

Les routes de scan exigent l'en-tête :

```
Authorization: Bearer ENSEA2026
```

Codes d'erreur : `401` jeton absent ou invalide, `404` Pokémon inexistant, non enregistré ou
déjà enregistré, `502` erreur de PokéAPI, `503` PokéAPI indisponible.

## Architecture

```
pokedex/
├── main.py                          # Application FastAPI et routes HTTP
├── create_database.py               # Création des tables SQLite
├── schemas/
│   ├── pokemon.py                   # Modèles Pydantic (Pokemon, PokemonType, recherche, évolutions)
│   ├── stats.py                     # Modèles Pydantic des statistiques
│   ├── attack.py                    # Modèle Pydantic d'une attaque
│   └── ball.py                      # Modèle Pydantic d'une Ball
├── services/
│   ├── pokemon_service.py           # Logique métier du scan et normalisation
│   ├── stats_service.py             # Statistiques du Pokédex
│   ├── evolution_service.py         # Construction de l'arbre d'évolution
│   └── ball_service.py              # Scan des Balls de Rouge/Bleu
├── repositories/
│   ├── pokemon_repository.py        # Requêtes SQL sur la table pokemon (dont la recherche)
│   ├── pokemon_type_repository.py   # Requêtes SQL sur le cache pokemon_types
│   ├── stats_repository.py          # Requêtes SQL des statistiques
│   ├── evolution_repository.py      # Requêtes SQL sur la table pivot pokemon_evolutions
│   ├── attack_repository.py         # Requêtes SQL sur attacks et pokemon_attacks
│   └── ball_repository.py           # Requêtes SQL sur la table balls
├── clients/
│   └── pokeapi.py                   # Communication avec PokéAPI
├── db/
│   └── database.py                  # Connexion SQLite
└── core/
    └── security.py                  # Vérification du jeton Bearer
```

Trajet d'un scan : route FastAPI → service métier → client PokéAPI et repository → PokéAPI et SQLite.

## Données enregistrées

Chaque fiche contient : numéro, nom PokéAPI, **nom français**, **types traduits en français**,
image, taille (cm), poids (g) et numéro de l'évolution précédente. Les pré-évolutions ajoutées
après la Gen 1 (ex : Pichu #172 pour Pikachu) sont ignorées.

Les traductions de types sont mises en **cache dans SQLite** (table `pokemon_types`) : chaque type
n'est demandé qu'une seule fois à PokéAPI, même après un redémarrage du serveur.

## Évolutions

Lors d'un scan, la chaîne d'évolution complète est récupérée (`evolution_chain` de l'espèce) et
chaque relation directe entre deux Pokémon de la Gen 1 est enregistrée dans la table pivot
`pokemon_evolutions` (`from_number`, `to_number`), protégée contre les doublons par un index
unique. Les évolutions futures sont donc connues même si ces Pokémon n'ont pas encore été scannés.

## Attaques

Lors d'un scan, les attaques de l'attribut `moves` sont parcourues. Une attaque déjà présente dans
la table `attacks` est réutilisée sans appel à PokéAPI ; sinon sa fiche détaillée est récupérée
(nom français, type traduit via le cache des types, puissance, précision, PP) puis enregistrée.
La table `pokemon_attacks` associe chaque Pokémon à ses attaques (index unique contre les doublons).

## Balls

`/balls/scan` part de l'objet `poke-ball`, lit sa catégorie (`standard-balls`) et ne récupère que les
objets de cette catégorie, sans parcourir tout le catalogue. Seules les Balls présentes en
première génération (`game_indices` contient `generation-i`) sont gardées, avec leurs prix de
Rouge/Bleu (`0` si PokéAPI n'en donne pas, comme pour la Poké Ball et la Master Ball).
