from repositories.stats_repository import (
    count_pokemons,
    count_pokemons_by_type,
    get_heaviest_pokemon,
    get_highest_number_pokemon,
    get_tallest_pokemon,
)
from schemas.stats import PokedexRecords, PokedexStats

GEN1_TOTAL = 151


def get_overview() -> PokedexStats:
    """Partie 18.1 : découverts, restants et pourcentage de complétion."""
    discovered = count_pokemons()
    return PokedexStats(
        discovered=discovered,
        remaining=GEN1_TOTAL - discovered,
        completion_percentage=round(discovered / GEN1_TOTAL * 100, 1),
    )


def get_types_distribution() -> dict[str, int]:
    """Partie 18.2 : nombre de Pokémon par type ({} si la base est vide)."""
    return count_pokemons_by_type()


def get_records() -> PokedexRecords:
    """Partie 18.3 : records calculés par des requêtes SQL (None si base vide)."""
    return PokedexRecords(
        tallest=get_tallest_pokemon(),
        heaviest=get_heaviest_pokemon(),
        highest_number=get_highest_number_pokemon(),
    )
