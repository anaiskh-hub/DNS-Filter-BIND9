"""STUB TEMPORAIRE de la table `utilisateurs` (propriété du membre 4).

Sert uniquement à ce que les clés étrangères `cree_par` / `utilisateur_id`
fonctionnent en attendant son vrai modèle. À SUPPRIMER dès qu'il est fusionné.
"""
from app.extensions import db


class Utilisateur(db.Model):
    __tablename__ = "utilisateurs"

    id = db.Column(db.Integer, primary_key=True)
    nom_utilisateur = db.Column(db.String(80), unique=True, nullable=False)