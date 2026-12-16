from db.database import get_connection


def count_pokemons() -> int:
    """Nombre de Pokémon enregistrés."""
    with get_connection() as connection:
        return connection.execute("SELECT COUNT(*) FROM pokemon").fetchone()[0]


def count_pokemons_by_type() -> dict[str, int]:
    """Nombre de Pokémon par type.

    Les types sont stockés en texte JSON (ex : '["Sol", "Roche"]') :
    json_each() les éclate en une ligne par type, donc un Pokémon à deux types
    est compté dans chacun d'eux.
    """
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT t.value AS type_name, COUNT(*) AS total
            FROM pokemon, json_each(pokemon.types) AS t
            GROUP BY t.value
            ORDER BY total DESC, type_name
            """
        ).fetchall()
    return {row["type_name"]: row["total"] for row in rows}


def get_tallest_pokemon() -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT number, name_fr, height FROM pokemon "
            "ORDER BY height DESC, number LIMIT 1"
        ).fetchone()
    return dict(row) if row else None


def get_heaviest_pokemon() -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT number, name_fr, weight FROM pokemon "
            "ORDER BY weight DESC, number LIMIT 1"
        ).fetchone()
    return dict(row) if row else None


def get_highest_number_pokemon() -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT number, name_fr FROM pokemon ORDER BY number DESC LIMIT 1"
        ).fetchone()
    return dict(row) if row else None
