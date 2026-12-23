"""Extensions Flask partagées (à mettre en commun avec le membre 4)."""
import sqlite3

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def activer_cles_etrangeres(dbapi_connection, connection_record):
    """SQLite n'applique pas les clés étrangères par défaut : on les active
    à chaque nouvelle connexion (sinon ON DELETE CASCADE/RESTRICT sont ignorés)."""
    if isinstance(dbapi_connection, sqlite3.Connection):
        curseur = dbapi_connection.cursor()
        curseur.execute("PRAGMA foreign_keys=ON")
        curseur.close()