"""Keep shared editor inspection and destructive feedback regressions in CI."""
from pathlib import Path
import shutil
import subprocess
import pytest


@pytest.mark.parametrize('script',['check_formatting_selection.cjs','check_delete_feedback.cjs','check_newsletter_drag.cjs','check_newsletter_selection.cjs'])
def test_shared_editor_behaviour(script):
    node=shutil.which('node')
    if not node:
        pytest.skip('Node is required for the shared browser-script regression checks')
    root=Path(__file__).parents[1]
    subprocess.run([node,str(root/'tests/browser'/script)],cwd=root,check=True,capture_output=True,text=True,timeout=20)
