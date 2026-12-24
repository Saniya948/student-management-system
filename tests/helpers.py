"""Shared helpers for the tests: a fresh in-memory database with the demo data."""
import auth
import database
import seed_data

auth.ITERATIONS = 1000        # fewer hashing rounds so that the tests run fast (the real value is 200,000)


def make_database():
    connection = database.connect(":memory:")
    seed_data.seed(connection)
    return connection
