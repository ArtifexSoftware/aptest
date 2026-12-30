"""Local fixtures for the two independently versioned inference packages."""

# These tests exercise the staging checks without downloading packages.
# pylint: disable=protected-access

import hashlib
import os
from pathlib import Path
import subprocess
import sys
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


def make_wheel(folder, package, version, tag, requires=''):
    path = folder / f'{package}-{version}-py3-none-{tag}.whl'
    with ZipFile(path, 'w') as wheel:
        wheel.writestr(f'{package}-{version}.dist-info/METADATA',
                f'Metadata-Version: 2.1\nName: {package}\nVersion: {version}\n{requires}')
    return path


def test_locations(apt):
    state = apt.make_state()
    apt.get_args(state, ['aptest.py', '--muocr', 'pip:==0.3.3', '--muinfer', 'git:',
            '-p', 'git:', '--layout', 'git:', '--4llm', 'git:', 'build', 'test', '-t', '4llm'])
    assert state.packages_build[:3] == ['muinfer', 'muocr', 'pymupdf']
    assert state.packages_test == ['pymupdf4llm']
    for name, repo in (('muinfer', 'MuInfer'), ('muocr', 'MuOCR')):
        assert apt.name_info(state, name)['git_remote'] == f'https://github.com/ArtifexSoftware/{repo}.git'
    lite = apt.make_state()
    apt.get_args(lite, ['aptest.py', '--plite', 'git:', 'build', 'test'])
    assert lite.packages_build == lite.packages_test == ['pymupdf_lite']


def test_wheelhouse(apt, tmp_path):
    state = apt.make_state()
    state.wheelhouse = str(tmp_path)
    state.check_identical_versions = True
    make_wheel(tmp_path, 'muinfer', '0.1.0', 'win_amd64')
    make_wheel(tmp_path, 'muocr', '0.3.3', 'any')
    make_wheel(tmp_path, 'pymupdf', '2.4', 'win_amd64')
    apt.do_piprepo(state.wheelhouse)
    for name in ('muinfer', 'muocr'):
        assert (tmp_path / 'simple' / name / 'index.html').is_file()
    apt.check_identical_versions(state)
    old = make_wheel(tmp_path, 'muocr', '0.3.2', 'any')
    with pytest.raises(apt.AptestUserError):
        apt.check_identical_versions(state)
    old.unlink()
    make_wheel(tmp_path, 'pymupdf4llm', '2.3', 'any')
    with pytest.raises(apt.AptestUserError):
        apt.check_identical_versions(state)


def test_input_preserved(apt, tmp_path):
    wheel = make_wheel(tmp_path, 'muocr', '0.3.3', 'any')
    state = apt.make_state()
    state.wheelhouse = str(tmp_path)
    for source in (str(wheel), wheel.as_uri(), wheel.as_uri() + '#sha256=abc'):
        state.packages['muocr'] = ('pip:' + source, 0)
        with pytest.raises(apt.AptestUserError):
            apt._check_inference_inputs(state)
    assert wheel.exists()


def test_full_build(apt, tmp_path, monkeypatch):
    state = apt.make_state()
    state.wheelhouse = str(tmp_path)
    state.packages_build = ['muinfer', 'muocr', 'mupdf', 'pymupdf', 'pymupdf_layout', 'pymupdf4llm']
    wheels = {
            'muinfer': make_wheel(tmp_path, 'muinfer', '0.1.0', 'win_amd64'),
            'muocr': make_wheel(tmp_path, 'muocr', '0.3.3', 'any', 'Requires-Dist: muinfer==0.1.0\n'),
            'pymupdf': make_wheel(tmp_path, 'pymupdf', '2.4', 'win_amd64', 'Requires-Dist: muocr==0.3.3\n'),
            'pymupdf_layout': make_wheel(tmp_path, 'pymupdf_layout', '2.4', 'any'),
            'pymupdf4llm': make_wheel(tmp_path, 'pymupdf4llm', '2.4', 'any'),
            }
    state.results['packages'] = {
            p: {'wheels': {w.name: hashlib.sha256(w.read_bytes()).hexdigest()}}
            for p, w in wheels.items()}
    calls = []
    monkeypatch.setattr(apt, 'set_pseudo_package_env', lambda state: None)
    monkeypatch.setattr(apt, 'do_build_single', lambda state, p: str(wheels[p]) if p in wheels else None)
    monkeypatch.setattr(apt.pipcl, 'run', lambda cmd, **kwargs: calls.append(cmd))
    apt.do_build(state)
    assert len(calls) == 1
    assert calls[0][-len(wheels):] == [str(w) for w in wheels.values()]
    assert all('None' not in str(cmd) for cmd in calls)
    apt._record_inference(state)
    results = state.results['packages']
    assert results['pymupdf']['muinfer']['revision'] is None
    assert results['pymupdf']['muinfer']['wheels'] == results['pymupdf']['wheels']
    results['muinfer']['git'] = {'sha': 'a' * 40}
    apt._record_inference(state)
    assert results['pymupdf']['muinfer']['revision'] == 'a' * 40
    make_wheel(tmp_path, 'pymupdf', '2.4', 'win_amd64', 'Requires-Dist: muocr==0.4.0\n')
    calls.clear()
    with pytest.raises(apt.AptestUserError, match='muocr==0.4.0'):
        apt.do_build(state)
    assert not calls


@pytest.mark.parametrize('runtime,ocr,dependency,product,error', [
        ('0.1.1', '0.3.3', '>=0.1,<0.2', '>=0.3.3,<0.4', None),
        ('0.1.0', '0.3.4', '==0.1.0', '>=0.3.3,<0.4', None),
        ('0.1.1', '0.3.4', '>=0.1.1', '==0.3.4', None),
        ('0.1.1', '0.3.3', '==0.1.0', '==0.3.3', 'muocr requires muinfer'),
        ('0.1.0', '0.3.4', '>=0.1.1', '==0.3.4', 'muocr requires muinfer'),
        ('0.1.0', '0.3.4', '==0.1.0', '==0.3.3', 'pymupdf requires muocr'),
        ('0.2.0', '0.3.3', '>=0.1', '==0.3.3', 'pymupdf requires muinfer'),
        ('0.1.0', '0.4.0', '>=0.1', '>=0.3.3,<0.4', 'pymupdf requires muocr'),
        ])
def test_independent_releases(apt, tmp_path, *, runtime, ocr, dependency, product, error):
    state = apt.make_state()
    state.wheelhouse = str(tmp_path)
    state.check_identical_versions = True
    wheels = [
            make_wheel(tmp_path, 'muinfer', runtime, 'win_amd64'),
            make_wheel(tmp_path, 'muocr', ocr, 'any', f'Requires-Dist: MuInfer{dependency}\n'),
            make_wheel(tmp_path, 'pymupdf', '2.5', 'win_amd64',
                    f'Requires-Dist: muinfer>=0.1,<0.2\nRequires-Dist: MuOCR{product}\n'
                    'Requires-Dist: muinfer==9; extra == "experimental"\n'),
            ]
    state.packages_build = ['muinfer', 'muocr', 'pymupdf']
    state.results['packages'] = {
            name: {'wheels': {path.name: 'digest'}} for name, path in zip(state.packages_build, wheels)}
    apt.check_identical_versions(state)
    if error:
        with pytest.raises(apt.AptestUserError) as caught:
            apt._check_inference_versions(state)
        assert error in str(caught.value).lower()
    else:
        apt._check_inference_versions(state)


def test_installed_versions(apt, tmp_path):
    state = apt.make_state()
    state.results['packages'] = {}
    assert not apt._inference_version_check(state)
    for name, version in (('muinfer', '0.1.1'), ('muocr', '0.3.3')):
        wheel = make_wheel(tmp_path, name, version, 'any' if name == 'muocr' else 'win_amd64')
        state.results['packages'][name] = {'wheels': {wheel.name: 'digest'}}
        with ZipFile(wheel) as z:
            z.extractall(tmp_path)
    code = f'import sys; sys.path.insert(0, {str(tmp_path)!r}); ' + apt._inference_version_check(state)
    command = [sys.executable, '-I', '-S', '-c', code]
    subprocess.run(command, check=True)
    (tmp_path / 'muocr-0.3.3.dist-info/METADATA').write_text(
            'Name: muocr\nVersion: 0.3.4\n', encoding='utf8')
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    assert result.returncode and 'muocr' in result.stderr


@pytest.mark.parametrize('auto,portable', [(1, 1), (2, 2), (1, 2), (0, 0), (3, 3)])
def test_runtime_abi(apt, tmp_path, monkeypatch, auto, portable):
    # Simulate a wheel that supports two loader ABIs and rejects the third.
    (tmp_path / 'muinfer.py').write_text(
            'import os\n'
            'def library():\n'
            f'    abi = {auto} if os.environ["PYMUPDF_LAYOUT_CPU"] == "auto" else {portable}\n'
            '    if abi == 3: raise RuntimeError("Unsupported ABI")\n'
            '    return type("Library", (), {"mr_abi_version": lambda: abi})\n',
            encoding='utf8')
    state = apt.make_state()
    state.results['packages'] = {'muinfer': {}}

    def run(cmd, *, env_extra, capture):
        assert cmd[1:3] == ['-I', '-c'] and capture
        assert not env_extra['MUINFER_LIBRARY']
        cmd[-1] = f'import sys; sys.path.insert(0, {str(tmp_path)!r}); ' + cmd[-1]
        return subprocess.check_output(cmd, env={**os.environ, **env_extra}, text=True)

    monkeypatch.setattr(apt.pipcl, 'run', run)
    if auto == 3:
        with pytest.raises(subprocess.CalledProcessError):
            apt._test_inference(state, 'muinfer')
    elif auto != portable or auto == 0:
        with pytest.raises(apt.AptestUserError, match='MuInfer ABI'):
            apt._test_inference(state, 'muinfer')
    else:
        apt._test_inference(state, 'muinfer')
        assert state.results['packages']['muinfer']['abi'] == {'auto': auto, 'portable': portable}


@pytest.mark.parametrize('kind', ['source', 'prebuilt', 'cibw', 'wrong-wheel'])
def test_inference_wheel(apt, tmp_path, monkeypatch, kind):
    state = apt.make_state()
    state.wheelhouse = str(tmp_path)
    state.results['packages'] = {'muinfer': {}}
    binary = kind in ('prebuilt', 'wrong-wheel')
    source = 'pip:https://example.org/muinfer-0.1.0-py3-none-win_amd64.whl' if binary else 'MuInfer'
    state.packages['muinfer'] = (source, 0)
    monkeypatch.setattr(apt, '_get_local', lambda *args: source)
    state.env_extra['CIBW_BUILD'] = 'cp315*'

    def run(command, **kwargs):
        assert command[0] == sys.executable
        if kind == 'cibw':
            assert command[2] == 'cibuildwheel'
            assert 'CIBW_BUILD' not in kwargs['env']
            dest = command[-1]
        else:
            assert command[2:4] == ['pip', 'download' if binary else 'wheel']
            assert '--no-deps' in command
            assert ('--only-binary=:all:' in command) == binary
            if not binary:
                assert Path(command[-1]).is_absolute()
            dest = command[-2]
        package = 'muocr' if kind == 'wrong-wheel' else 'muinfer'
        make_wheel(Path(dest), package, '0.1.0', 'win_amd64')

    monkeypatch.setattr(apt.pipcl, 'run', run)
    if kind == 'wrong-wheel':
        with pytest.raises(apt.AptestUserError):
            apt._inference_wheel(state, 'muinfer')
        assert not list(tmp_path.glob('*.whl'))
        return
    path = Path(apt._inference_wheel(state, 'muinfer', cibw=kind == 'cibw'))
    assert state.env_extra['CIBW_BUILD'] == 'cp315*'
    assert state.results['packages']['muinfer']['wheels'] == {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()}


@pytest.mark.parametrize('number', range(1, 12))
def test_release_selection(apt, number):
    state = apt.make_state()
    apt.get_args(state, ['aptest.py', '-m', 'git:', '-P', 'git:', '--PLITE', 'git:',
            '--LAYOUT', 'git:', '--4LLM', 'git:', '--PDF4LLM', 'git:', '--OFFICE', 'git:',
            '--MUINFER', 'git:', '--MUOCR', 'pip:==0.3.3', '--wheelhouse-release', 'out',
            f'--release-{number}', '-r', ''])
    full = number in (1, 2, 11)
    assert ('pymupdf' in state.packages_build) == full
    assert ('pymupdf_office' in state.packages_build) == (number in (1, 2))
    assert ('pymupdf_lite' in state.packages_build) != full
    for package in apt.INFERENCE_PACKAGES:
        assert (package in state.packages_build) == full
        assert (package in state.packages_test) == full
        assert (package in state.packages) == full


@pytest.mark.parametrize('source', ['pypi', 'git', 'invalid'])
def test_automatic_dependencies(apt, monkeypatch, tmp_path, source):
    state = apt.make_state()
    state.results['packages'] = {}
    state.wheelhouse = str(tmp_path)
    state.packages_build = ['pymupdf']
    state.packages_test = ['pymupdf']
    state.env_extra['APTEST_INFERENCE_SOURCE'] = source
    wheels = {}
    product = make_wheel(tmp_path, 'pymupdf', '2.3', 'win_amd64', 'Requires-Dist: onnxruntime\n')
    assert set(apt._resolve_inference(state, wheels)) == {'onnxruntime'}
    assert not wheels
    product.unlink()
    make_wheel(tmp_path, 'pymupdf', '2.4', 'win_amd64',
            'Requires-Dist: onnxruntime; extra == "ort"\n'
            'Requires-Dist: muinfer==0.1.4\nRequires-Dist: muocr==0.3.8\n')
    expected = {'muinfer': '0.1.4', 'muocr': '0.3.8'}

    def stage(current, name, *, cibw):
        assert cibw
        location = 'git:' if source == 'git' else f'pip:=={expected[name]}'
        assert current.packages[name][0] == location
        wheel = make_wheel(tmp_path, name, expected[name], 'any' if name == 'muocr' else 'win_amd64')
        current.results['packages'][name]['wheels'] = {wheel.name: 'digest'}
        return str(wheel)

    monkeypatch.setattr(apt, '_inference_wheel', stage)
    if source == 'invalid':
        with pytest.raises(apt.AptestUserError):
            apt._resolve_inference(state, wheels, cibw=True)
        return
    assert set(apt._resolve_inference(state, wheels, cibw=True)) == set(expected)
    assert set(wheels) == set(expected)
    apt._check_inference_versions(state)
    tested = []
    monkeypatch.setattr(apt, '_test_inference', lambda state, package: tested.append(package))
    apt._test_product_dependencies(state)
    assert tested == list(expected)


@pytest.mark.parametrize('error', ['build', 'version', 'stale', None])
def test_release_staging(apt, tmp_path, monkeypatch, error):
    state = apt.make_state()
    state.wheelhouse_release = state.wheelhouse = str(tmp_path)
    state.env_extra['APTEST_WHEELHOUSE'] = str(tmp_path)
    state.check_identical_versions = True
    state.packages_build = ['pymupdf']
    if error == 'version':
        make_wheel(tmp_path, 'pymupdf_lite', '2.3', 'win_amd64')
    if error == 'stale':
        make_wheel(tmp_path, 'muocr', '0.3.3', 'any')
    before = set(tmp_path.iterdir())

    def build(current):
        assert error != 'stale'
        folder = Path(current.wheelhouse)
        assert folder.parent == tmp_path
        assert folder == Path(current.env_extra['APTEST_WHEELHOUSE'])
        make_wheel(folder, 'muinfer', '0.1.0', 'win_amd64')
        make_wheel(folder, 'muocr', '0.3.3', 'any')
        make_wheel(folder, 'pymupdf', '2.4', 'win_amd64')
        (folder / 'test.xml').touch()
        if error == 'build':
            raise RuntimeError('build failed')

    monkeypatch.setattr(apt, '_do_cibw', build)
    if error:
        with pytest.raises(RuntimeError if error == 'build' else apt.AptestUserError):
            apt.do_cibw(state)
        assert set(tmp_path.iterdir()) == before
    else:
        apt.do_cibw(state)
        assert {p.name for p in tmp_path.iterdir() if p.name != 'simple.lock'} == {
                'simple', 'test.xml', 'pymupdf-2.4-py3-none-win_amd64.whl'}
    assert state.wheelhouse == state.env_extra['APTEST_WHEELHOUSE'] == str(tmp_path)


def test_upload_selection(apt):
    products = ['dir/pymupdf-2.4.tar.gz', 'pymupdf_lite-2.4-py3-none-win_amd64.whl']
    dependencies = ['muinfer-0.1.0-py3-none-win_amd64.whl', 'dir/muocr-0.3.3.tar.gz']
    assert apt.github.release_files(products + dependencies) == products
    assert apt.github.release_files(dependencies) == dependencies


@pytest.mark.parametrize('package', ['pymupdf', 'pymupdf_lite'])
def test_linux_sdist_after_cibw(apt, monkeypatch, tmp_path, package):
    state = apt.make_state()
    state.wheelhouse = str(tmp_path)
    state.packages_build = [package]
    paths = {'PYMUPDF_SETUP_PATH_LAYOUT': 'pymupdf_layout', 'PYMUPDF_SETUP_PATH_4LLM': 'pymupdf4llm'}
    for key, name in paths.items():
        state.env_extra[key] = f'/host/container/{name}'
    if package == 'pymupdf':
        state.packages_build.extend(paths.values())
    monkeypatch.setattr(apt.platform, 'system', lambda: 'Linux')
    monkeypatch.setattr(apt, '_get_local', lambda name, state: str(tmp_path / name))
    calls = []
    monkeypatch.setattr(apt.pipcl, 'run', lambda cmd, **kw: calls.append(kw['env_extra'].copy()))
    apt.build_sdist(state, package, 'source')
    assert len(calls) == 1
    env = calls[0]
    for key, name in paths.items():
        if package == 'pymupdf':
            assert env[key] == str(tmp_path / name)
        else:
            assert key not in env
