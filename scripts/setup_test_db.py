"""Script to set up test database."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

from src.udatracker.api.app import create_app
from src.udatracker.core.config import TestingConfig

app = create_app(config_class=TestingConfig)

with app.app_context():
    from src.udatracker.core.database import db

    db.create_all()
    print("Test database created successfully!")
