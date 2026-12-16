import sqlite3


connection = sqlite3.connect("pokedex.db")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon (
        number INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        types TEXT NOT NULL,
        image_url TEXT NOT NULL,
        height INTEGER NOT NULL,
        weight INTEGER NOT NULL,
        evolves_from_number INTEGER
    )
""")

# Partie 12.5 : cache des traductions de types
cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_types (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL
    )
""")

# Partie 20.1 : table pivot des évolutions (relation directe from -> to)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_evolutions (
        from_number INTEGER NOT NULL,
        to_number INTEGER NOT NULL
    )
""")

# Index unique : une même relation ne peut pas être enregistrée deux fois
cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_pokemon_evolutions_unique
    ON pokemon_evolutions (from_number, to_number)
""")

# Partie 21.2 : attaques et association Pokémon <-> attaques
cursor.execute("""
    CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        type TEXT NOT NULL,
        power INTEGER,
        accuracy INTEGER,
        pp INTEGER
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_attacks (
        pokemon_id INTEGER NOT NULL,
        attack_id INTEGER NOT NULL
    )
""")

# Index unique : un Pokémon ne peut pas avoir deux fois la même attaque
cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_pokemon_attacks_unique
    ON pokemon_attacks (pokemon_id, attack_id)
""")

# Partie 22 : Balls de première génération (Pokémon Rouge/Bleu)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS balls (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        purchase_price INTEGER NOT NULL,
        sell_price INTEGER NOT NULL
    )
""")

connection.commit()
connection.close()

print("Base de données créée avec succès.")
