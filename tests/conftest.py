from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).parent
REPO_ROOT = TESTS_DIR.parent


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    return TESTS_DIR / "fixtures"


@pytest.fixture(scope="session")
def sample_notes_dir() -> Path:
    """The real sample folder; tests using it skip if it is missing."""
    path = REPO_ROOT / "notes" / "notes"
    if not path.is_dir():
        pytest.skip("sample notes folder not present")
    return path
