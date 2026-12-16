from pydantic import BaseModel


class Ball(BaseModel):
    """Partie 22 : Ball de Pokémon Rouge/Bleu enregistrée dans la table balls."""

    id: int
    name: str
    name_fr: str
    purchase_price: int  # prix d'achat dans Rouge/Bleu (0 si absent)
    sell_price: int      # prix de vente dans Rouge/Bleu (0 si absent)
