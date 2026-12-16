from db.database import get_connection


def save_balls(balls: list[dict]) -> None:
    """Enregistre les Balls. INSERT OR REPLACE : relancer le scan met
    les Balls à jour au lieu de provoquer une erreur de doublon."""
    with get_connection() as connection:
        connection.executemany(
            """
            INSERT OR REPLACE INTO balls (id, name, name_fr, purchase_price, sell_price)
            VALUES (:id, :name, :name_fr, :purchase_price, :sell_price)
            """,
            balls,
        )


def get_all_balls() -> list[dict]:
    """Partie 22.2 : toutes les Balls enregistrées, triées par identifiant."""
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM balls ORDER BY id").fetchall()
    return [dict(row) for row in rows]
