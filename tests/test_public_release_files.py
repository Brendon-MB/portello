import importlib.util
from pathlib import Path
import pytest

spec=importlib.util.spec_from_file_location('public_release_check',Path(__file__).parents[1]/'scripts/check_public_release.py')
check=importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.parametrize('name',['.env','data/bootstrap.json','data/portal.db','data/portal.db-wal','deployment/private/compose.yaml','tools/prepare_cleanup.py','tools/refresh_releases.py','tools/PRIVATE-removal-patterns.txt','tools/cleanup-report.json','release.patch','backup.bundle','keys/server.pem'])
def test_private_material_is_rejected(name):
    assert check.forbidden(name)


@pytest.mark.parametrize('name',['.env.example','.env.windows.example','compose.yaml','compose.demo.yaml','deployment/examples/Caddyfile','LICENSE','docs/maintenance.md'])
def test_public_defaults_are_allowed(name):
    assert not check.forbidden(name)
