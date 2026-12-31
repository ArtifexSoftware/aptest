"""Regression checks for explicit MuInfer and MuOCR inputs."""
# pylint: disable=protected-access

from pathlib import Path
from zipfile import ZipFile

import pytest


@pytest.fixture
def apt(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    monkeypatch.setenv('APTEST_DOT_APTEST', '0')
    import autovenv
    monkeypatch.setattr(autovenv, 'enter', lambda **kwargs: None)
    import aptest
    return aptest


def parse(apt, *args):
    state = apt.make_state()
    apt.get_args(state, ['aptest.py', *args, 'build', 'test'])
    return state


@pytest.mark.parametrize('args', [
        '-p git: --layout git: --4llm git:', '--plite git:', '--muinfer git:', '--muocr pip:',
        '--muinfer git: --muocr git:',
        ])
def test_optional_inputs(apt, args):
    apt._check_inference_inputs(parse(apt, *args.split()))


@pytest.mark.parametrize('args', [
        '-p git: --muocr git:', '-p git: --muinfer git:',
        '--plite git: --muinfer git: --muocr git:', '--pmid git: --muocr git:',
        ])
def test_invalid_pair(apt, args):
    state = parse(apt, *args.split())
    with pytest.raises(apt.AptestUserError, match='together|full PyMuPDF'):
        apt._check_inference_inputs(state)


def test_prebuilt_input_survives_clean(apt, tmp_path):
    wheel = tmp_path / 'muocr-0.3.3-py3-none-any.whl'
    wheel.touch()
    for location in (str(wheel), wheel.as_uri()):
        state = parse(apt, '--muocr', 'pip:' + location, '--wheelhouse', str(tmp_path))
        with pytest.raises(apt.AptestUserError, match='outside'):
            apt._check_inference_inputs(state)


def test_resolve_explicit_wheels_together(apt, tmp_path, monkeypatch):
    state = parse(apt, '-m', 'git:', '-p', 'git:', '--layout', 'git:', '--4llm', 'git:',
            '--muocr', 'git:', '--muinfer', 'git:', '--wheelhouse', str(tmp_path))
    apt._check_inference_inputs(state)
    calls = []
    monkeypatch.setattr(apt, 'set_pseudo_package_env', lambda s: None)
    monkeypatch.setattr(apt, 'do_build_single', lambda s, p: None if p == 'mupdf' else p + '.whl')
    monkeypatch.setattr(apt.simple_repository, 'make', lambda folder: None)
    monkeypatch.setattr(apt.pipcl, 'run', lambda cmd, **kw: calls.append(cmd))
    apt.do_build(state)
    assert len(calls) == 1
    command = calls[0]
    assert '--force-reinstall' in command
    assert set(command[-5:]) == {name + '.whl' for name in state.packages_build if name != 'mupdf'}


@pytest.mark.parametrize('ort', [False, True])
def test_4llm_optional_ort(apt, tmp_path, monkeypatch, ort):
    state = parse(apt, '-p', 'git:', '--4llm', 'git:', '--wheelhouse', str(tmp_path))
    with ZipFile(tmp_path / 'pymupdf-2.4-cp311-abi3-win_amd64.whl', 'w') as z:
        z.writestr('pymupdf-2.4.dist-info/METADATA', 'Metadata-Version: 2.1\nName: pymupdf\nVersion: 2.4\n'
                + ('Provides-Extra: ort\n' if ort else ''))
    monkeypatch.setattr(apt, '_get_local', lambda *args: str(tmp_path))
    (tmp_path / 'README.md').write_text('Test', encoding='utf8')
    raw, _ = apt.wheel_metadata(apt.do_build_single(state, 'pymupdf4llm'))
    assert ('pymupdf[ort]==2.4' in raw) == ort
