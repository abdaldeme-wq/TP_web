from pydantic import BaseModel


class PokedexStats(BaseModel):
    """Partie 18.1 : vue d'ensemble du Pokédex."""

    discovered: int
    remaining: int
    completion_percentage: float


class TallestRecord(BaseModel):
    number: int
    name_fr: str
    height: int


class HeaviestRecord(BaseModel):
    number: int
    name_fr: str
    weight: int


class HighestNumberRecord(BaseModel):
    number: int
    name_fr: str


class PokedexRecords(BaseModel):
    """Partie 18.3 : records parmi les Pokémon découverts (null si base vide)."""

    tallest: TallestRecord | None = None
    heaviest: HeaviestRecord | None = None
    highest_number: HighestNumberRecord | None = None
