from db.database import get_connection


def insert_evolutions(evolutions: list[dict]) -> None:
    """Enregistre des relations d'évolution ; les doublons sont ignorés
    grâce à l'index unique (from_number, to_number)."""
    with get_connection() as connection:
        connection.executemany(
            "INSERT OR IGNORE INTO pokemon_evolutions (from_number, to_number) "
            "VALUES (:from_number, :to_number)",
            evolutions,
        )


def get_previous_number(number: int) -> int | None:
    """Numéro du Pokémon dont `number` évolue, ou None s'il est à la base de la chaîne."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT from_number FROM pokemon_evolutions WHERE to_number = ? "
            "ORDER BY from_number LIMIT 1",
            (number,),
        ).fetchone()
    return row["from_number"] if row else None


def get_next_numbers(number: int) -> list[int]:
    """Numéros des évolutions directes possibles de `number`."""
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT to_number FROM pokemon_evolutions WHERE from_number = ? "
            "ORDER BY to_number",
            (number,),
        ).fetchall()
    return [row["to_number"] for row in rows]
