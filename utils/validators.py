"""
Validation helper functions.
"""

from pathlib import Path

from utils.constants import (
    SUPPORTED_DOCUMENTS,
    SUPPORTED_DATASETS,
    SUPPORTED_DATABASES,
)


def is_document(path: Path) -> bool:
    """
    Check supported document.
    """

    return path.suffix.lower() in SUPPORTED_DOCUMENTS


def is_dataset(path: Path) -> bool:
    """
    Check supported dataset.
    """

    return path.suffix.lower() in SUPPORTED_DATASETS


def is_database(path: Path) -> bool:
    """
    Check supported database.
    """

    return path.suffix.lower() in SUPPORTED_DATABASES


def is_empty(text: str) -> bool:
    """
    Check if text is empty.
    """

    return not text.strip()