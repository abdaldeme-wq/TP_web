from pydantic import BaseModel


class Attack(BaseModel):
    """Partie 21 : attaque enregistrée dans la table attacks."""

    id: int
    name: str
    name_fr: str
    type: str                    # type traduit en français (ex : "Plante")
    power: int | None = None     # None pour les attaques sans dégâts (ex : Rugissement)
    accuracy: int | None = None  # None pour les attaques qui ne ratent jamais
    pp: int | None = None
