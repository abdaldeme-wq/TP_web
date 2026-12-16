import requests

from clients.pokeapi import get_item_category_from_api, get_item_from_api
from repositories.ball_repository import save_balls
from schemas.ball import Ball
from services.pokemon_service import PokeApiError, PokeApiUnavailableError, get_french_name

STARTING_BALL = "poke-ball"     # point de départ fourni par l'énoncé
GENERATION_1 = "generation-i"
RED_BLUE = "red-blue"           # version de Pokémon Rouge/Bleu dans PokéAPI


def is_in_generation_1(item: dict) -> bool:
    """Une Ball existe en Gen 1 si game_indices contient generation-i
    (ex : la Parc Ball n'y figure pas, elle est exclue)."""
    return any(
        entry["generation"]["name"] == GENERATION_1 for entry in item["game_indices"]
    )


def get_red_blue_prices(item: dict) -> tuple[int, int]:
    """Prix d'achat et de vente dans Rouge/Bleu ; 0 si absents (ou null)."""
    for price in item["prices"]:
        if price["version_group"]["name"] == RED_BLUE:
            return price["purchase_price"] or 0, price["sell_price"] or 0
    return 0, 0


def to_ball(item: dict) -> Ball:
    """Convertit un objet PokéAPI au format de l'application."""
    purchase_price, sell_price = get_red_blue_prices(item)
    return Ball(
        id=item["id"],
        name=item["name"],
        name_fr=get_french_name(item["names"], item["name"]),
        purchase_price=purchase_price,
        sell_price=sell_price,
    )


def scan_balls() -> list[Ball]:
    """Partie 22.1 : récupère les Balls de Rouge/Bleu et les enregistre.

    Méthode : la Poké Ball indique sa catégorie (standard-balls), et cette
    catégorie liste toutes les Balls. On ne lit donc que les objets de cette
    catégorie, pas tout le catalogue de PokéAPI.
    """
    try:
        # 1. La Poké Ball donne l'URL de sa catégorie
        poke_ball = get_item_from_api(STARTING_BALL)
        category = get_item_category_from_api(poke_ball["category"]["url"])

        # 2. Chaque Ball de la catégorie : on garde celles de la Gen 1
        items = [get_item_from_api(entry["name"]) for entry in category["items"]]
    except requests.HTTPError:
        raise PokeApiError(STARTING_BALL)
    except requests.RequestException:
        raise PokeApiUnavailableError(STARTING_BALL)

    balls = [to_ball(item) for item in items if is_in_generation_1(item)]

    # 3. Enregistrement dans SQLite
    save_balls([ball.model_dump() for ball in balls])
    return balls
