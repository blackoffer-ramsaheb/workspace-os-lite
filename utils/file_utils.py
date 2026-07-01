"""
Common file helper functions.
"""

from pathlib import Path
import shutil


def ensure_directory(path: Path) -> None:
    """
    Create directory if it doesn't exist.
    """

    path.mkdir(parents=True, exist_ok=True)


def file_exists(path: Path) -> bool:
    """
    Check whether a file exists.
    """

    return path.exists()


def copy_file(source: Path, destination: Path) -> None:
    """
    Copy file.
    """

    shutil.copy2(source, destination)


def get_extension(path: Path) -> str:
    """
    Return lowercase file extension.
    """

    return path.suffix.lower()


def list_files(directory: Path):
    """
    Return all files in a directory.
    """

    return [
        item
        for item in directory.iterdir()
        if item.is_file()
    ]