"""Reject private configuration and cleanup material in tracked release files.

This complements manual review of documentation, images and deployment examples;
it does not attempt to detect every form of personal information.
"""
from pathlib import PurePosixPath
import subprocess
import sys


def forbidden(name):
    path=PurePosixPath(name)
    if name.startswith('deployment/private/') or 'repository.git' in path.parts:return True
    if path.name in ('.env','bootstrap.json','cleanup-report.json','prepare_cleanup.py','refresh_releases.py'):return True
    if path.name.startswith('PRIVATE-'):return True
    return path.suffix.lower() in ('.db','.db-wal','.db-shm','.key','.pem','.pfx','.bundle','.patch') or path.name.endswith(('.db-wal','.db-shm'))


def main():
    names=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
    rejected=[name for name in names if name and forbidden(name)]
    if rejected:
        print('Private configuration or cleanup files cannot be included in a public release:',file=sys.stderr)
        for name in rejected:print(name,file=sys.stderr)
        raise SystemExit(1)
    print('Tracked release-file safety check passed. Manual content and screenshot review is still required.')


if __name__=='__main__':main()
