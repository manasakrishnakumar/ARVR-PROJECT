"""Tests must never touch the app's real database.

This runs before any test module is imported, so the settings object (created on first import of the app) points at a temporary
file. Without it, a test module that imported the app early made the whole run use backend/arvr.db, and reset_db() erased it."""
import os
import tempfile

os.environ["ARVR_DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/tests.db"
