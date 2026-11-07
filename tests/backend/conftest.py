"""Shared backend-test isolation."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')  # container pids limit: OpenBLAS (via numpy/cv2) otherwise spawns a thread per core
os.environ.setdefault('OMP_NUM_THREADS', '1')
import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _isolated_saved_map_results(tmp_path, monkeypatch):
    """Mocked Overpass data must never land in the real instance/overpass_last_good.json."""
    from app.services import osm_last_good
    monkeypatch.setattr(osm_last_good, '_FILE', str(tmp_path / 'last_good.json'))
    osm_last_good.clear()
    yield
    osm_last_good.clear()
