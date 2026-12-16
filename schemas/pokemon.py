from pydantic import BaseModel


class Pokemon(BaseModel):
    """Fiche d'un Pokémon telle que renvoyée par l'API."""

    number: int
    name: str
    name_fr: str
    types: list[str]
    image_url: str
    height: int
    weight: int
    evolves_from_number: int | None = None


class PokemonType(BaseModel):
    """Type de Pokémon mis en cache dans SQLite (ex : electric -> Électrik)."""

    id: int
    name: str
    name_fr: str


# --- Partie 19 : recherche avancée ---

class PokemonSearchItem(BaseModel):
    """Résumé d'un Pokémon renvoyé par la recherche."""

    number: int
    name_fr: str
    types: list[str]
    height: int
    weight: int


class PokemonSearchResult(BaseModel):
    count: int
    results: list[PokemonSearchItem]


# --- Partie 20 : chaîne d'évolution ---

class EvolutionNode(BaseModel):
    """Une étape de la chaîne d'évolution et ses évolutions possibles."""

    number: int
    name: str  # nom français, ou "?" si le Pokémon n'est pas encore découvert
    evolutions: list["EvolutionNode"] = []


class PokemonEvolution(BaseModel):
    """Relation d'évolution directe : from_number évolue en to_number."""

    from_number: int
    to_number: int
