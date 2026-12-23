import pytest
from flask import Flask

import app.models as _models  # noqa: F401  (enregistre les tables)
from app.extensions import db


@pytest.fixture
def app():
    application = Flask(__name__)
    application.config.update(SQLALCHEMY_DATABASE_URI="sqlite:///:memory:", TESTING=True)
    db.init_app(application)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()