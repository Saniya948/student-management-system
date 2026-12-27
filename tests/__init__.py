"""Automated tests for the Student Management System."""
import io
import sys

# Tests use scripted input, so none of them may wait for a real password.
sys.stdin = io.StringIO()
