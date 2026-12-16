import requests

from clients.pokeapi import (
    get_attack_from_api,
    get_evolution_chain_from_api,
    get_pokemon_from_api,
    get_pokemon_species_from_api,
    get_type_from_api,
)
from repositories.attack_repository import (
    get_attack_by_id,
    insert_attack,
    insert_pokemon_attacks,
)
from repositories.evolution_repository import insert_evolutions
from repositories.pokemon_repository import get_pokemon_by_number, insert_pokemon
from repositories.pokemon_type_repository import get_type_by_name, insert_type
from schemas.attack import Attack
from schemas.pokemon import Pokemon, PokemonEvolution, PokemonType

GEN1_MAX_NUMBER = 151


# --- Erreurs métier : le service ne connaît pas HTTP, main.py les traduit ---

class PokemonAlreadyExistsError(Exception):
    """Le Pokémon est déjà enregistré dans le Pokédex."""


class PokemonNotFoundError(Exception):
    """Le Pokémon n'existe pas chez PokéAPI."""


class PokeApiError(Exception):
    """PokéAPI a renvoyé une erreur."""


class PokeApiUnavailableError(Exception):
    """PokéAPI est injoignable."""


# --- Normalisation des données (partie 11) ---

def get_french_name(names: list[dict], default: str) -> str:
    """Cherche l'entrée dont language.name == "fr" ; sinon renvoie le nom par défaut."""
    for entry in names:
        if entry["language"]["name"] == "fr":
            return entry["name"]
    return default


def get_number_from_url(url: str) -> int:
    """L'URL se termine par le numéro : ".../pokemon-species/172/" -> 172."""
    return int(url.rstrip("/").split("/")[-1])


def get_evolves_from_number(species: dict) -> int | None:
    """Numéro du Pokémon dont il évolue, limité à la Gen 1 (1 à 151)."""
    parent = species["evolves_from_species"]
    if parent is None:
        return None  # pas d'évolution précédente (ex : Bulbizarre)

    number = get_number_from_url(parent["url"])

    # Pré-évolution ajoutée après la Gen 1 (ex : Pichu #172) -> ignorée
    if number > GEN1_MAX_NUMBER:
        return None
    return number


def translate_type(type_name: str) -> str:
    """Traduit un type en français en passant par le cache SQLite (partie 12.5)."""
    # 1. Type déjà en cache : on réutilise sa traduction, sans appeler PokéAPI
    cached_type = get_type_by_name(type_name)
    if cached_type is not None:
        return cached_type["name_fr"]

    # 2. Type absent : on interroge PokéAPI puis on l'enregistre pour la suite
    type_data = get_type_from_api(type_name)
    pokemon_type = PokemonType(
        id=type_data["id"],
        name=type_data["name"],
        name_fr=get_french_name(type_data["names"], type_name),
    )
    insert_type(pokemon_type.model_dump())
    return pokemon_type.name_fr


def extract_evolutions(chain_link: dict) -> list[PokemonEvolution]:
    """Parcourt récursivement la chaîne d'évolution de PokéAPI (partie 20.2).

    Chaque maillon contient "species" et "evolves_to" (liste de maillons),
    ce qui gère les chaînes à plusieurs étapes et les ramifications (Évoli).
    Seules les relations entre deux Pokémon de la Gen 1 sont conservées.
    """
    evolutions = []
    from_number = get_number_from_url(chain_link["species"]["url"])

    for next_link in chain_link["evolves_to"]:
        to_number = get_number_from_url(next_link["species"]["url"])
        if from_number <= GEN1_MAX_NUMBER and to_number <= GEN1_MAX_NUMBER:
            evolutions.append(
                PokemonEvolution(from_number=from_number, to_number=to_number)
            )
        # On continue la descente : la suite de la chaîne peut être en Gen 1
        # même si ce maillon ne l'est pas (ex : Pichu #172 -> Pikachu -> Raichu)
        evolutions.extend(extract_evolutions(next_link))

    return evolutions


def save_attack_if_missing(url: str) -> int:
    """Partie 21.2 : enregistre l'attaque si elle n'est pas encore en base,
    puis renvoie son identifiant (même principe de cache que translate_type)."""
    # L'identifiant est à la fin de l'URL : ".../move/22/" -> 22
    attack_id = get_number_from_url(url)

    # 2. Attaque déjà enregistrée : aucun appel à PokéAPI
    if get_attack_by_id(attack_id) is not None:
        return attack_id

    # 3. Attaque absente : on récupère sa fiche détaillée puis on l'enregistre
    attack_data = get_attack_from_api(url)
    attack = Attack(
        id=attack_data["id"],
        name=attack_data["name"],
        name_fr=get_french_name(attack_data["names"], attack_data["name"]),
        type=translate_type(attack_data["type"]["name"]),
        power=attack_data["power"],
        accuracy=attack_data["accuracy"],
        pp=attack_data["pp"],
    )
    insert_attack(attack.model_dump())
    return attack_id


def fetch_pokemon(number: int) -> tuple[Pokemon, list[PokemonEvolution], list[int]]:
    """Récupère un Pokémon, sa chaîne d'évolution et ses attaques sur PokéAPI,
    puis les convertit au format de l'application."""
    try:
        data = get_pokemon_from_api(number)
        species = get_pokemon_species_from_api(number)
        types_fr = [translate_type(t["type"]["name"]) for t in data["types"]]

        # Partie 20.2 : chaîne d'évolution complète via l'URL fournie par l'espèce
        evolutions = []
        if species.get("evolution_chain"):
            chain = get_evolution_chain_from_api(species["evolution_chain"]["url"])
            evolutions = extract_evolutions(chain["chain"])

        # Partie 21.2 : 1. extraire les attaques de l'attribut moves
        attack_ids = [save_attack_if_missing(move["move"]["url"]) for move in data["moves"]]
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            raise PokemonNotFoundError(number)
        raise PokeApiError(number)
    except requests.RequestException:
        raise PokeApiUnavailableError(number)

    pokemon = Pokemon(
        number=data["id"],
        name=data["name"],
        name_fr=get_french_name(species["names"], data["name"]),
        types=types_fr,
        image_url=data["sprites"]["front_default"] or "",
        height=data["height"] * 10,    # décimètres -> centimètres
        weight=data["weight"] * 100,   # hectogrammes -> grammes
        evolves_from_number=get_evolves_from_number(species),
    )
    return pokemon, evolutions, attack_ids


# --- Règles métier du scan (partie 12) ---

def scan_pokemon(number: int) -> Pokemon:
    """Scanne UN Pokémon : vérifie l'absence de doublon, le récupère et l'enregistre."""
    # 0. Le Pokédex se limite à la première génération (1 à 151)
    if not 1 <= number <= GEN1_MAX_NUMBER:
        raise PokemonNotFoundError(number)

    # 1. Déjà enregistré -> pas de doublon
    if get_pokemon_by_number(number) is not None:
        raise PokemonAlreadyExistsError(number)

    # 2-3. Absent -> récupérer les données externes et les normaliser
    pokemon, evolutions, attack_ids = fetch_pokemon(number)

    # 4. Enregistrer la fiche, les relations d'évolution (partie 20)
    #    et les associations Pokémon <-> attaques (partie 21.2)
    insert_pokemon(pokemon.model_dump())
    insert_evolutions([evolution.model_dump() for evolution in evolutions])
    insert_pokemon_attacks(pokemon.number, attack_ids)

    # 5. Renvoyer les données enregistrées
    return pokemon
