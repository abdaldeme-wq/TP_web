from db.database import get_connection


def get_attack_by_id(attack_id: int) -> dict | None:
    """Renvoie l'attaque enregistrée sous cet identifiant, ou None si elle est absente."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM attacks WHERE id = ?", (attack_id,)
        ).fetchone()
    return dict(row) if row else None


def insert_attack(attack: dict) -> None:
    """Enregistre une attaque dans la table attacks."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO attacks (id, name, name_fr, type, power, accuracy, pp)
            VALUES (:id, :name, :name_fr, :type, :power, :accuracy, :pp)
            """,
            attack,
        )


def insert_pokemon_attacks(pokemon_id: int, attack_ids: list[int]) -> None:
    """Associe un Pokémon à ses attaques ; les doublons sont ignorés
    grâce à l'index unique (pokemon_id, attack_id)."""
    with get_connection() as connection:
        connection.executemany(
            "INSERT OR IGNORE INTO pokemon_attacks (pokemon_id, attack_id) VALUES (?, ?)",
            [(pokemon_id, attack_id) for attack_id in attack_ids],
        )


def get_attacks_by_pokemon(number: int) -> list[dict]:
    """Partie 21.3 : attaques d'un Pokémon, en joignant les 3 tables
    pokemon -> pokemon_attacks -> attacks."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT attacks.*
            FROM pokemon
            JOIN pokemon_attacks ON pokemon_attacks.pokemon_id = pokemon.number
            JOIN attacks ON attacks.id = pokemon_attacks.attack_id
            WHERE pokemon.number = ?
            ORDER BY attacks.name_fr
            """,
            (number,),
        ).fetchall()
    return [dict(row) for row in rows]
