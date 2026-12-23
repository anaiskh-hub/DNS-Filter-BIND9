import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import (
    Client, ConfigVersion, Domaine, ExceptionRegle, Groupe, Liste, normaliser_domaine,
)
from app.models.commun_stub import Utilisateur


def _liste(nom="pub", type_="blacklist"):
    liste = Liste(nom=nom, type=type_)
    db.session.add(liste)
    db.session.commit()
    return liste


def _groupe(nom="Mineurs", mode="blacklist"):
    groupe = Groupe(nom=nom, mode=mode)
    db.session.add(groupe)
    db.session.commit()
    return groupe


def test_cles_etrangeres_actives(app):
    assert db.session.execute(db.text("PRAGMA foreign_keys")).scalar() == 1


@pytest.mark.parametrize("brut,attendu", [
    ("Example.COM", "example.com"), (" www.example.com. ", "www.example.com"),
    ("*.example.com", "example.com"), ("xn--bcher-kva.example", "xn--bcher-kva.example"),
])
def test_normalisation_domaine_valide(brut, attendu):
    assert normaliser_domaine(brut) == attendu


@pytest.mark.parametrize("brut", ["", "localhost", "-a.com", "a..com", "exa mple.com",
                                   "192.168.1.1", "a;rm -rf.com", "x" * 64 + ".com", None])
def test_normalisation_domaine_invalide(brut):
    with pytest.raises(ValueError):
        normaliser_domaine(brut)


def test_domaine_unique_par_liste(app):
    liste = _liste()
    db.session.add_all([Domaine(liste_id=liste.id, nom_domaine="a.com"),
                        Domaine(liste_id=liste.id, nom_domaine="A.com")])
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_type_liste_check(app):
    db.session.add(Liste(nom="x", type="greylist"))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_suppression_liste_supprime_domaines(app):
    liste = _liste()
    db.session.add(Domaine(liste_id=liste.id, nom_domaine="a.com"))
    db.session.commit()
    db.session.delete(liste)
    db.session.commit()
    assert Domaine.query.count() == 0


def test_liste_utilisee_par_un_groupe_non_supprimable(app):
    liste, groupe = _liste(), _groupe()
    groupe.attacher_liste(liste)
    db.session.commit()
    db.session.delete(liste)
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_mode_groupe_coherent_avec_type_liste(app):
    groupe = _groupe(mode="whitelist")
    with pytest.raises(ValueError):
        groupe.attacher_liste(_liste(type_="blacklist"))


def test_profils_mineurs_et_adultes_avec_listes_partagees(app):
    commune, adultes_only = _liste("commune"), _liste("reseaux-sociaux")
    mineurs, adultes = _groupe("Mineurs"), _groupe("Adultes")
    mineurs.attacher_liste(commune)
    mineurs.attacher_liste(adultes_only)
    adultes.attacher_liste(commune)
    db.session.commit()
    assert {l.liste.nom for l in mineurs.liens} == {"commune", "reseaux-sociaux"}
    assert {l.liste.nom for l in adultes.liens} == {"commune"}


def test_exception_doit_cibler_liste_ou_groupe(app):
    db.session.add(ExceptionRegle(nom_domaine="a.com"))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_exception_groupe_seul_et_pas_de_doublon(app):
    groupe = _groupe()
    db.session.add(ExceptionRegle(groupe_id=groupe.id, nom_domaine="a.com"))
    db.session.commit()
    db.session.add(ExceptionRegle(groupe_id=groupe.id, nom_domaine="a.com"))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_client_adresse_unique_et_validee(app):
    groupe = _groupe()
    db.session.add(Client(adresse="192.168.56.20", groupe_id=groupe.id))
    db.session.commit()
    db.session.add(Client(adresse="192.168.56.20", groupe_id=groupe.id))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()
    with pytest.raises(ValueError):
        Client(adresse="pas-une-ip", groupe_id=groupe.id)
    assert Client(adresse="192.168.56.0/24", groupe_id=groupe.id).adresse == "192.168.56.0/24"


def test_groupe_avec_clients_non_supprimable(app):
    groupe = _groupe()
    db.session.add(Client(adresse="10.0.0.1", groupe_id=groupe.id))
    db.session.commit()
    db.session.delete(groupe)
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_suppression_utilisateur_conserve_les_listes(app):
    user = Utilisateur(nom_utilisateur="admin")
    db.session.add(user)
    db.session.commit()
    liste = Liste(nom="l", type="blacklist", cree_par=user.id)
    db.session.add(liste)
    db.session.commit()
    db.session.delete(user)
    db.session.commit()
    assert db.session.get(Liste, liste.id).cree_par is None


def test_versions_config(app):
    groupe = _groupe()
    assert ConfigVersion.prochain_numero(groupe.id) == 1
    db.session.add(ConfigVersion(groupe_id=groupe.id, numero=1, hash_sha256="a" * 64,
                                 contenu={"domaines": ["a.com"]}))
    db.session.commit()
    assert ConfigVersion.prochain_numero(groupe.id) == 2
    db.session.add(ConfigVersion(groupe_id=groupe.id, numero=2, hash_sha256="b" * 64,
                                 contenu={}, statut="inconnu"))
    with pytest.raises(IntegrityError):
        db.session.commit()