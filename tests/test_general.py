import os
import sys
import textwrap

root = os.path.normpath(f'{__file__}/../..')

sys.path.insert(0, root)
try:
    import pipcl
finally:
    del sys.path[0]

root_relative = pipcl.relpath(root)


def test_dirname():
    print(f'{root=}')
    print(f'{root_relative=}')
    print(f'{os.getcwd()=}')
    leaf = os.path.basename(root)   # Typically 'aptest'.
    env_extra = dict(APTEST_DOT_APTEST='0')
    pipcl.run(f'cd {root}/.. && {sys.executable} {leaf}/aptest.py -V=0 --aptest {leaf}', env_extra=env_extra)
    pipcl.run(f'cd {root}/.. && {sys.executable} {leaf}/aptest.py -V=0 --aptest {leaf}/', env_extra=env_extra)
    pipcl.run(f'cd {root} && {sys.executable} ./aptest.py -V=0 --aptest ../{leaf}', env_extra=env_extra)
    pipcl.run(f'cd {root} && {sys.executable} ./aptest.py -V=0 --aptest ../{leaf}/', env_extra=env_extra)


def test_log_timestamps():
    print()
    code = textwrap.dedent('''
            import time
            
            import pipcl
            
            pipcl.g_log_format = '%d '
            
            pipcl.log('one')
            time.sleep(2)
            pipcl.log('two')
            time.sleep(2)
            pipcl._log('three\\n ', level=0, caller=1, raw=1)
            time.sleep(2)
            pipcl._log('four\\n', level=0, caller=1, raw=1)
            time.sleep(2)
            pipcl.log('five')
            ''')
    path = f'{root_relative}/tests/_test_log_timestamps.py'
    pipcl.fs_write(path, code)
    text = pipcl.run(
            f'{sys.executable} {path}',
            env_extra=dict(APTEST_DOT_APTEST='0', PYTHONPATH=root_relative),
            capture=1,
            )
    print(f'test_log_timestamps():')
    print(textwrap.indent(text, '    '))


def test_help():
    text = pipcl.run(
            f'{sys.executable} aptest.py docs -h',
            capture=True,
            env_extra=dict(APTEST_AUTOVENV_VERBOSE='0', APTEST_DOT_APTEST='0'),
            )
    text = text.replace('\r', '')   # For windows.
    print(textwrap.indent(text, '    '))
    lines = text.split('\n')
    assert len(lines) > 8
    assert lines[0] == 'docs'
    assert lines[1] == '****'
