"""Modèles du module « Administration et gestion du filtrage » (membre 3).

Priorité de décision lors de la génération RPZ :
    exception > whitelist > blacklist > comportement par défaut
"""
import ipaddress
import re
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Index, UniqueConstraint, func
from sqlalchemy.orm import validates

from app.extensions import db

TYPES_LISTE = ("blacklist", "whitelist")
ORIGINES_LISTE = ("locale", "importee")
STATUTS_CONFIG = ("en_attente", "appliquee", "erreur")

_LABEL = re.compile(r"^(?!-)[a-z0-9-]{1,63}(?<!-)$")


def _maintenant():
    return datetime.now(timezone.utc)


def normaliser_domaine(valeur):
    """Nettoie et valide un nom de domaine. Lève ValueError s'il est invalide.

    - minuscules, sans espaces, sans point final
    - un éventuel préfixe '*.' est retiré (les sous-domaines sont gérés par
      la colonne `inclure_sous_domaines`)
    """
    if not isinstance(valeur, str):
        raise ValueError(f"Domaine invalide : {valeur!r}")
    domaine = valeur.strip().lower().rstrip(".")
    if domaine.startswith("*."):
        domaine = domaine[2:]
    labels = domaine.split(".")
    if (
        not domaine
        or len(domaine) > 253
        or len(labels) < 2
        or not all(_LABEL.match(label) for label in labels)
        or labels[-1].isdigit()  # refuse les adresses IP
    ):
        raise ValueError(f"Domaine invalide : {valeur!r}")
    return domaine


def _check_in(colonne, valeurs):
    liste = ", ".join(f"'{v}'" for v in valeurs)
    return f"{colonne} IN ({liste})"


class Liste(db.Model):
    __tablename__ = "listes"
    __table_args__ = (
        CheckConstraint(_check_in("type", TYPES_LISTE), name="ck_listes_type"),
        CheckConstraint(_check_in("origine", ORIGINES_LISTE), name="ck_listes_origine"),
    )

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)
    type = db.Column(db.String(10), nullable=False)
    origine = db.Column(db.String(10), nullable=False, default="locale")
    description = db.Column(db.Text)
    actif = db.Column(db.Boolean, nullable=False, default=True)
    cree_par = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="SET NULL"))
    cree_le = db.Column(db.DateTime, nullable=False, default=_maintenant)
    modifie_le = db.Column(db.DateTime, nullable=False, default=_maintenant, onupdate=_maintenant)

    domaines = db.relationship(
        "Domaine", back_populates="liste", cascade="all, delete-orphan", passive_deletes=True
    )
    exceptions = db.relationship(
        "ExceptionRegle", back_populates="liste", cascade="all, delete-orphan", passive_deletes=True
    )
    # passive_deletes="all" : l'ORM ne touche pas aux liens, c'est la base qui
    # refuse (RESTRICT) la suppression d'une liste encore utilisée par un groupe.
    liens_groupes = db.relationship("GroupeListe", back_populates="liste", passive_deletes="all")


class Domaine(db.Model):
    __tablename__ = "domaines"
    __table_args__ = (
        UniqueConstraint("liste_id", "nom_domaine", name="uq_domaine_par_liste"),
        Index("ix_domaines_nom", "nom_domaine"),
    )

    id = db.Column(db.Integer, primary_key=True)
    liste_id = db.Column(db.Integer, db.ForeignKey("listes.id", ondelete="CASCADE"), nullable=False)
    nom_domaine = db.Column(db.String(253), nullable=False)
    inclure_sous_domaines = db.Column(db.Boolean, nullable=False, default=True)
    source = db.Column(db.String(100), nullable=False, default="manuel")
    maj_le = db.Column(db.DateTime, nullable=False, default=_maintenant, onupdate=_maintenant)

    liste = db.relationship("Liste", back_populates="domaines")

    @validates("nom_domaine")
    def _valider_nom(self, cle, valeur):
        return normaliser_domaine(valeur)


class Groupe(db.Model):
    __tablename__ = "groupes"
    __table_args__ = (CheckConstraint(_check_in("mode", TYPES_LISTE), name="ck_groupes_mode"),)

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    mode = db.Column(db.String(10), nullable=False, default="blacklist")
    ip_blocage = db.Column(db.String(45), nullable=False, default="0.0.0.0")
    cree_le = db.Column(db.DateTime, nullable=False, default=_maintenant)

    liens = db.relationship(
        "GroupeListe", back_populates="groupe", cascade="all, delete-orphan", passive_deletes=True
    )
    clients = db.relationship("Client", back_populates="groupe", passive_deletes="all")
    exceptions = db.relationship(
        "ExceptionRegle", back_populates="groupe", cascade="all, delete-orphan", passive_deletes=True
    )
    versions = db.relationship(
        "ConfigVersion", back_populates="groupe", cascade="all, delete-orphan", passive_deletes=True
    )

    @validates("ip_blocage")
    def _valider_ip(self, cle, valeur):
        return str(ipaddress.ip_address(valeur))

    def attacher_liste(self, liste, actif=True):
        """Associe une liste au groupe en vérifiant la cohérence mode/type."""
        if liste.type != self.mode:
            raise ValueError(
                f"Le groupe '{self.nom}' est en mode {self.mode} : "
                f"impossible d'y attacher la liste {liste.type} '{liste.nom}'."
            )
        with db.session.no_autoflush:
            lien = GroupeListe(liste=liste, actif=actif)
            self.liens.append(lien)  # ajoute aussi le lien à la session (cascade)
        return lien


class GroupeListe(db.Model):
    __tablename__ = "groupe_listes"

    groupe_id = db.Column(db.Integer, db.ForeignKey("groupes.id", ondelete="CASCADE"), primary_key=True)
    liste_id = db.Column(db.Integer, db.ForeignKey("listes.id", ondelete="RESTRICT"), primary_key=True)
    actif = db.Column(db.Boolean, nullable=False, default=True)

    groupe = db.relationship("Groupe", back_populates="liens")
    liste = db.relationship("Liste", back_populates="liens_groupes")


class ExceptionRegle(db.Model):
    """Exception : retire un domaine d'une liste (liste_id), l'autorise pour un
    groupe (groupe_id), ou les deux (la liste, uniquement dans ce groupe)."""

    __tablename__ = "exceptions"
    __table_args__ = (
        CheckConstraint("liste_id IS NOT NULL OR groupe_id IS NOT NULL", name="ck_exception_cible"),
    )

    id = db.Column(db.Integer, primary_key=True)
    liste_id = db.Column(db.Integer, db.ForeignKey("listes.id", ondelete="CASCADE"))
    groupe_id = db.Column(db.Integer, db.ForeignKey("groupes.id", ondelete="CASCADE"))
    nom_domaine = db.Column(db.String(253), nullable=False)
    cree_par = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="SET NULL"))
    cree_le = db.Column(db.DateTime, nullable=False, default=_maintenant)

    liste = db.relationship("Liste", back_populates="exceptions")
    groupe = db.relationship("Groupe", back_populates="exceptions")

    @validates("nom_domaine")
    def _valider_nom(self, cle, valeur):
        return normaliser_domaine(valeur)


# En SQL, NULL != NULL : un UNIQUE classique n'empêcherait pas les doublons
# quand liste_id ou groupe_id est vide. On unifie les NULL avec COALESCE.
Index(
    "uq_exception_cible_domaine",
    func.coalesce(ExceptionRegle.liste_id, 0),
    func.coalesce(ExceptionRegle.groupe_id, 0),
    ExceptionRegle.nom_domaine,
    unique=True,
)


class Client(db.Model):
    """Machine ou réseau identifié par son IP source (ou un CIDR)."""

    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)
    adresse = db.Column(db.String(49), unique=True, nullable=False)
    libelle = db.Column(db.String(100))
    groupe_id = db.Column(db.Integer, db.ForeignKey("groupes.id", ondelete="RESTRICT"), nullable=False)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="SET NULL"))

    groupe = db.relationship("Groupe", back_populates="clients")

    @validates("adresse")
    def _valider_adresse(self, cle, valeur):
        texte = str(valeur).strip()
        if "/" in texte:
            return str(ipaddress.ip_network(texte, strict=True))
        return str(ipaddress.ip_address(texte))


class ConfigVersion(db.Model):
    __tablename__ = "config_versions"
    __table_args__ = (
        UniqueConstraint("groupe_id", "numero", name="uq_version_par_groupe"),
        CheckConstraint(_check_in("statut", STATUTS_CONFIG), name="ck_config_statut"),
    )

    id = db.Column(db.Integer, primary_key=True)
    groupe_id = db.Column(db.Integer, db.ForeignKey("groupes.id", ondelete="CASCADE"), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    hash_sha256 = db.Column(db.String(64), nullable=False)
    contenu = db.Column(db.JSON, nullable=False)
    statut = db.Column(db.String(12), nullable=False, default="en_attente")
    message_erreur = db.Column(db.Text)
    cree_par = db.Column(db.Integer, db.ForeignKey("utilisateurs.id", ondelete="SET NULL"))
    cree_le = db.Column(db.DateTime, nullable=False, default=_maintenant)
    appliquee_le = db.Column(db.DateTime)

    groupe = db.relationship("Groupe", back_populates="versions")

    @classmethod
    def prochain_numero(cls, groupe_id):
        dernier = db.session.query(func.max(cls.numero)).filter_by(groupe_id=groupe_id).scalar()
        return (dernier or 0) + 1