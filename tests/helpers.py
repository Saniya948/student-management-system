"""Shared helpers for the tests: a fresh in-memory database and scripted
keyboard sessions."""

import contextlib
import io
from unittest import mock

import app
import auth
import database
import seed_data

# Fewer hashing rounds so that the tests run fast (the real value is 200,000).
auth.ITERATIONS = 1000


def make_database():
    """Return an in-memory database filled with the demo data."""
    connection = database.connect(":memory:")
    seed_data.seed(connection)
    return connection


def run_session(connection, typed_lines):
    """Run a login and menu session with scripted keyboard input.

    Returns the logged-in user (or None) and everything that was printed.
    """
    output = io.StringIO()
    with mock.patch("builtins.input", side_effect=typed_lines):
        with contextlib.redirect_stdout(output):
            user = app.login_screen(connection)
            if user is not None:
                app.run_menu("Menu", app.MENUS[user["role"]], connection, user)
    return user, output.getvalue()
