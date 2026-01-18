import pytest
from src.udatracker.core import database
from sqlalchemy.orm import DeclarativeBase
from flask_sqlalchemy import SQLAlchemy


def test_dummy_db():
    assert True

    def test_base_is_declarative_base():
        # Check that Base is a subclass of DeclarativeBase
        assert issubclass(database.Base, DeclarativeBase)

    def test_db_is_sqlalchemy_instance():
        # Check that db is an instance of SQLAlchemy and uses the correct model_class
        assert isinstance(database.db, SQLAlchemy)
        assert database.db.Model is database.Base
