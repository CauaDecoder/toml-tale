"""Failures that are explained to the user instead of shown as a stack trace."""


class TaleError(Exception):
    """An expected failure. The message says how to fix it."""
