"""Application version independent of portal branding."""
import json, os
from pathlib import Path
VERSION = '0.8.6'
BUILD_REVISION = os.getenv('PORTELLO_BUILD_REVISION', '')
CHANGELOG = json.loads(Path(__file__).with_name('releases.json').read_text())
