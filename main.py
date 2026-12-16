from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from core.security import verify_token
from repositories.attack_repository import get_attack_by_id, get_attacks_by_pokemon
from repositories.ball_repository import get_all_balls
from repositories.pokemon_repository import (
    get_all_pokemons,
    get_pokemon_by_number,
    get_pokemons_by_attack,
    search_pokemons,
)
from schemas.attack import Attack
from schemas.ball import Ball
from schemas.pokemon import EvolutionNode, Pokemon, PokemonSearchResult
from schemas.stats import PokedexRecords, PokedexStats
from services.ball_service import scan_balls
from services.evolution_service import PokemonNotRegisteredError, get_evolution_chain
from services.pokemon_service import (
    PokeApiError,
    PokeApiUnavailableError,
    PokemonAlreadyExistsError,
    PokemonNotFoundError,
    scan_pokemon,
)
from services.stats_service import get_overview, get_records, get_types_distribution

app = FastAPI()

# Partie 16 : autoriser les pages HTML (autre origine) à appeler l'API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def to_http_error(error: Exception) -> HTTPException:
    """Traduit une erreur métier du service en réponse HTTP."""
    if isinstance(error, PokemonAlreadyExistsError):
        return HTTPException(status_code=404, detail="Pokémon déjà enregistré")
    if isinstance(error, PokemonNotFoundError):
        return HTTPException(status_code=404, detail="Pokémon introuvable")
    if isinstance(error, PokeApiUnavailableError):
        return HTTPException(status_code=503, detail="PokéAPI est indisponible")
    return HTTPException(status_code=502, detail="Erreur renvoyée par PokéAPI")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/pokemons", response_model=list[Pokemon])
def list_pokemons():
    # Partie 14 : uniquement les Pokémon enregistrés dans SQLite, jamais PokéAPI
    return get_all_pokemons()


@app.get("/pokemons/{number}", response_model=Pokemon)
def get_pokemon(number: int):
    # Partie 13 : lecture dans SQLite uniquement, aucun appel à PokéAPI
    pokemon = get_pokemon_by_number(number)
    if pokemon is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")
    return pokemon


# Partie 15 : le scan est protégé par le jeton Bearer
@app.get(
    "/pokemons/{number}/scan",
    response_model=Pokemon,
    dependencies=[Depends(verify_token)],
)
def scan(number: int):
    try:
        return scan_pokemon(number)
    except (PokemonAlreadyExistsError, PokemonNotFoundError,
            PokeApiError, PokeApiUnavailableError) as error:
        raise to_http_error(error)


# --- Partie 18 : statistiques (calculées uniquement depuis SQLite) ---

@app.get("/stats", response_model=PokedexStats)
def stats():
    return get_overview()


@app.get("/stats/types", response_model=dict[str, int])
def stats_types():
    return get_types_distribution()


@app.get("/stats/records", response_model=PokedexRecords)
def stats_records():
    return get_records()


# --- Partie 19 : recherche avancée ---

@app.get("/search", response_model=PokemonSearchResult)
def search(
    name: Optional[str] = None,
    type: Optional[str] = None,
    min_height: Optional[int] = None,   # en cm
    max_height: Optional[int] = None,   # en cm
    min_weight: Optional[float] = None,  # en kg
    max_weight: Optional[float] = None,  # en kg
):
    # Les poids sont saisis en kg mais stockés en grammes dans SQLite
    results = search_pokemons(
        name=name,
        type_name=type,
        min_height=min_height,
        max_height=max_height,
        min_weight=round(min_weight * 1000) if min_weight is not None else None,
        max_weight=round(max_weight * 1000) if max_weight is not None else None,
    )
    return {"count": len(results), "results": results}


# --- Partie 20 : chaîne d'évolution (lecture SQLite uniquement) ---

@app.get("/pokemons/{number}/evolutions", response_model=EvolutionNode)
def evolutions(number: int):
    try:
        return get_evolution_chain(number)
    except PokemonNotRegisteredError:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")


# --- Partie 21 : attaques (lecture SQLite uniquement) ---

@app.get("/pokemons/{number}/attacks", response_model=list[Attack])
def pokemon_attacks(number: int):
    # 21.3 : attaques du Pokémon, via les tables pokemon, pokemon_attacks et attacks
    if get_pokemon_by_number(number) is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")
    return get_attacks_by_pokemon(number)


@app.get("/attacks/{attack_id}/pokemons", response_model=list[Pokemon])
def attack_pokemons(attack_id: int):
    # 21.4 : Pokémon enregistrés qui possèdent cette attaque
    if get_attack_by_id(attack_id) is None:
        raise HTTPException(status_code=404, detail="Attaque non enregistrée")
    return get_pokemons_by_attack(attack_id)


# --- Partie 22 : Balls de première génération ---

@app.get("/balls/scan", response_model=list[Ball], dependencies=[Depends(verify_token)])
def balls_scan():
    # 22.1 : récupère les Balls de Rouge/Bleu sur PokéAPI et les enregistre
    try:
        return scan_balls()
    except (PokeApiError, PokeApiUnavailableError) as error:
        raise to_http_error(error)


@app.get("/balls", response_model=list[Ball])
def list_balls():
    # 22.2 : uniquement les Balls présentes dans SQLite, jamais PokéAPI
    return get_all_balls()
