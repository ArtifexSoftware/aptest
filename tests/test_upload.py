"""Exercise the upload checks on local distributions without publishing."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import pipcl


def make_distributions(directory):
    source = (b'value = 1\n', 'example/__init__.py')
    package = pipcl.Package(
            'example', '1.0', pure=True,
            fn_build=lambda: [source],
            fn_sdist=lambda: [source, (b'[build-system]\nrequires = []\n', 'pyproject.toml')],
            )
    wheel = directory / package.build_wheel(str(directory))
    sdist = directory / package.build_sdist(str(directory), 'gztar')
    return wheel, sdist


def check_upload(directory, *, wheels='', sdists='', error=None):
    result = subprocess.run(
            [
                sys.executable, 'aptest.py', '--wheelhouse', directory.parent / 'wheelhouse',
                '--check-upload-dir', directory,
                '--check-glob-num', directory / '*.whl', wheels,
                '--check-glob-num', directory / '*.tar.gz', sdists,
            ],
            cwd=Path(__file__).resolve().parents[1],
            env=dict(os.environ, APTEST_DOT_APTEST='0', GITHUB_EVENT_NAME='workflow_dispatch'),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False,
            )
    if error:
        assert result.returncode != 0 and error in result.stdout, result.stdout
    else:
        assert result.returncode == 0, result.stdout


def test_upload_directory():
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / 'dist'
        directory.mkdir()
        check_upload(directory, error='Empty upload directory')
        wheel, sdist = make_distributions(directory)
        original = [wheel.read_bytes(), sdist.read_bytes()]
        check_upload(directory, wheels='1', sdists='1')
        check_upload(directory, wheels='0', error='Expected number of matches')
        # --upload2-modify omits the counts but still requires a clean directory.
        check_upload(directory)
        assert [wheel.read_bytes(), sdist.read_bytes()] == original
        (directory / 'simple.lock').touch()
        check_upload(directory, error='Unexpected upload file')


def test_upload_record():
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / 'dist'
        wheel, _ = make_distributions(directory)
        # Rewrite the zip so its CRC and file sizes are correct, leaving
        # only the SHA-256 in RECORD inconsistent with the module.
        with zipfile.ZipFile(wheel) as archive:
            files = {name: archive.read(name) for name in archive.namelist()}
        files['example/__init__.py'] = b'value = 2\n'
        with zipfile.ZipFile(wheel, 'w') as archive:
            for name, data in files.items():
                archive.writestr(name, data)
        check_upload(directory, error='record-hash-mismatch')


def test_upload_compatibility_wheel():
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / 'dist'
        package = pipcl.Package('pymupdf_layout', '1.0', pure=True, requires_dist=['pymupdf==1.0'])
        wheel = directory / package.build_wheel(str(directory))
        # A metadata-only package is intentional, but its RECORD must still match.
        check_upload(directory)
        with zipfile.ZipFile(wheel, 'a') as archive:
            archive.writestr('extra.txt', b'unlisted')
        check_upload(directory, error='record-entry-missing')


def test_upload_sdist():
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / 'dist'
        _, sdist = make_distributions(directory)
        # PKG-INFO can still be read when the gzip trailer is incomplete.
        sdist.write_bytes(sdist.read_bytes()[:-4])
        check_upload(directory, error='Invalid distribution')
