import json
import sqlite3

from db.database import get_connection


def _row_to_dict(row: sqlite3.Row) -> dict:
    """Convertit une ligne SQLite en dictionnaire Python."""
    pokemon = dict(row)
    # Les types sont stockés en texte JSON : on les reconvertit en liste
    pokemon["types"] = json.loads(pokemon["types"])
    return pokemon


def get_pokemon_by_number(number: int) -> dict | None:
    """Renvoie le Pokémon enregistré sous ce numéro, ou None s'il est absent."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM pokemon WHERE number = ?", (number,)
        ).fetchone()
    return _row_to_dict(row) if row else None


def get_all_pokemons() -> list[dict]:
    """Renvoie tous les Pokémon enregistrés, triés par numéro."""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM pokemon ORDER BY number"
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_pokemons_by_attack(attack_id: int) -> list[dict]:
    """Partie 21.4 : Pokémon enregistrés qui possèdent cette attaque."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT pokemon.*
            FROM pokemon
            JOIN pokemon_attacks ON pokemon_attacks.pokemon_id = pokemon.number
            WHERE pokemon_attacks.attack_id = ?
            ORDER BY pokemon.number
            """,
            (attack_id,),
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def insert_pokemon(pokemon: dict) -> None:
    """Enregistre une fiche Pokémon dans la base."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO pokemon
                (number, name, name_fr, types, image_url, height, weight, evolves_from_number)
            VALUES
                (:number, :name, :name_fr, :types, :image_url, :height, :weight, :evolves_from_number)
            """,
            {**pokemon, "types": json.dumps(pokemon["types"], ensure_ascii=False)},
        )


def search_pokemons(
    name: str | None = None,
    type_name: str | None = None,
    min_height: int | None = None,
    max_height: int | None = None,
    min_weight: int | None = None,
    max_weight: int | None = None,
) -> list[dict]:
    """Recherche multicritère parmi les Pokémon enregistrés.

    Les tailles sont en centimètres et les poids en grammes (unités de la base).
    Chaque critère est facultatif : seuls ceux fournis sont ajoutés au WHERE.
    """
    conditions = []
    parameters = []

    if name:
        # Nom français, même partiel (LIKE '%pika%')
        conditions.append("name_fr LIKE ?")
        parameters.append(f"%{name}%")
    if type_name:
        # Le Pokémon doit posséder ce type dans sa liste JSON
        conditions.append(
            "EXISTS (SELECT 1 FROM json_each(pokemon.types) WHERE LOWER(value) = LOWER(?))"
        )
        parameters.append(type_name)
    if min_height is not None:
        conditions.append("height >= ?")
        parameters.append(min_height)
    if max_height is not None:
        conditions.append("height <= ?")
        parameters.append(max_height)
    if min_weight is not None:
        conditions.append("weight >= ?")
        parameters.append(min_weight)
    if max_weight is not None:
        conditions.append("weight <= ?")
        parameters.append(max_weight)

    query = "SELECT * FROM pokemon"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY number"

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()
    return [_row_to_dict(row) for row in rows]
