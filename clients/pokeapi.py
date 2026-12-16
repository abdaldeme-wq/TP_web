import requests

POKEAPI_BASE_URL = "https://pokeapi.co/api/v2"
TIMEOUT = 10  # secondes


def _get_json_from_url(url: str) -> dict:
    """Effectue un GET sur une URL de PokéAPI et renvoie le JSON.

    Lève requests.HTTPError si PokéAPI répond avec une erreur (ex : 404),
    ou requests.RequestException si PokéAPI est injoignable.
    """
    # Effectuer la requête HTTP
    response = requests.get(url, timeout=TIMEOUT)

    # Détecter les erreurs HTTP (404, 500...)
    response.raise_for_status()

    # Renvoyer les données JSON
    return response.json()


def _get_json(path: str) -> dict:
    """Construit l'URL à partir d'un chemin (ex : "pokemon/25") puis appelle PokéAPI."""
    return _get_json_from_url(f"{POKEAPI_BASE_URL}/{path}")


def get_pokemon_from_api(number: int) -> dict:
    """Informations principales : id, name, types, sprites, height, weight."""
    return _get_json(f"pokemon/{number}")


def get_pokemon_species_from_api(number: int) -> dict:
    """Espèce du Pokémon : noms traduits, evolves_from_species et evolution_chain."""
    return _get_json(f"pokemon-species/{number}")


def get_type_from_api(type_name: str) -> dict:
    """Type (ex : electric) : contient ses noms traduits (names)."""
    return _get_json(f"type/{type_name}")


def get_evolution_chain_from_api(url: str) -> dict:
    """Chaîne d'évolution complète, à partir de l'URL fournie par l'espèce
    (species["evolution_chain"]["url"])."""
    return _get_json_from_url(url)


def get_item_from_api(item_name: str) -> dict:
    """Partie 22 : objet (ex : poke-ball) : category, names, game_indices, prices."""
    return _get_json(f"item/{item_name}")


def get_item_category_from_api(url: str) -> dict:
    """Partie 22 : catégorie d'objets (ex : standard-balls) : contient la liste items."""
    return _get_json_from_url(url)


def get_attack_from_api(url: str) -> dict:
    """Partie 21 : fiche détaillée d'une attaque, à partir de l'URL fournie
    dans l'attribut moves du Pokémon (moves[i]["move"]["url"]).
    Contient : id, name, names (traductions), type, power, accuracy, pp."""
    return _get_json_from_url(url)
