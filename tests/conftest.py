"""Configuration commune des tests (fournie, à ne pas modifier).

- rend les modules du projet importables depuis tests/ ;
- `exports_temporaires` (s'applique automatiquement à TOUS les tests) : les fichiers
  d'export (rejets, rapports) vont dans un dossier temporaire, jamais dans exports/ ;
- `connexion` : une base SQLite EN MÉMOIRE, vide, recréée pour chaque test.
  Vos tests ne touchent donc jamais techstock.db ni le dossier exports/.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

import config  # noqa: E402
import database  # noqa: E402


@pytest.fixture(autouse=True)
def exports_temporaires(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "EXPORT_DIR", tmp_path / "exports")
    return tmp_path / "exports"


@pytest.fixture
def connexion():
    cx = database.get_connexion(":memory:")
    database.initialiser_base(cx)
    yield cx
    cx.close()
