from repositories.evolution_repository import get_next_numbers, get_previous_number
from repositories.pokemon_repository import get_pokemon_by_number
from schemas.pokemon import EvolutionNode
from services.pokemon_service import GEN1_MAX_NUMBER

UNKNOWN_NAME = "?"


class PokemonNotRegisteredError(Exception):
    """Le Pokémon demandé n'est pas enregistré localement."""


def find_chain_root(number: int) -> int:
    """Remonte les relations jusqu'au premier Pokémon de la chaîne."""
    visited = {number}
    previous = get_previous_number(number)
    while previous is not None and previous not in visited:
        visited.add(previous)
        number = previous
        previous = get_previous_number(number)
    return number


def build_evolution_node(number: int, visited: set[int] | None = None) -> EvolutionNode:
    """Construit récursivement l'arbre : chaque nœud liste ses évolutions directes,
    ce qui conserve les ramifications (ex : Évoli -> Aquali / Voltali / Pyroli)."""
    visited = visited or set()
    visited.add(number)

    pokemon = get_pokemon_by_number(number)
    name = pokemon["name_fr"] if pokemon else UNKNOWN_NAME  # non découvert -> "?"

    evolutions = [
        build_evolution_node(next_number, visited)
        for next_number in get_next_numbers(number)
        if next_number not in visited
    ]
    return EvolutionNode(number=number, name=name, evolutions=evolutions)


def get_evolution_chain(number: int) -> EvolutionNode:
    """Partie 20.3 : chaîne complète, lue uniquement dans SQLite.

    Les 3 Pokémon d'une même chaîne renvoient le même arbre, car on part
    toujours de la racine de la chaîne.
    """
    if not 1 <= number <= GEN1_MAX_NUMBER or get_pokemon_by_number(number) is None:
        raise PokemonNotRegisteredError(number)
    return build_evolution_node(find_chain_root(number))
