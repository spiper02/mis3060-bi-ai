import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))   # so "import wildcat" works when pytest runs from hw08/

from wildcat import data  # noqa: E402


@pytest.fixture(scope="session")
def tables():
    return data.load()


@pytest.fixture(scope="session")
def m(tables):
    return tables[0]


@pytest.fixture(scope="session")
def c(tables):
    return tables[1]
