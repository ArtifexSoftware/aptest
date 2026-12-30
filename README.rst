.. section-numbering::
    :depth: 2

Aptest - artifex python packages build/test system
==================================================

.. contents::
    :backlinks: entry
    :depth: 2


Overview of Aptest
------------------

Aptest is a command-line programme that can build, test and release (to
https://pypi.org) multiple Artifex Python packages together.

Aptest is hosted at https://github.com/ArtifexSoftware/aptest.


License
-------

GNU Affero General Public License v3.0 only.

* See file `<COPYING>`__.


How to run Aptest
-----------------

Aptest can be run in various ways:


* Run directly from local Aptest Git checkout, using command ``aptest/aptest.py``::

    git clone git@github.com:ArtifexSoftware/aptest.git
    aptest/aptest.py ...

* Install into current venv from local Aptest Git checkout, and use command ``aptest``::

    git clone git@github.com:ArtifexSoftware/aptest.git
    pip install ./aptest
    aptest ...

* Install into current venv from remote Aptest Git repository, and use command ``aptest``::

    pip install git+ssh://git@github.com/ArtifexSoftware/aptest.git
    aptest ...

* Use `pipx <https://pypi.org/project/pipx/>`_ with local Aptest Git checkout::

    git clone git@github.com:ArtifexSoftware/aptest.git
    pipx run ./aptest ...

* Use `pipx <https://pypi.org/project/pipx/>`_ with remote Aptest Git repository
  (Aptest's package name is ``artifex_aptest``)::

    pipx run artifex_aptest@git+ssh://git@github.com/ArtifexSoftware/aptest.git ...


Why Aptest was written
----------------------

Testing multiple packages together
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Artifex releases several different Python packages simultaneously,
currently ``pymupdf``, ``pymupdf-lite`` and ``pymupdf-office``,
and in the near future ``pymupdf-chart``.

So we need to build and test these multiple packages together,
but Python tooling does not easily support this,
for example ``cibuildwheel`` has no concept of building/testing multiple packages together.

* So Aptest automates build/test of multiple packages,
  ensuring that the intended builds are tested together.
* This happens regardless of the version numbers and requirement specifications of local builds.
* For example Aptest prevents ``pip install`` from overwriting a local build with a wheel from pypi.org.
* And this also works when using ``cibuildwheel`` to build/test.


Testing on remote systems
^^^^^^^^^^^^^^^^^^^^^^^^^

We need to test local changes on different OS's and systems.

* Aptest makes it trivial to build/test local code on remote machines,
  simply by specifying the name of the remote machine with `-r`_.

This is much more convenient than using Github runners,
because Github builds do not preserve state:

* So each invocation is always a clean build.
* And any generated files from tests are lost.


Testing on Github runners
^^^^^^^^^^^^^^^^^^^^^^^^^

Some systems are only available as Github runners.

* So Aptest automates running tests on Github, simply by specifying `-r @github`_.


Testing code from different places
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When developing,
it can be useful to test code from a particular git branch/tag/sha of a project,
for example the branch used by a PR.

But with multiple projects,
manually setting local checkouts to specific branches, tags or sha's,
is tedious and error-prone.

And if local checkouts have unrelated changes,
they need to be manually preserved with ``git stash`` or similar, which again is error-prone.

* So Aptest allows specification of project code by specifying a particular branch, tag or sha
  in the project's default git repository,
  or in a different local/remote repository.

* See `-i`_ with ``git:...``.


Testing with existing wheels
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

If one is working on a particular package such as ``pymupdf-office``, it can be useful
to test with pre-existing wheels for other packages such as ``pymupdf``.

* This avoids a potentially slow build of these other packages.
* And avoids potential confusion if local checkouts have unrelated changes.

* So Aptest allows specification of a project as a ``pip install``-style specification,
  identifying a release on pypi.org or as a pre-existing local/remote wheel.
  
* See `-i`_ with ``pip:...``.


Motivations for release procedure
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The `Release procedure`_ requires separate invocations of several local Aptest commands,
with args `--release-1`_, `--release-2`_ ... `--release-11`_, 
followed by a final invocation with `upload2`_.

This is clumsy, but there are reasons why it is done like this.

We build/test several packages (ignoring the trivial ``pymupdf-layout`` and ``pymupdf4llm``):

* pymupdf
* pymupdf-lite
* pymupdf-office

We build ``pymupdf`` and ``pymupdf-office`` for windows-x64, linux-x64/arm64
and macos-arm64 with standard Python versions. We also build ``pymupdf``
for windows-arm64.

However ``pymupdf-lite`` is much more varied, requiring these Github runners:

* linux-arm64
* linux-musl-x64
* linux-x64
* linux-x64 (with pyodide)
* macos-arm64
* macos-x64
* windows-arm64
* windows-x32
* windows-x64

It is also built for free-thread python 3.14t and 3.15t on linux-x64.

There are two fundamental issues:

1. Build/test on Github occasionally fails due to random network errors.
   This seems to be more common with macos runners.
2. It is desirable to make release wheels available for manual testing,
   before uploading to pypi.org.

For 1, it's useful to be able to rerun just a small part of the release,
to avoid long delays, hence the multiple `--release-*`_ options.

And for 2:

* Aptest automatically downloads wheels from Github `--release-*`_ runs to a local wheelhouse.
* These wheels can be tested directly on the local machine.
* They can also be copied to a webserver as a pypi-style repository with `draft`_ command,
  and tested by anyone with ``pip install --extra-index-url ...``.

The same wheels remain on Github,
and can be uploaded from Github to pypi with the `upload2`_ command.


Python virtual environments
---------------------------
If one is already in a venv:

* Aptest will use the venv directly,
  for example the `build`_ command will install packages into this venv.

Otherwise:

* Aptest will create, enter and use its own venv,
  called ``venv-aptest-<pthonversion>-<wordsize>``.
* For convenience,
  a symbolic link ``venv-aptest`` will be created that points to this venv.
* Environment variable APTEST_AUTOVENV_VERBOSE controls diagnostics when creating the venv.
* Creation/enter of a venv can be disabled by setting AUTOVENV_DOIT=0.

* The `build`_ command builds and installs into the current venv.
* The `test`_ command tests packages that are installed in the current venv.


Run remotely
------------

Aptest can transparently re-run itself in remote locations:

* Remote machine (with ssh/rsync).
* Github runner (push to unique(ish) branches and run a workflow).

See the `-r`_ option.


Supported packages
------------------

* ``langchain_pymupdf_layout``
* ``mupdf``
* ``parse_bench``
* ``pdf2docx``
* ``pipcl``
* ``pymupdf``
* ``pymupdf4llm``
* ``pymupdf_layout``
* ``pymupdf_lite``
* ``pymupdf_mid``
* ``pymupdf_office``
* ``smartoffice-marina``
* ``swig``

Notes:

* ``mupdf`` and ``smartoffice-marina`` are pseudo packages.

  They are not built into python wheels, instead:

  * ``mupdf`` is built into ``pymupdf`` or ``pymupdf_lite``.
  * ``smartoffice-marina`` is built into ``pymupdf_office``.

See the `-i`_ option.


Package locations
-----------------

* A local checkout.
* Specific branch, tag or sha on remote git repository.
* https://pypi.org.

See the `-i`_ option.


Building packages
-----------------

For each package:

* If package was specified with ``pip:...``
  
  * A wheel will be downloaded and installed from https://pypi.org.

* Otherwise:

  * If package was specified with ``git:...`` we clone/update a local checkout.

  * The package is built locally into a wheel with ``pip wheel``.
  * This will typically take place in an internal pip venv.
  * The wheel is installed into the current venv.
  
  * Note that the wheel will be specific to the current system
    and might not work on other systems with the same OS.
    
    For example on Linux it will require at least the current system's glibc.
    
    If you need a more portable wheel, use the `cibw`_ command.
  
* The wheel is added to a local pypi-style PEP 503 package repository.
* We use pip's ``--extra-index-url`` option to refer to our internal package
  repository.
* Thus pip will use previously built package wheels as prerequisites, as required.


Building pymupdf vs pymupdf_lite
--------------------------------

As of 2026-10, package ``pymupdf`` requires layout and 4llm checkouts/installs at build/run time.

* This means that when specifying package ``pymupdf``,
  one should also specify ``pymupdf4llm`` and ``pymupdf_layout``.

  For example:

  ``aptest/aptest.py -p PyMuPDF --layout pymupdf_layout --4llm pymupdf4llm build test``

One can instead build ``pymupdf_lite``.

* This builds without layout and 4llm.

  For example:

    ``aptest/aptest.py --plite PyMuPDF build test``

Aptest will fail if asked to build inconsistent or contradictory packages:

* ``pymupdf`` without layout or 4llm.
* ``pymupdf-lite`` with layout or 4llm.
* ``pymupdf`` and ``pymupdf-lite``.


* To make things slightly easier to specify,
  one can preset default locations of packages in `~/.aptest`_ using upper-case names,
  and activate them with special location ``@``:

  * In `~/.aptest`_, add a line ``-P PyMuPDF --LAYOUT pymupdf_layout --4LLM pymupdf4llm``.
  * Then run ``aptest/aptest.py -p @ --layout @ --4llm @ ...``

See the `build`_ command.


Testing packages
----------------

* We run tests for each package, using `pytest <https://docs.pytest.org>`_.
* Packages on https://pypi.org do not contain test suites, but one can specify a second
  package location to be used for testing, for example a local checkout or
  remote git repository.

* One can generate traces of MuPDF calls by setting environment variables in debug
  builds. For details see:
  https://mupdf.readthedocs.io/en/latest/language-bindings.html#environmental-variables

See the `test`_ command.


Build/test with cibuildwheel
----------------------------

* Instead of separately building and testing packages,
  Aptest can use `cibuildwheel <https://cibuildwheel.pypa.io>`_.
* This builds a wheel, and runs tests using `pytest <https://docs.pytest.org>`_.
* We add each wheel to our internal package repository.
* We set ``PIP_EXTRA_INDEX_URL`` to point to our internal package repository.
* cibuildwheel uses pip internally so this ensures that previously-built
  prerequisite wheels will be installed as required.
*
  Note that, unlike testing with the `test`_ command,
  prerequisite packages can
  override packages specified to Aptest.
  We try to avoid this by setting PYMUPDF_SETUP_VERSION
  but generally one should use `build`_ and `test`_ when testing non-standard versions.

See the `cibw`_ command.


Things to be careful of
-----------------------

Rebuild all packages each time Aptest is used
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Aptest tries to be cautious when building/rebuilding and,
by default,
it will remove the contents of the wheelhouse before building anything,
so don't assume previous builds will be available.
  
* Usually rebuilding doesn't do unnecessary work, so will be faily quick.
* One can use ``-b -m`` to disable rebuilds of ``mupdf`` (see `-b`_).


Forcing a rebuild of MuPDF on Windows
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
On Windows libraries are initially built in ``platform/win32/x64/`` by Visual Studio,
before being copied into ``build/``.

So to manually force a rebuild, delete ``platform/win32/x64`` as well as ``build/``.


Examples
--------

[Also see `Python virtual environments`_ for information about where wheels are
generated/installed.]

Basic build and test
^^^^^^^^^^^^^^^^^^^^

Using local checkouts, build packages ``pymupdf`` and ``office``
(putting wheels into directory ``aptest-wheelhouse/``),
install (into current venv or ``venv-aptest-<pthonversion>-<wordsize>``)
and test:

    ``aptest/aptest.py -m mupdf -p PyMuPDF --layout pymupdf_layout --4llm pymupdf4llm --office PyMuPDFPro build test``

Similarly build, install and test ``pymupdf``, ``pymupdf_office`` and ``pymupdf_layout`` using
central git repositories:

    ``aptest/aptest.py -p git: --office git: --layout git: build test``

Build release wheels
^^^^^^^^^^^^^^^^^^^^

Build and test the release on GitHub and download the files locally.
For review and publication, follow the `Release procedure`_::

    aptest/aptest.py --release-1
    aptest/aptest.py --release-2
    aptest/aptest.py --release-3
    aptest/aptest.py --release-4
    aptest/aptest.py --release-5
    aptest/aptest.py --release-6
    aptest/aptest.py --release-7
    aptest/aptest.py --release-8
    aptest/aptest.py --release-9
    aptest/aptest.py --release-10
    aptest/aptest.py --release-11

(See `Release procedure`_ for details.)

Build and test using cibuildwheel
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Build/test ``pymupdf``, ``office`` and ``pymupdf-layout`` using cibuildwheel,
getting packages from different locations:

    ``aptest/aptest.py -p pip: --layout git: --4llm git: --office PyMuPDFPro cibw``

MuInfer and MuOCR
^^^^^^^^^^^^^^^^^

``build`` and ``cibw`` read the default dependencies of the PyMuPDF wheel.
For a ViGraph full build, Aptest downloads the exact MuInfer and MuOCR
versions from the configured pip index. A missing binary wheel fails
the build. PyMuPDF 2.3 retains its ONNX Runtime requirement. Lite builds
do not request inference packages. An optional ONNX Runtime extra does
not restrict the default test matrix.

Before publication, set ``APTEST_INFERENCE_SOURCE=git`` to build missing
dependencies from their default branches. The Aptest test workflows
default to this setting. Once both pinned releases are available for
all target platforms, set the Actions repository variable
``APTEST_INFERENCE_SOURCE`` to ``pypi``. Local runs default to ``pypi``.
An explicit ``--muinfer`` or ``--muocr`` overrides the setting for that
package. A version mismatch fails validation in either mode.

The following examples run from the directory containing ``aptest.py``.

Build the two packages from existing checkouts and run their tests::

    python aptest.py --muinfer ../MuInfer --muocr ../MuOCR build test

Use ``git:`` to fetch the default branches, or ``"git:-s <40-char-sha>"``
to pin each checkout independently. MuInfer needs Rust, Cargo and a native
linker. For a native release wheel, ``cibw`` uses MuInfer's own
``pyproject.toml`` build selector and installed-wheel test. Aptest builds
the pure Python MuOCR wheel once per run.

Use matching prebuilt wheels to avoid the Rust build. For example on
Windows x64::

    python aptest.py --muinfer pip:../wheels/muinfer-0.1.0-py3-none-win_amd64.whl --muocr pip:../wheels/muocr-0.3.3-py3-none-any.whl build test

Keep input wheels outside the output wheelhouse, which Aptest normally
cleans. A wheel URL or a version such as ``pip:==0.1.0`` on a configured
index also works. These inputs require a binary distribution. The
``test`` command checks the installed packages in automatic and portable
CPU modes. To run a project's test suite too, give its checkout as a
second location, e.g. ``--muocr pip:==0.3.3 --muocr ../MuOCR``.

MuInfer and MuOCR can have different release schedules. Aptest checks
the selected versions against the active ``Requires-Dist`` entries in
MuOCR and PyMuPDF before installing them. An exact pin still requires
that exact version. A compatible range permits independent upgrades
within the range. For a full build, Aptest installs the selected PyMuPDF,
upgrade markers and inference wheels together. This also handles a rebuilt
PyMuPDF with the same version and new dependency pins. The test interpreter
checks the installed versions against the selected wheels.

MuInfer's Python loader validates its native ABI. The MuInfer test
requires both CPU modes to report the same positive ABI number and
records both values in ``results.json``. The MuOCR test loads the two
model packs and processes a blank RGB image in each mode.

Build the full set in one wheelhouse and run the 4LLM tests::

    python aptest.py -m ../mupdf -p ../PyMuPDF --layout ../pymupdf_layout --4llm ../pymupdf4llm --muinfer ../MuInfer --muocr ../MuOCR --wheelhouse wheels-full build test -t 4llm

Aptest records wheel SHA-256 digests in ``results.json``. A Git source
also records its revision. A prebuilt wheel alone does not establish a
Git revision. Omit both options for a Lite build.

For a release, register sources with the upper-case options before the
release selector, for example ``--MUINFER git: --MUOCR git:``. The full
selectors ``--release-1``, ``--release-2`` and ``--release-11`` use these
inputs. The Lite selectors ignore them. Keep the dependency wheels in
a separate directory. Aptest stages them temporarily for installation
and testing, then copies just the product wheels and test reports to
the release wheelhouse. Publish MuInfer and MuOCR independently before
publishing a PyMuPDF version that requires them.

Test current release
^^^^^^^^^^^^^^^^^^^^

Test current ``pymupdf`` release on pypi.org with latest test suite in central git:

    ``aptest/aptest.py -p pip: -p git: build test``

Test current ``pymupdf`` release with test suite in local checkout:

    ``aptest/aptest.py -p pip: -p PyMuPDF build test``

Running on Github
^^^^^^^^^^^^^^^^^^
Runs specific Github workflow ``PyMuPDFPro/.github/workflows/test_multiple.yml``, on windows only:

    ``aptest/aptest.py -r @github --office PyMuPDFPro --remote-github-yml test_multiple.yml --remote-github-runners windows``

Test `<https://pypi.org>`_'s ``pymupdf``, ``pymupdf_office``, ``pymupdf_layout`` and ``pymupdf4llm``
with the test suites on central git:

    ``aptest/aptest.py -r @github -p pip: --office pip: -p git: --layout pip: --4llm pip: --office git: --layout git: --4llm git: build test``

Download wheels from a previous Aptest Github workflow run:

    ``aptest/aptest.py -r @github --aptest aptest --remote-github-workflow-id 21760695687``

Running parse_bench
^^^^^^^^^^^^^^^^^^^

    ``aptest/aptest.py -m mupdf -p PyMuPDF --layout pymupdf_layout --4llm pymupdf4llm --pb ParseBench-Version-Lab build run --run pb 'parse-bench run pymupdf4llm_markdown_150dpi --group table --max_concurrent 1'``

Other
^^^^^
Test Aptest itself:

    ``aptest/aptest.py --aptest aptest test``

Run ``pymupdf_layout`` gnn tests with ``mupdf`` version 1.27.2, current ``pymupdf`` in git, and local checkout ``pymupdf_layout/`` of ``pymupdf_layout`` (this assumes that the DocLayNet dataset has been downloaded, see `Using DocLayNet dataset`_):

    ``aptest/aptest.py --test-gnn-det eval/eval_pymupdf_layout.py -m=git:'-t 1.27.2' -p=git: --layout=pymupdf_layout test-gnn``


Making internal development releases
------------------------------------

It can be useful to build wheels for commonly-used systems from the latest code in central git,
and make them generally available for testing.

Building development wheels
^^^^^^^^^^^^^^^^^^^^^^^^^^^
First create a separate wheelhouse directory,
with a special file that prevents Aptest from deleting it.
This allows one to have multiple wheel versions in the same place:

* ``mkdir -p wheels-test``
* ``touch wheels-test/_aptest_wheelhouse_preserve``

Build wheels on Github,
forcing version ``1.28.0a1`` for packages starting with ``pymupdf`` and packages called ``pdf4llm``,
by setting ``PIPCL_CHANGE_VERSIONS``.

This will default to creating wheels for ``windows-x64``, ``linux-x64`` and ``macos-arm64``:

* ``aptest/aptest.py --wheelhouse wheels-test -m=git: -p=git: --layout=git: --4llm=git: -r @github cibw -e 'PIPCL_CHANGE_VERSIONS=^pymupdf.* 1.28.0a1,^pdf4llm$ 1.28.0a1'``

Upload wheels and pypi database to web server:

* ``aptest/aptest.py --wheelhouse wheels-test draft --draft-location julian@ghostscript.com:public_html/wheels-test/``

Using development wheels
^^^^^^^^^^^^^^^^^^^^^^^^

View wheels on web server at:

* ``https://ghostscript.com/~julian/wheels-test``

Install wheels from the web server with one of:

* ``pip install --extra-index-url https://ghostscript.com/~julian/wheels-test/simple pymupdf4llm``
* ``pip install --extra-index-url https://ghostscript.com/~julian/wheels-test/simple pymupdf4llm==1.28.0a1``


Release procedure
-----------------

Also see:

    * `--release-*`_.
    * `Motivations for release procedure`_.

Instructions for releasing wheels for:

    * ``pdf4llm``
    * ``pymupdf``
    * ``pymupdf4llm``
    * ``pymupdf_layout``
    * ``pymupdf_lite``
    * ``pymupdf_office``


The person making the release is responsible for unlocking PyMuPDF's
``main`` branch, pushing the changes and tags, and sending the announcements.

* You need permission to push to ``ArtifexSoftware/aptest`` and run GitHub
  Actions there (see `Keys/tokens`_). Each PyPI project must trust the
  repository's ``upload.yml`` workflow as a publisher (see `upload2`_).

* Get local checkouts of the versions to release. Run the examples from
  the parent directory of ``aptest``, ``PyMuPDF``, ``PyMuPDFPro``,
  ``pymupdf4llm`` and ``pymupdf_layout``.

* Ensure that pymupdf's ``setup.py`` specifies the correct mupdf version.

  If this is not the case, update, commit, push, and wait for the next
  overnight tests to pass before making the release.

* Ensure the version number is correct in all packages.

  * All packages should have the same version number.
  * Version numbers are always defined in ``setup.py``.
  * Version numbers may also be defined in other files such as ``README`` and ``CHANGES``.
  * ``pymupdf`` has a test that checks version numbers in ``changes.txt`` etc are
    consistent with ``setup.py``.

* If the mupdf version has been changed, check for issues that are fixed by the new mupdf.
    
  Look for ``pymupdf`` tests whose expectations change for the new mupdf version.
  This is typically done with test code that looks at ``pymupdf.mupdf_version_tuple``.

  So for example if the mupdf version has changed from ``1.28.6`` to ``1.28.7``,
  one can look for effected tests by searching for ``(1, 28, 6)``, ``(1, 28, 7)`` or ``(1, 28, 8)``.

  On 2026-12-15 with pymupdf git sha ``356f96046a79c1``::

    > cd PyMuPDF
    > git grep -n '[(]1, 28, [6,7,8][)]' tests
    tests/test_rewrite_images.py:88:    if pymupdf.mupdf_version_tuple >= (1, 28, 7):
    tests/test_story.py:323:        if pymupdf.mupdf_version_tuple >= (1, 28, 7):
    tests/test_textextract.py:1078:    if pymupdf.mupdf_version_tuple >= (1, 28, 8):
    >

  * ``tests/test_rewrite_images.py:88`` is ``test_5164()``::

      if pymupdf.mupdf_version_tuple >= (1, 28, 7):
          assert not num_errors
      else:
          assert num_errors == 5

    So issue ``#5164`` will be fixed, and needs to be marked as such in ``changes.txt``.

  * ``tests/test_story.py:323`` is ``test_5110()``::

      if pymupdf.mupdf_version_tuple >= (1, 28, 7):
          assert num_drawings == 0
      else:
          # 2026-09-11: Expect error.
          assert num_drawings == 1

    So issue ``#5110`` will be fixed, and needs to be marked as such in ``changes.txt``.

  * ``tests/test_textextract.py:1078:`` is ``test_5218``::

        if pymupdf.mupdf_version_tuple >= (1, 28, 8):
            assert not num_errors
        else:
            assert num_errors

    This fix is for ``mupdf>=1.28.8``, so is not effected by the change to ``mupdf-1.28.7``.
      
* Ensure that ``pymupdf``'s Github issues and ``changes.txt`` are synchronised.

  * Go to https://github.com/pymupdf/PyMuPDF/issues.
  * For all issues that are labeled as ``Fixed in next release``, ensure that
    they are labelled as fixed in ``changes.txt``.
  * For all issues mentioned as fixed in ``changes.txt``, ensure that
    the corresponding Github issue is labelled as ``Fixed in next release``.

* Test the local checkouts on GitHub with lower-case source options:

    ``aptest/aptest.py -r @github -p PyMuPDF --layout pymupdf_layout --4llm pymupdf4llm --pdf4llm pymupdf4llm --office PyMuPDFPro cibw``

* In `~/.aptest`_, specify package sources for releases.

  This is done with upper-case versions of the usual package-specifier options,
  so that different `--release-*`_ options can select different subsets
  (see `-i`_'s `upper-case-package names`_ section).
  
  Specify both ``-P`` and ``--PLITE`` for the same PyMuPDF checkout.
  Aptest builds both ``pymupdf`` and ``pymupdf-lite`` from it.

  To use local checkouts:

      ``-P PyMuPDF --PLITE PyMuPDF --LAYOUT pymupdf_layout --4LLM pymupdf4llm --PDF4LLM pymupdf4llm --OFFICE PyMuPDFPro``
  
  Or to use specific sha's for each package:

      ``-P 'git:--sha ...' --PLITE 'git:--sha ...' --LAYOUT 'git:--sha ...' --4LLM 'git:--sha ...' --PDF4LLM 'git:--sha ...' --OFFICE 'git:--sha ...'``

  Or to use the latest remote versions in git:
  
      ``-P git: --PLITE git: --LAYOUT git: --4LLM git: --PDF4LLM git: --OFFICE git:``
  
* In `~/.aptest`_, set `--wheelhouse-release`_ to a separate directory
  that is empty at the start of the release, for example:
  
    ``--wheelhouse-release release-1.27.2``

  Keep this directory throughout the release, including any retries.

* Lock Github Pymupdf branch ``main``

    https://github.com/pymupdf/PyMuPDF
        Settings / Branches / main / ... / Edit / Lock branch
    
    [For other repositories, one might need to create a classic branch
    protection rule if one doesn't already exist.]

* Build wheels for all packages:

    ``aptest/aptest.py --release-1``
  
    ``aptest/aptest.py --release-2``
  
    ``aptest/aptest.py --release-3``
  
    ``aptest/aptest.py --release-4``
  
    ``aptest/aptest.py --release-5``
  
    ``aptest/aptest.py --release-6``

    ``aptest/aptest.py --release-7``

    ``aptest/aptest.py --release-8``

    ``aptest/aptest.py --release-9``

    ``aptest/aptest.py --release-10``

    ``aptest/aptest.py --release-11``

  * These commands use `--check-unchanged`_ and `--check-pulled`_ internally.
  
    So if the release is using local checkouts, we will fail if:

    * The local checkouts contain uncommitted changes.
    * The local checkouts do not contain the latest remote commits.
  
  * These commands can be manually run in parallel using individual terminals.
    
  On success this will populate the release wheelhouse with all wheels and sdists.
  
  Also see:
  
  * `--release-*`_.
  
* Make manual tests of the generated wheels before uploading.

  Install from local wheels:
  
  * Use the location specified by `--wheelhouse-release`_ in `~/.aptest`_,
    with ``pip install``'s ``--extra-index-url``, for example:

      ``pip install --extra-index-url file://`pwd`/release-1.27.2/simple pdf4llm pymupdf_office``

  Or upload to, and install from, a web server:
  
  * ``aptest/aptest.py draft --draft-location julian@ghostscript.com:public_html/wheels-1.27.2/ --wheelhouse release-1.27.2``
  * Enter a venv.
  * ``pip install --extra-index-url https://ghostscript.com/~julian/wheels-1.27.2/simple pdf4llm pymupdf_office``
  
  Test the wheels:
  
  * Test a fresh install and an upgrade from the previous release.
    Use separate environments for ``pymupdf`` and ``pymupdf-lite``.
  * ``pip install pytest``
  * ``pytest PyMuPDF/tests`` etc.

* Unlock Github Pymupdf branch ``main``.

    https://github.com/pymupdf/PyMuPDF
        Settings / Branches / main / ... / Edit / Lock branch

* Do a dry run (the default). See `upload2`_ for details.

  ``aptest/aptest.py --upload2-doit=0 upload2``

  Confirm that the workflow succeeded and skipped the ``pypi-publish`` step.

* To publish the wheels and sdists to https://pypi.org/, enable
  `--upload2-doit`_ explicitly.

  ``aptest/aptest.py --upload2-doit=1 upload2``

  Confirm that ``pypi-publish`` succeeded. Install from PyPI in a fresh
  environment and verify the installed versions.

  (Using `upload2`_ instead of `upload`_ was first done for the 2.2 release on
  2026-11-25, and ensures that wheels have provenance.)

* Update central repositories:

  * Repositories are:

    * ``PyMuPDF``
    * ``PyMuPDFPro``
    * ``pymupdf4llm``
    * ``pymupdf_layout``

  * If building with local checkouts, push each to github.

  * Tag each repository:

    * We use the version number as the tag, e.g. ``1.26.7``.
    * For each repository::

        git tag <version>
        git push origin <version>

* Extra updates to Github's ``pymupdf`` repository.

  * Go to: https://github.com/pymupdf/PyMuPDF/releases
  * Click ``Draft a new release``.
  * In ``Choose a tag``, select the tag ``<version>``.
  * In ``Release title`` enter ``PyMuPDF-<version> released``.
  * Add header text explaining pip install, similar to previous releases.
    For example::

      Wheels for Windows, Linux and MacOS, and the sdist, are available on
      https://pypi.org and can be installed in the usual way, for example:

      ```
      python -m pip install --upgrade pymupdf
      ```

  * Paste the release's changelog into the text field.
  * Modify any ReST-style links to work as markdown, e.g.
    rely on Github interpreting ``#1234`` as a link to issue
    1234.
  * Ensure that ``Set as the latest release`` is checked.
  * Ensure that ``Create a discussion for this release`` is checked,
    with ``Category: Announcements``.
  * Click on ``Publish release``.
    
    This will also create ``.zip`` and ``.tar.gz`` archives for download from
    github.
  * Go to the ``Discussions`` page and pin the announcement discussion so that
    it appears at the top of the page.
  * Unpin any previous release's announcement discussion.
  * For all Github issues that are labeled as ``fixed in next release``,
    close the issue with text ``Fixed in PyMuPDF-<version>``.
  * Check in the release announcement that all fixed issues are now shown as closed.

  * In ``pymupdf``'s ``changes.txt``:

    * Add date of release that was just made.
    * Push to central repository.

  * If the new release uses a new version of MuPDF, optionally
    remove all code that is specific to the previous major release
    of MuPDF. E.g. grep for ``FZ_VERSION`` or ``mupdf_version_tuple``.

  * Coordinate the rebuild of https://pymupdf.readthedocs.io with the
    documentation maintainer. If you are doing the rebuild:

    * Go to: https://readthedocs.io
    * Click ``Log in``.
    * Click on ``Read the Docs Community``.
    * Select login using email.
    * Enter email address and shared password.
    * Go to PyMuPDF.
    * Click on Builds.
    * Click on top item's refresh button ``Rebuild version``.

  * Post to Discord ``#pymupdf_tech``.
  * Send email to ``pymupdf-marketing@artifex.com``.
    
    * Subject: ``PyMuPDF-<version> released``

    * Body::
      
        PyMuPDF-<version> has just been released.
      
        See: https://github.com/pymupdf/PyMuPDF/discussions/<announcement-id>
        
        Also released:
            pymupdf-office
            pymupdf-lite

* Possible post-release changes:

  For Aptest.
  
  * Update the release directory in `~/.aptest`_ to next version.

  For all projects.
  
  * Increment version in all package ``setup.py`` files.

  Extra post-release changes for ``pymupdf``.

  * In ``pymupdf``'s ``changes.txt``:

    * Add title for next release ``**Changes in version <next-version>**``.

  * In ``pymupdf``'s ``.github/ISSUE_TEMPLATE/bug_report.yml``:

    * Add version of next release to drop-down list of versions.

      (This is required for tests to pass.)


Details
-------

Machine-readable results file
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
A file ``aptest-wheelhouse/results.json`` will be created,
containing details about all packages (for example git sha).

* If `--pytest-junit-xml`_ is specified,
  and the `cibw`_ or `test`_ commands are used,
  this file will also contain information generated by `pytest <https://docs.pytest.org>`_'s `--junit-xml <https://docs.pytest.org/en/stable/how-to/output.html#creating-junitxml-format-files>`_ option.

``results.json`` format is not (yet) fixed, but here is a current example:

.. raw:: html

    <details>
    <summary>Show/hide json</summary>

::

    {
        "packages": {
            "pymupdf": {
                "location": "PyMuPDF",
                "git": {
                    "sha": "25d54bd5013a44c9b390c43a4952fe53e6080523",
                    "comment": "changes.txt: updates for 1.28.2.",
                    "diff": "",
                    "branch": "main"
                }
            },
            "pymupdf4llm": {
                "location": "pymupdf4llm",
                "git": {
                    "sha": "5de0c983abba8902bfe15ab0053eaecdb0fd761b",
                    "comment": "pdf4llm/setup.py setup.py: increment version to 1.28.2.",
                    "diff": "diff --git a/CHANGES.md b/CHANGES.md\nindex 87583600..f7df4af2 100644\n--- a/CHANGES.md\n+++ b/CHANGES.md\n@@ -1,5 +1,15 @@\n # Change Log\n \n+## Changes in version 1.28.2\n+\n+## Changes in version 1.28.0\n+\n+* to_markdown(): don't propagate malicious links into the output.\n+* Rework Table Handling.\n+* Fix 150 and 151 Layout Issues\n+\n+## Changes in version 1.27.2.3\n+\n ## Changes in version 1.27.2.2\n \n ### Fixes:\n",
                    "branch": "main"
                },
                "junit": {
                    "testsuites": {
                        "@name": "pytest tests",
                        "testsuite": {
                            "@name": "pytest",
                            "@errors": "0",
                            "@failures": "0",
                            "@skipped": "0",
                            "@tests": "27",
                            "@time": "45.087",
                            "@timestamp": "2026-08-05T11:37:07.153861+01:00",
                            "@hostname": "jules-devuan",
                            "testcase": [
                                {
                                    "@classname": "tests.pymupdf4llm.llama_index.test_layout",
                                    "@name": "test_layout_switch",
                                    "@time": "0.612"
                                },
                                {
                                    "@classname": "tests.pymupdf4llm.llama_index.test_layout",
                                    "@name": "test_layout_default",
                                    "@time": "1.149"
                                },
                                {
                                    "@classname": "tests.test_137",
                                    "@name": "test_137",
                                    "@time": "10.410"
                                },
                                {
                                    "@classname": "tests.test_137",
                                    "@name": "test_to_markdown_link_malicious",
                                    "@time": "0.572"
                                },
                                {
                                    "@classname": "tests.test_370",
                                    "@name": "test_370",
                                    "@time": "4.951"
                                },
                                {
                                    "@classname": "tests.test_376",
                                    "@name": "test_376",
                                    "@time": "3.747"
                                },
                                {
                                    "@classname": "tests.test_lint",
                                    "@name": "test_pylint",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_markdown",
                                    "@name": "test_markdown_unicode",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_ocr",
                                    "@name": "test_ocr_1",
                                    "@time": "6.041"
                                },
                                {
                                    "@classname": "tests.test_ocr",
                                    "@name": "test_ocr_2",
                                    "@time": "0.384"
                                },
                                {
                                    "@classname": "tests.test_ocr",
                                    "@name": "test_ocr_3",
                                    "@time": "7.235"
                                },
                                {
                                    "@classname": "tests.test_pymupdf_5030",
                                    "@name": "test_pymupdf_5030",
                                    "@time": "0.325"
                                },
                                {
                                    "@classname": "tests.test_sce-150",
                                    "@name": "test_sce_150_1",
                                    "@time": "0.459"
                                },
                                {
                                    "@classname": "tests.test_sce-150",
                                    "@name": "test_sce_150_2",
                                    "@time": "4.373"
                                },
                                {
                                    "@classname": "tests.test_sce-150",
                                    "@name": "test_sce_150_3",
                                    "@time": "0.349"
                                },
                                {
                                    "@classname": "tests.test_sce_156",
                                    "@name": "test_sce_156",
                                    "@time": "1.305"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_to_html_is_live_only_public_api",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_page_html_tables_uses_core_union_find_tables",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_to_markdown_table_output_html_uses_layout_path",
                                    "@time": "0.000"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_to_json_table_output_html_uses_layout_path",
                                    "@time": "0.000"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_layout_html_env_does_not_enable_table_html",
                                    "@time": "0.405"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_table_html_parallel_smoke",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_to_json_html_tables_match_to_markdown",
                                    "@time": "0.000"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_to_json_html_mode_grid_fields_consistent",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_table_output_html_no_layout_falls_back_to_rag_path",
                                    "@time": "0.001"
                                },
                                {
                                    "@classname": "tests.test_table_html",
                                    "@name": "test_body_text_preserved_around_tables",
                                    "@time": "0.676"
                                },
                                {
                                    "@classname": "tests.test_tabulate",
                                    "@name": "test_tablulate_bug",
                                    "@time": "0.836"
                                }
                            ]
                        }
                    }
                }
            }
        }
    }

.. raw:: html

    </details>


Cleaning packages
^^^^^^^^^^^^^^^^^

Packages can be cleaned before building or when populating.

See the `--clean-git`_, `--clean-setup`_ and `--clean-setup-all`_ options.


Cibuildwheel Python versions
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Cibuildwheel needs a system install of required python version(s).

On Macos:

* Installing python versions with brew does not seem to work - cibuildwheel
  cannot find them.

* What does work is to use the official installers at https://python.org.

  These commands install the latest builds of Python, as of 2026-02-25::

    wget https://www.python.org/ftp/python/3.10.11/python-3.10.11-macos11.pkg && sudo installer -pkg python-3.10.11-macos11.pkg -target /
    wget https://www.python.org/ftp/python/3.11.9/python-3.11.9-macos11.pkg && sudo installer -pkg python-3.11.9-macos11.pkg -target /
    wget https://www.python.org/ftp/python/3.12.10/python-3.12.10-macos11.pkg && sudo installer -pkg python-3.12.10-macos11.pkg -target /
    wget https://www.python.org/ftp/python/3.13.12/python-3.13.12-macos11.pkg && sudo installer -pkg python-3.13.12-macos11.pkg -target /
    wget https://www.python.org/ftp/python/3.14.3/python-3.14.3-macos11.pkg && sudo installer -pkg python-3.14.3-macos11.pkg -target /

  Update 2026-10-14::
  
    wget https://www.python.org/ftp/python/3.15.0/python-3.15.0-macos11.pkg && sudo installer -pkg python-3.15.0-macos11.pkg -target /

* To install python-3.14t:
  
  * Run::
  
      wget https://www.python.org/ftp/python/3.14.0/python-3.14.0-macos11.pkg
  
  * Create a file called ``choicechanges.plist`` containing::
  
      <?xml version="1.0" encoding="UTF-8"?>
      <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
      <plist version="1.0">
      <array>
              <dict>
                      <key>attributeSetting</key>
                      <integer>1</integer>
                      <key>choiceAttribute</key>
                      <string>selected</string>
                      <key>choiceIdentifier</key>
                      <string>org.python.Python.PythonTFramework-3.14</string>
              </dict>
      </array>
      </plist>
  
  * Run::
  
      sudo installer -pkg python-3.14.0-macos11.pkg -applyChoiceChangesXML choicechanges.plist -target /
  
  * Also see: https://docs.python.org/3/using/mac.html.


Workarounds and problems
^^^^^^^^^^^^^^^^^^^^^^^^

(2026-02-06) With `cibw`_ we do not test with python-3.14 on Windows
....................................................................

    When cibuildwheel internally attempts to install packages with ``pip
    install`` (with ``PIP_EXTRA_INDEX_URL`` pointing to our piprepo wrapping of
    aptest-wheelhouse), pip complains::

        WARNING: Location 'file://D:/a/aptest/aptest/aptest-wheelhouse/simple/pymupdf/' is ignored: it is neither a file nor a directory.
        INFO: pip is looking at multiple versions of pymupdfpro to determine which version is compatible with other requirements. This could take a while.
        ERROR: Could not find a version that satisfies the requirement PyMuPDF==1.27.1 (from pymupdfpro) (from versions: ...)
        ERROR: No matching distribution found for PyMuPDF==1.27.1

    I.e. prerequisite packages are not found, despite being in
    ``aptest-wheelhouse``.

    This failure does not happen with python-3.10-3.13.

(2026-02-08) Use of setuptools<81 for piprepo
.............................................

    Package piprepo requires package ``pkg_resources``,
    which is part of setuptools,
    but only setuptools<81.

(2026-06-18) Use under Visual Studio on Windows
...............................................

Running Aptest within a Visual Studio session has been known to give confusing results,
possibly due to using a different working directory.

So it's recommended to run Aptest within a standard Windows terminal instead.


Keys/tokens
^^^^^^^^^^^

Aptest allows different keys to be used when it runs operations such as git
commands, pypi uploads and Github ReST operations.

* Keys can be in files or environment variables.

* Keys are selected by matching a prefix against git remotes, urls etc.

Use of keys with remote runs
............................

* If the `-r`_ option is used to defer to a remote machine,
  all specific key files are copied to the remote machine.
  
  * This is probably only usable if key files are in the current directory.
  
  * This obviously has security implications.

* If the `-r`_ option is used to defer to a Github runner with `-r @github`_,
  we rely on the Github Aptest repository https://ArtifexSoftware/aptest
  having secrets that allow the required access,
  and one should specify the corresponding environment variables using the `--key`_ option.

To create a github ReST token:

* Follow instructions for creating a "classic" token at
      https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-personal-access-token-classic.
* In ``scopes``, select just ``repo``.

Default keys when running on Github
...................................
If running as a Github action (``GITHUB_ACTIONS==true``), we add the
Aptest github repository secrets ``ARTIFEX_SOFTWARE_SSH_KEY`` and
``PYMUPDFPRO_SETUP_SOT_KEY`` as keys for use with git operations on Github and
Gitlab.

Also see:

* `--key`_.


Using DocLayNet dataset
^^^^^^^^^^^^^^^^^^^^^^^

Aptest has experimental support for using the DocLayNet dataset as described in
https://github.com/ArtifexSoftware/sce/wiki/How-to-train-GNN.

* The `gnn-download`_ command downloads/extracts the DocLayNet dataset as required.
* The `test-gnn`_ command runs ``pymupdf_layout`` tests on the DocLayNet dataset.

Also see:

* `gnn-show`_.
* `gnn-train`_.


Argument completion with Bash
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Aptest has support for customised bash argument completion using ``<tab>``.

Activate in the current bash session with::

    source <(aptest/aptest.py completion)

Alternatively activate in all new bash sessions with one of::

    aptest/aptest.py completion > /etc/bash_completion.d/aptest.py.bash_completion
    aptest/aptest.py completion >> ~/.bash_completion

* Also see special command  `completion`_.


Make Aptest itself use local pipcl
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

By default Aptest itself will use pipcl from pypi.org,
regardless of any ``--pipcl`` option,
because it installs+imports pipcl before looking at args.

To force the use of a local pipcl checkout:

* Run Aptest without being in a venv.
* Set Environment variable ``APTEST_PIPCL`` to the local pipcl checkout directory,
  for example::

      APTEST_PIPCL=./pipcl aptest/aptest.py ...

This is probably only useful when developing Aptest and/or Pipcl.


Building pymupdf_office libraries for .net
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

One can use Aptest to build pymupdfpro libraries.

Example command:

``python aptest\aptest.py --key git@github.com: KEYFILE -m "git:-t 1.28.2" -p "git:-t 1.28.2" --office "git:-t 1.28.2" --run office "python setup.py --rawbuild ..\csharp_devel" build run``

This:

* Clones/updates the specified repositories.
* Runs: ``cd aptest-git-pymupdf_office && python setup.py --rawbuild ..\csharp_devel``


Environment variables
---------------------

* APTEST_AUTOVENV_VERBOSE - see `Python virtual environments`_.
* APTEST_COMPLETION_DEBUG - see `completion`_.
* APTEST_DOT_APTEST  - see `~/.aptest`_.
* APTEST_PIPCL - see `Make Aptest itself use local pipcl`_.
* APTEST_WHEELHOUSE - see `cibw`_ and `test`_.
* AUTOVENV_DOIT - see Python virtual environments
* CIBW_ARCHS
* CIBW_ARCHS_LINUX
* CIBW_ARCHS_MACOS
* CIBW_ARCHS_WINDOWS
* CIBW_BUILD
* CIBW_ENABLE
* CIBW_PYODIDE_VERSION
* CIBW_REPAIR_WHEEL_COMMAND_WINDOWS
* CIBW_SKIP
* CIBW_TEST_COMMAND
* COMP_LINE - see `completion`_.
* GITHUB_ACTIONS
* PIPCL_CHANGE_VERSIONS - see `Building development wheels`_.
* PIP_EXTRA_INDEX_URL - see `Build/test with cibuildwheel`_.
* PIP_NO_CLEAN - see `--build-pip-no-clean`_.
* PYMUPDF_SETUP_MUPDF_REBUILD - see `-b`_.
* PYMUPDF_SETUP_VERSION


Command-line arguments
----------------------

.. contents::
    :local:


Overview
^^^^^^^^

Commands and options
....................
* Command line arguments are called options if they start with ``-``,
  otherwise they are called commands.
* Options are evaluated first in the order that they were specified.
* Then commands are run in the order in which they were specified.
* Usually command `test`_ would be specified after commands such as `build`_.
* Options and commands can be interleaved but it may be clearer to separate
  them on the command line.


Getting help on individual commands and options
...............................................
If a command or option is followed by ``-h`` or ``--help``, Aptest will show
help about the command or option, and exit.

The relevant help text is extracted from `<README.rst>`__
with `docutils <https://pypi.org/project/docutils/>`__
and formatted as text with `rst2txt <https://pypi.org/project/rst2txt/>`__.

For example::

    > aptest/aptest.py --show-metadata -h
    --show-metadata <wheel-path>|<sdist>
    ************************************

       Shows contents of the METADATA file in specified wheel or sdist.

       * Can be specified multiple times.
    > 

If there is no matching command or option,
Aptest shows a list of similar args.
    
Also see:

* `--help`_
* `-h`_
* `docs`_
* `help`_


Option values
.............
Option values can be specified with ``--foo <value>`` or ``--foo=<value>``.


Bool options
............

Bool options are handled specially, they set to true by default, and can be
set explicitly using ``--foo=<value>``:
  
Set to true:

* ``--foo``
* ``--foo=1``
* ``--foo=true``
* ``--foo=True``

Set to false:

* ``--foo=0``
* ``--foo=false``
* ``--foo=False``

.. _~/.aptest:


Default arguments in file ~/.aptest
...................................
If this file exists, its contents are inserted before the command-line arguments.

* The tilde is expanded with ``os.path.expanduser()``,
  so on Windows this could be ``C:/Users/<username>/.aptest``.
* The file is ignored if the environment has ``APTEST_DOT_APTEST=0``.

The contents are extracted as follows:

* Arguments are extracted from each line using `shlex.split()
  <https://docs.python.org/3/library/shlex.html#shlex.split>`__.

* Lines starting with ``#`` are ignored.

So:

* Args are separated by whitespace (e.g. space and newline characters)
  unless escaped or inside quotes etc.

* Args never span two or more lines.

* Posix quoting is always used, even on Windows.

.. _$APTEST_options:
  
Default arguments in $APTEST_options
....................................

If environmental variable ``$APTEST_options`` is set, it is added to the
command line after any `~/.aptest`_ and before the command-line arguments.

*
  Arguments are extracted using `shlex.split()
  <https://docs.python.org/3/library/shlex.html#shlex.split>`__.


Commands
^^^^^^^^

build
.....
    Builds and installs packages specified by `-i`_ into venv. Wheels
    are placed in ``aptest-wheelhouse``.

    Also see:

    * `-b`_
    * `--build-pip-no-clean`_
    * `--build-type`_
    * `--check-identical-versions`_
    * `--clean-git`_
    * `--clean-setup`_
    * `--clean-setup-all`_

cibw
....
    Build and test packages using `cibuildwheel <https://cibuildwheel.pypa.io>`_.
    Wheels are placed in directory ``aptest-wheelhouse``.
    
    * We do not install wheels and it is generally not useful to do
      ``cibw test``.

    If ``CIBW_BUILD`` is unset:
    
    * On Github we set ``CIBW_BUILD`` to build and test with all supported Python versions.
    * Otherwise we set ``CIBW_BUILD`` to build and test with the current Python version only.
    
    If ``CIBW_BUILD`` is ``all``:
    
    * We set ``CIBW_BUILD`` to build and test with all supported Python versions.
    
    Extra handling for ``CIBW_BUILD``:
    
    * We exclude python3.15 when testing ``pymupdf``,
      because onnxruntime is not currently available.
    * We also check that ``pymupdf`` wheel metadata ``requires_dist`` omits python3.15.

    If ``CIBW_ARCHS`` is unset:
    
    * We set ``CIBW_ARCHS_WINDOWS``, ``CIBW_ARCHS_MACOS`` and ``CIBW_ARCHS_LINUX``
      to ``auto64`` if they are unset.
    
    `cibuildwheel <https://cibuildwheel.pypa.io>`_ cannot handle pure python packages,
    so we manually build+test such packages.
    
    * This will use the current python version only,
      and not (for example) a manylinux docker on Linux.
      
    * For example with the pure-python package ``pymupdf4llm``,
      we only test ``pymupdf4llm`` + ``pymupdf_layout`` + ``pymupdf`` together on native Python.
    
    * Unlike the `build`_ and `test`_ commands,
      `cibw`_ requires that packages have compatible version numbers,
      otherwise it will fail.
    
      * It's non-trivial to support incompatible version numbers with
        `cibuildwheel <https://cibuildwheel.pypa.io>`_.
      * `cibw`_ is generally used to build releases,
        for which version numbers should match anyway.
    
    Handling mutually-dependent packages:
    
    * `cibuildwheel <https://cibuildwheel.pypa.io>`_ only tests individual packages,
      and is unable to easily build and test packages that are mutually
      dependent.
    
    * So we make two iterations through the list of packages:
    
      1. Run ``cibuildwheel`` on each package with ``CIBW_TEST_COMMAND`` unset.
      
         This populates our wheelhouse with each package's wheel, but does not
         attempt to run tests.
      
      2. Run ``cibuildwheel`` on each package with ``CIBW_TEST_COMMAND`` set.
      
         When running tests,
         ``cibuildwheel`` will find required packages in the wheelhouse,
         even for mutually-dependent packages.

    Other:
    
    * Environment variable ``APTEST_WHEELHOUSE`` will be set to the absolute path of the wheelhouse.
    
    Also see:

    * `--check-identical-versions`_
    * `--cibw-ignore-test-failures`_
    * `--cibw-name`_
    * `--cibw-pyodide`_
    * `--cibw-pyodide-version`_
    * `--cibw-skip-add-defaults`_
    * `--wheelhouse`_


docs
....
    Convert `<README.rst>`__ into `<README.rst.html>`__.

    Uses `docutils <https://pypi.org/project/docutils/>`__.
    
    Also see:
    
    * `Getting help on individual commands and options`_
    * `--help`_
    * `-h`_
    * `help`_


draft
.....
    Rsync the release wheelhouse directory to the location specified by `--draft-location`_.
    
    * The wheelhouse will contain a ``simple/`` directory created by ``piprepo``,
      so one can pip install with:
      
      ``pip install --extra-index-url ``<url>/simple``.
      
      where ``<url>`` is the URL of the draft location.
      
    * We also add a README file. containing an example ``pip install --extra-index-url ...`` command.
      
      If the remote location is in a recognised form, 
      we infer the remote URL,
      and put an example ``pip install --extra-index-url ...`` command into the README.
      
      Supported locations forms are:
      
      * ``<user>@server>:<directory>`` => ``https://<server>/~<user>/public_html/<directory>``
      * ``<server>:<directory>`` => ``https://<server>/~$USER/public_html/<directory>``

    Also see:

    * `--wheelhouse-release`_.


gnn-download
............
    Download and extract dataset for the ``pymupdf_layout`` GNN model.
    
    Uses marker files to avoid unnecessary downloads or extracts.


gnn-show
........
    Generate graph showing results from previous runs of `test-gnn`_.
    
    By default we generate graphs and text files called:
    
    * ``gnn-text-YYYY-mm-dd-HH-MM-SS.txt``
    * ``gnn-graph-YYYY-mm-dd-HH-MM-SS.html``

    For example::

        aptest/aptest.py gnn-show --gnn-show-select \
                " \
                'environ' in results \
                and results['environ']['USER']=='jules' \
                and results['python']['platform.system()']=='Windows' \
                and results['state'].get('limit')==5 \
                "

    Also see:

    * `--gnn-show-graph`_
    * `--gnn-show-path`_
    * `--gnn-show-select`_
    * `--gnn-show-text`_


gnn-train
.........
    Trains ``pymupdf_layout``. Not tested.


help
....
    Builds `<README.rst.html>`__ documentation and opens in web browser.

    Also see:
    
    * `Getting help on individual commands and options`_
    * `--help`_
    * `-h`_
    * `docs`_


populate
........
    For packages specified with ``git:...``, populate local checkouts like
    the `build`_ command, but do not actually build/install anything.
    
    Packages are also cleaned if specified.

    Also see:
    
    * `--clean-git`_
    * `--clean-setup`_
    * `--clean-setup-all`_


remote-github-wait
..................
    Waits for workflows specified by `--remote-github-workflow-id`_ or `--remote-github-workflow-ids`_.
    
    * On success we copy Github logs and artifacts
      and extracted wheels etc to local directory:
      
          ``gh_workflow_YYYY-mm-dd-<workflowid>``
          
      Wheels are also copied in flat format into:
      
          ``gh_workflow_YYYY-mm-dd-<workflowid>-union/``.


results-push
............
    Experimental.
    
    Pushes ``<wheelhouse>/results.json`` to hard-coded remote repository
    https://github.com/ArtifexSoftware/PyMuPDF-performance-results.
    
    Also see:
    
    * `--results-push`_

sdist
.....
    Build sdist's (packages selected with `-b`_).
    
    We only build sdists for selected packages for which we release source.
    

run
...
    Runs commands specified by `--run`_ within checkouts.


test
....
    Runs `pytest <https://docs.pytest.org>`_ tests.
    
    * Environment variable ``APTEST_WHEELHOUSE`` will be set to the absolute path of the wheelhouse.

    Also see:

    * `--pytest`_
    * `--pytest-junit-xml`_
    * `--pytest-path`_
    * `--pytest-timeout`_
    * `--pytest-timeout-method`_
    * `--pytest-wrap`_
    * `-t`_
    * `--test-extra-packages`_
    * `--wheelhouse`_


test-gnn
.........

    * Test GNN model
    * Writes results to ``test-gnn-results/test-gnn-YYYY-mm-dd-HH-MM-SS.json``.
    * Requires `--test-gnn-det`_.
    * Requires a checkout of the ``pymupdf_layout`` repository, e.g. with `--layout git:`.

    Results are a dict with this structure:

        ``results['python']``
            Values from python's `platform <https://docs.python.org/3/library/platform>`__
            and `sys <https://docs.python.org/3/library/sys>`__ modules.
        
        ``results['environ']``
            Selected items from Python's `os.environ <https://docs.python.org/3/library/os#os.environ>`__.
        
        ``results['state']``
            Description of what values we passed to ``pymupdf_layout:eval/eval_util.py:evaluate_detection()``.
        
        ``results['packages']``
            Information about each package that we built/installed - version, git branch, sha etc.
            
        ``results['pip-list']``
            Information from ``pip list`` showing information about all packages.
        
        ``results['results']``
            The results from the test.
            
        ``results['t_duration']``
            Duration of test in seconds.
        
        ``results['t_start']``
            Unix start time.

    Also see:

    * `gnn-download`_
    * `gnn-show`_
    * `--gnn-show-*`_
    * `--test-gnn-cache`_
    * `--test-gnn-det`_
    * `--test-gnn-extra`_
    * `--test-gnn-limit`_
    * `--test-gnn-out`_
    * `--test-gnn-push`_


upload
......
    Upload wheels and sdists in directory specified by `--wheelhouse-release`_, to https://pypi.org.
    
    * If `--wheelhouse-release`_ is not specified,
      we use the default wheelhouse
      (which may have been overridden with `--wheelhouse`_).
    
    * Prefer `upload2`_, which uploads with provenance.


upload-test
...........
    As `upload`_ except upload to https://test.pypi.org.


upload2
.......
    
    Uploads to https://pypi.org with provenance.
    
    * Runs the GitHub workflow ``.github/workflows/upload.yml`` in Aptest.
      The publishing step is skipped unless `--upload2-doit`_ is enabled.
    * See https://docs.pypi.org/attestations/
    * Gets wheels and sdists from previously-run Aptest workflows,
      using workflow ids stored in local release wheelhouse from `--remote-github-workflow-identity`_.
    * The provenance information is only for the upload.yml workflow,
      it does not include any provenance information for the workflows that created the wheels etc
      (though the provenance information might contain their workflow ids).
    
    For this to work, the pypi project(s) need to be configured to trust
    publishing from Aptest's ``upload.yml`` Github workflow:
    
    * Log in to pypi.org or test.pypi.org.
    * For each pypi project:
    
      * Go to ``Manage project / Publishing / Add a new publisher / Github``.
      * Set:
      
        * Owner: ``ArtifexSoftware``
        * Repository name: ``aptest``
        * Workflow name: ``upload.yml``
        * Environment name: leave blank
      * Click on ``Add``.
    
    Provenance limitations:
    
    * The provenance information only contains information about the ``upload.yml`` workflow.
    * Wheels are built in the other workflows,
      about which ``upload.yml`` only knows the workflow ids.
    
    Also see:
    
    * `--release-*`_
    * `--upload2-doit`_
    * `--upload2-modify`_


upload2-test
............
    Experimental.
    
    Keep ``--upload2-doit=0``. The current workflow does not pass a
    TestPyPI repository URL to the publishing action. Enabling publication
    can therefore send files to production PyPI.


wheelhouse-modify
.................
    Removes selected items from wheelhouse, as specified by `--wheelhouse-modify-deltas`_.
    
    Also see:
    
    * `--upload2-modify`_
    * `--wheelhouse-modify-deltas`_
    * `--wheelhouse-modify-doit`_


windows-show-vs-instances
.........................
    Show available Visual Studio installs.


Options
^^^^^^^

.. _-a:

-a <env_name>
.............
    Read next space-separated argument(s) from environmental variable
    ``<env_name>``.
    
    * Does nothing if ``<env_name>`` is unset.
    * Useful when running via Github action.


.. _-b:

-b <build-packages-modify>
..........................
    Comma-separated ordered list of modifications to the list of
    packages built and installed by the `build`_ command.

    This list defaults to all packages specified by `-i`_. Then for each
    comma-separated item in ``<build-packages-modify>``:

    * ``-<name>``: removes package ``<name>`` from the list.
    * ``+<name>`` and ``<name>``: adds package ``<name>`` to the list.
    * ``-`` removes all packages from the list.

    In addition if the first item does not start with ``+`` or ``-`` we
    first remove all packages from the list.

    We allow aliases for package names.

    For example:

    * Build only pymupdf_office::
    
        -b pymupdf_office

        -b office

    * Remove mupdf and layout from list of packages to build::
    
        -b -m,-layout

        -b -mupdf,-pymupdf_layout

    If 'mupdf' was specified as a package but has been removed here, we
    set ``PYMUPDF_SETUP_MUPDF_REBUILD=0`` so pymupdf will not rebuild its
    mupdf.


.. _-e:

-e <name>[+]=<value>
....................
    Set specified environment variable.
    
    If ``+=`` is used then ``<value>`` is appended to any existing value, for
    example ``-e PATH+=:foo/bar``.


.. _--git-remote-modify:

--git-remote-modify <prefix> <replacement>
..........................................

    When cloning/fetching from git remotes, replace <prefix> with <replacement>.

    For example: ``--git-remote-modify git@github.com: https://github.com/``
    
    Also see:
    
    * `-i`_.


-h
..
    Show this help.
    
    Also see:
    
    * `Getting help on individual commands and options`_
    * `--help`_
    * `docs`_
    * `help`_


.. _--history:

--history <history-path>
........................
    Append a line of information to file with path ``<history-path>`` on exit.
    
    Currently the line consists of these space-separate name=value pairs::
    
        g_date_time=<date-time> e=<termination-code> state.log_tee=<log-tee-path> command=<command-line>
    
    For example::
    
        g_date_time='2026-10-23-16-15-57' e=0 state.log_tee='aptest-out-2026-10-23-16-15-57' command='aptest/aptest.py -m mupdf --plite PyMuPDF build test --test-quick'
    
    * Typically one would put ``--history`` in `~/.aptest`_.
    * File locking is used to avoid corruption from multiple simultaneous invocations of Aptest.


.. _-i:

-i <package-name> <package-location>
....................................
    Add an input package.

    ``package-name``:

        One of::
        
            aptest
            langchain_pymupdf_layout
            muinfer
            muocr
            mupdf
            parse_bench
            pdf2docx
            pdf4llm
            pdf_feature_inspector
            pymupdf
            pymupdf4llm
            pymupdf_core
            pymupdf_layout
            pymupdf_office
            pymupdfpro
            smartoffice
            smartoffice-marina
            smartoffice-neo
        
        (or their aliases.)

    ``package-location`` should be one of:
        
        ``"git:[-b|--branch <branch>] [--depth <depth>] [-s|--sha <40-char-sha>] [-t|--tag <tag>] [<remote>]"``
        
            Clone/update from git remote into local checkout
            ``aptest-git-<package-name>``, from which we build/install from source.
            
            * If the local checkout already exists, any local changes are deleted.
            * ``<remote>`` can also be a local checkout,
              from which Aptest will clone/fetch in the usual way.
            * A suffix can be appended to the local checkout name if `--git-local-detailed`_ is specified.
            
            Defaults:
            
            * ``<branch>``: hard-coded for each package (typically "master" or "main").
            * ``<remote>``: hard-coded for each package (typically a Github repository).
            * ``<depth>``: 1.
    
        ``pip:[<suffix>]``
            Install from https://pypi.org using pip.
            
            For example:
            
            * ``pip:`` will get the latest available version of the package.
            * ``pip:==1.26.3`` will get version 1.26.3 of the package.
        
        ``pip:*.tar.gz``
            Install from local sdist using pip.
        
        ``pip:*.whl``
            Install from local wheel using pip.

        ``<directory>``
            A local directory, typically a git checkout, from which we build/install from source.
        
        ``@``
            Use location specified by an earlier upper case package name/alias; see `upper-case-package names`_.

    **Separate locations for building and testing**
    
    If a package is specified twice, the first location will be used
    for building, and the second location used for testing. This allows
    packages on https://pypi.org to be tested, for example:

        ``aptest.py -i pymupdf_core pip: -i pymupdf_core PyMuPDF build test``
            Test current pymupdf-core release with testsuite in ``PyMuPDF/tests``.

        ``aptest.py -i pymupdf_core pip: -i pymupdf_core git: build test``
            Test current pymupdf-core release with testsuite in current PyMuPDF git.
    
    This also works with `cibw`_ for `MuInfer and MuOCR`_ and for packages
    using pipcl. For pipcl packages, Aptest
    sets ``PIPCL_PREBUILT_WHEEL_<package-name>`` which makes the package
    setup.py's ``build()`` function run ``pip`` internally to create the wheel
    instead of building it locally.

.. _upper-case-package names:

    **Using upper-case package names**
    
    If a package is specified using an upper-case name,
    the package location is stored in a separate list.
    
    * This separate list is used by `--release-*`_.
    * It is also used if a package location is ``@`` (see above).
    
    **Aliases**
    
    Various aliases are provided:
    
    * `--langchain-pymupdf-layout`_ and alias `--langchain`_.
    * `--muinfer`_ and `--muocr`_.
    * `--mupdf`_ and alias `-m`_.
    * `--parse_bench`_ and alias `--pb`_.
    * `--pdf2docx`_.
    * `--pdf4llm`_.
    * `--pdf_feature_inspector`_ and alias `--pfi`_.
    * `--pymupdf4llm`_ and alias `--4llm`_.
    * `--pymupdf`_ and alias `--pall`_.
    * `--pymupdf_core`_ and alias `-p`_.
    * `--pymupdf_layout`_ and alias `--layout`_.
    * `--pymupdf_office`_ and alias `--office`_.
    * `--pymupdfpro`_ and alias `--pro`_.
    * `--smartoffice`_ and alias `--sot`_.
    * `--smartoffice-neo`_ and aliases `--sot-neo`_, `--neoso`_.
    
    Also see:
    
    * `--git-depth`_.
    * `--git-local-detailed`_.


.. _--log-prefix:

--log-prefix <log_prefix>
.........................
    Add prefix to all logging.


.. _-m:

-m <mupdf-location>
...................
    Specify location of package ``mupdf``.
    
    Alias for ``-i mupdf <location>``.
    
    Also see:
    
    * `-i`_.
    * `--mupdf`_.


.. _-o:

-o <os_names>
.............
    Control which OS's we run on. If current OS is not in
    (comma-separated) list ``<os_names>``, we do nothing. ``<os_names>`` is case
    insensitive, and items should match ``linux``, ``windows`` or ``darwin``.
    
    Also see:
    
    * `--remote-github-runners`_ - this will be more efficient when running
      on Github with `-r @github`_.


.. _--parse_bench:

--parse_bench <parse_bench-location>
....................................

    Specify location of package ``parse_bench``.

    Also see:
    
    * `-i`_.
    * `--pb`_.

.. _--pb:

--pb <parse_bench-location>
...........................
    Specify location of package ``parse_bench``.
    
    Alias for ``-i parse_bench <parse_bench-location>``.
    
    Also see:
    
    * `-i`_.
    * `--parse_bench`_.

.. _--pall:

--pall <pymupdf-location>
.........................
    Specify location of empty package ``pymupdf``.
    
    Alias for ``-i pymupdf <location>``.
    
    Also see:
    
    * `-i`_.
    * `--pymupdf`_.


.. _-r:

.. _-r @github:

-r <remote>
...........
    Run the current Aptest command on a remote machine(s).

    If ``<remote>`` is ``@github``, we run on Github:

    * We push specified local checkouts directories (specified
      by ``-i``, ``-m``, ``-p`` etc) to branches called ``aptest-$USER`` in the
      hard-coded per-packagae central repositories, typically on https://github.com.

    * If there are uncommitted changes they are temporarily committed
      and we use ``git stash`` to save/restore the original state.

    * We re-run the ``aptest.py`` command on Github machines, changing
      ``-i``, ``-m`` etc args to use ``git:...`` to refer to the above
      repositories.

    * On success we copy Github logs and artifacts
      and extracted wheels etc to local directory,
      effectively using an internal `remote-github-wait`_ command.
    
    * ``-r@github`` is ignored if we are already running on Github
      (``GITHUB_ACTIONS=='true'``).
    
    * Also see:
    
      * `--remote-github-runners`_
      * `--remote-github-workflow-id`_
      * `--remote-github-yml-inputs`_
      * `--remote-github-yml`_
      * `--wheelhouse-release`_
      * `remote-github-wait`_
    
    Otherwise ``<remote>`` should specify a remote machine on which to run
    Aptest:

    * If ``<remote>`` contains one or more spaces it is interpreted as the ssh
      command to use, optionally ending with a colon followed by
      the remote directory to use.

      For example::

          -r 'ssh -p 2222 -J barfoo@mygateway foobar@mymachine.com:testdir'

    * Otherwise ``<remote>`` should be an rsync-style specification such
      as ``macmini`` or ``username@macmini:testdir``.

      A ssh jump host can be specified using ``::``, for example::

          -r <gateway>::<remote-host>

    * Local checkouts specified by ``-i`` are copied to the remote
      using rsync, then ``git clean -f`` is run on the remote.
    
    * The ``aptest/`` directory is copied to the remote, using rsync.
    
    * The ``aptest.py`` command (without the ``-r ...`` arguments) is run on the
      remote machine.

    * On success:

      * If `--remote-reverse-sync`_ was specified,
        wheels are copied back into local directory ``aptest-wheelhouse/``.
    
    * Also see:
    
      * `--remote-do`_
      * `--remote-prefix-default`_
      * `--remote-prefix`_
      * `--remote-reverse-sync`_
      * `--remote-rsync-path`_
      * `--remote-rsync-wsl`_


.. _-t:

-t <test-packages-modify>
.........................
    Comma-separated ordered list of modifications to the list of
    packages tested by the `test`_ command.

    This list defaults to all packages specified by `-i`_ or its aliases.
    
    For each comma-separated item in ``<packages>``:

    * ``-<name>`` removes package ``<name>`` from the list.
    * ``+<name>`` and ``<name>`` adds package ``<name>`` to the list.
    * ``-`` removes all packages from the list.

    In addition if the first item does not start with ``+`` or ``-`` we
    first remove all packages from the list.

    We allow aliases for package names.

    For example these test only pymupdf_office::
    
        -t -,pymupdf_office
        -t -,office
        -t office

    And these remove ``mupdf`` and ``layout`` from the list of packages to test::
    
        -t -m,--layout
        -t -mupdf,-pymupdf_layout


.. _-u:

-u (bool)
.........
    [Obsolete]
    
    If true and `-r @github`_ is used, then on success we ask the user to
    confirm and then upload wheels to https://pypi.org.


.. _-v:

-v <venv>
.........
    
    **This option is unsupported at present due to switching to the external ``pipcl`` package.
    However the information below about the name of the venv and convenience link still applies.**
    
    Changes how we re-run ourselves in a venv when required.

    0 - Never re-run inside a venv.
    
        For example one could use this if already in a venv.

    1 - Use a venv but without recreating it if the directory already exists.
        We assume any existing directory was created
        by us earlier and is a valid venv containing all necessary packages;
        this saves a little time.

        Otherwise we create it with ``python -m venv ...``.

    2 - (This is the default) Use a venv.
        Always (re)create it with ``python -m venv ...``.

    3 - Use a clean venv.
        Delete it if it already exists, then run ``python -m venv ...``.

    The venv will be called ``venv-aptest-<pthonversion>-<wordsize>``, for
    example ``venv-aptest-3.13.5-64``.
    
    We also create a convenience link called ``venv-aptest``.
    
    Also see:
    
    * `--venv-name`_


.. _-VV:

-V <verbose>
............
    Set verbose level. Supported values are 0 and 1.


.. _--atexit:

--atexit <command>
..................
    Run ``<command>`` when Aptest terminates.
    
    For example:
    
    * ``--atexit 'printf "\\a"'``
    * ``--atexit beep``


.. _--atexit-speak:

--atexit-speak (bool)
.....................

    If true:

    * We install python package ``pyttsx3``.
    * On exit we use ``pyttsx3`` to speak *"aptest failed"* or *"aptest complete"*.
    * If this fails we write ``\a`` to generate an audible beep.

    On devuan this requires a system package install: ``sudo apt install espeak-ng``
    (note that ``sudo apt install espeak`` gives runtime error ``SetVoiceByName failed with unknown return code -1 for voice: gmw/en``.)


.. _--bt:

--bt <buildtest-packages-modify>
.....................................
    Modify both build and test package lists.
    
    Equivalent to ``-b <buildtest-packages-modify> -t <buildtest-packages-modify>``.
    
    Also see:
    
    * `-b`_.
    * `-t`_.


.. _--build-pip-no-clean:

--build-pip-no-clean (bool)
...........................
    With command `build`_, run ``pip wheel`` with ``--no-clean``.
    
    According to ``man pip wheel``, this can also be done by setting environment variable ``PIP_NO_CLEAN``.


.. _--build-type:

--build-type debug | memento | release
......................................
    Set build type. Default is ``release``.


.. _--check-identical-versions:

--check-identical-versions (bool)
.................................

    Require matching product versions in `build`_ and `cibw`_. MuInfer and
    MuOCR are versioned independently. All wheels of each of these two
    packages must agree on that package's version.


.. _--check-glob-num:

--check-glob-num <glob> <number>
................................
    Checks that the number of files matching ``<glob>`` is ``<number>``.
    Ignored if ``<number>`` is empty string.


.. _--check-pulled:

--check-pulled (bool)
........................
    If true, fail if local checkout has not pulled latest remote.
    
    Also see:
    
    * `--check-pushed`_.


.. _--check-pushed:

--check-pushed (bool)
........................
    If true, fail if local checkout is not pushed to remote.
    
    Also see:
    
    * `--check-pulled`_.


.. _--check-unchanged:

--check-unchanged (bool)
........................
    If true, fail if git diff is not empty in local checkout.


.. _--cibw-ignore-test-failures:

--cibw-ignore-test-failures (bool)
..................................
    If true, the `cibw`_ command ignores test failures. Default is false.


.. _--cibw-name:

--cibw-name <cibw_name>
.......................

    Name to use when installing ``cibuildwheel`` for the `cibw`_ command, e.g.::
    
        --cibw-name cibuildwheel==3.0.0b1
        --cibw-name git+https://github.com/pypa/cibuildwheel

    Default is ``cibuildwheel``, i.e. the current release.


.. _--cibw-pyodide:

--cibw-pyodide (bool)
.....................
     Make the `cibw`_ command build a pyodide wheel; runs
     ``cibuildwheel --platform pyodide ...`` etc.


.. _--cibw-pyodide-version:

--cibw-pyodide-version <cibw_pyodide_version>
.............................................
    Override default Pyodide version to use with `cibw`_ command
    by setting ``CIBW_PYODIDE_VERSION``.


.. _--cibw-skip-add-defaults:

--cibw-skip-add-defaults (bool)
...............................
    If true (the default) we add defaults to ``CIBW_SKIP`` such as ``pp*`` (to exclude
    pypy) and ``cp3??t-*`` (to exclude free-threading), which effects the `cibw`_
    command.
    
    Set to false with ``--cibw-skip-add-defaults=0`` or
    ``--cibw-skip-add-defaults=false`` or ``--cibw-skip-add-defaults=False``.


.. _--clean-git:

--clean-git <packages>
......................
    Add comma-separated packages/aliases to list of packages for which we run
    ``git clean -fdx`` in the `build`_ and `populate`_ commands.


.. _--clean-setup:

--clean-setup <packages>
........................
    Add comma-separated packages/aliases to list of packages for which we run
    ``setup.py clean`` in the `build`_ and `populate`_ commands.
    
    * As of 2026-02-10, only pymupdf does anything in response to this.
    
    * ``pymupdf``'s ``setup.py clean`` deletes files for pymupdf's extension and
      mupdf's C++/Python APIs.
      
    ``--clean-setup pymupdf`` can be useful if pymupdf fails to import mupdf;
    this can be caused by the build system not rebuilding correctly.


.. _--clean-setup-all:

--clean-setup-all <packages>
............................
    Add comma-separated packages/aliases to list of packages for which we run
    ``setup.py clean --all`` in the `build`_ and `populate`_ commands.
    
    * As of 2026-02-10, only pymupdf does anything in response to this.
    
    * ``pymupdf``'s ``setup.py clean --all`` deletes files for pymupdf's extension and
      mupdf's C++/Python APIs and the mupdf C API.


.. _--clean-wheelhouse:

--clean-wheelhouse (bool)
.........................
    If not specified (the default),
    then we first delete ``aptest-wheelhouse/`` if we are doing a build of all specified packages.
    
    I.e. we delete ``aptest-wheelhouse/`` if:
    
    * Commands `build`_ or `cibw`_ are specified.
    * And we are not skipping the build of one or more packages (with `-b`_).

    This is a useful default because it allows one to test while skipping slow
    rebuilds using `-b`_, but still start with a clean wheelhouse in the usual
    case where everything is being built.
    
    Otherwise:
    
    * If true, we delete ``aptest-wheelhouse/``.
    * If false, we do not delete ``aptest-wheelhouse/``.


.. _--devel:

--devel (bool)
..............
    If true, output extra information, including:
    
    * File/line information in log messages.
    * Backtraces in error messages.


.. _--draft-location:

--draft-location <remote>
.........................
    Location to which the `draft`_ command rsync's from the local wheelhouse.
    
    If ``<remote>`` can be accessed via https,
    it can be used as a pypi-style package repository with:
    
        ``pip install --extra-index-url <url>/simple ...``
    
    For example after:
    
        ``draft --draft-location julian@ghostscript.com:public_html/wheels-1.27.2``
    
    One can install packages with:
    
        ``pip install --extra-index-url https://ghostscript.com/~julian/wheels-1.27.2/simple pymupdf ...``
    
    [Note the trailing ``/simple``.]


.. _--git-compare-remote:

--git-compare-remote <directory>
................................
    Show information about git checkout ``<directory>``.
    
    * ``branch`` - current branch or None if detached head.
    * ``delta`` - one of:
    
      * ``0`` - directory is identical to remote branch head.
      * ``+1`` - directory is ahead of remote branch head.
      * ``-1`` - directory is behind (or unrelated to) the remote branch head.
      * ``None`` - no information available, e.g. detached head or branch does not exist on remote.
    
    * ``sha_local`` - sha of local branch head.
    * ``sha_remote`` - sha of remote branch head.
      
    
    Also see `--git-compare-remotes`_.


.. _--git-compare-remotes:

--git-compare-remotes (bool)
............................
    Show information about all packages that are specified as local checkouts.
    
    See `--git-compare-remote`_ for the output format.


.. _--git-depth:

--git-depth <depth>
...................
    Set git depth when cloning/updating package specified with ``git:...``.
    
    Also see:
    
    * `-i`_.


.. _--git-local-detailed:

--git-local-detailed (bool)
...........................
    Default is false.
    
    If true, we include any branch/tag/remote specification in local git clone
    path with ``git:...``.
    
    We do not include Git sha's because this is less useful.
    
    For example with ``--git-local-detailed -m=git:-b 1.27.x``,
    the local directory will be ``aptest-git-mupdf--b_1.27.x``.
    
    Also see:
    
    * `-i`_.


.. _--git-modify:

--git-modify <package> <command>
................................
    Run ``<command>`` in git checkout of ``<package>`` after clone/update.
    
    * ``<package>`` must be specified elsewhere with ``git:...``.
    * ``<package>`` can be a package alias, for example ``4llm``.
    * Can be specified multiple times.
    * For example ``--layout 'git:--depth 10' git-modify layout 'git revert --no-commit beaef581558ba'``.
    
      Note the use of ``--depth`` to change default checkout depth of 1,
      so that the ``git revert`` command can work.

    Also see `-i`_.

.. _--gnn-doclaynet-dir:

--gnn-doclaynet-dir <doclaynet_dir>
...................................
    Set the DocLayNet directory.
    
    * If `gnn-download`_ is specified, it will populate this directory as required.
    
    * Otherwise ``<doclaynet_dir>`` should be an existing DocLayNet directory,
      with subdirectories ``COCO``, ``JSON``, ``PDF``, ``PNG``.
      
    * Default is ``datasets/DocLayNet``.


.. _--gnn-doit:

--gnn-doit (bool)
.................
    If 0 (the default) we never download/extract DocLayNet.


.. _--gnn-show-*:


.. _--gnn-show-graph:

--gnn-show-graph <path>
.......................
    Override default name of gnn-graph output file in `gnn-show`_ command.


.. _--gnn-show-path:

--gnn-show-path <path>
......................
    Add comma-separated paths of ``test-gnn-*.json`` files for the `gnn-show`_ command.
    
    Can be called multiple times.


.. _--gnn-show-select:

--gnn-show-select <expression>
..............................
    Specify expression to use to select ``test-gnn-*.json`` files for the `gnn-show`_ command.

    ``<expression>`` should be a Python expression that looks at Python dict ``results``.

    ``<results>`` will actually be a ``doct.Doct()`` so dotted notation can
    also be used for keys that are legal Python identifiers.

    Example::
    
        --gnn-show-select "'environ' in results and results.environ.USER=='jules' and results.python['platform.system()']=='Windows' and  results.state.get('limit')==5"


.. _--gnn-show-text:

--gnn-show-text <path>
......................
    Override default filename of `gnn-show`_ text output.


.. _--graal:

--graal (bool)
..............
    If true we use Graal environment.

    As of 2025-08-04, if true:
    
    * We assert-fail if both `cibw`_ and non-cibw commands are specified.
    * If the `cibw`_ command  is specified:

      * We use a conventional venv.
      * We set ``CIBW_ENABLE=graalpy``.
      * We set ``CIBW_BUILD = 'gp*'``.

    * Otherwise we:

      * Don't create a conventional venv.
      * Clone the latest pyenv and build it.
      * Use pyenv to install graalpy.
      * Use graalpy to create venv.

    [After the first time, suggest ``-v 1`` to avoid delay from
    updating/building pyenv and recreating the graal venv.]


--help
......
    Show this help.
    
    Also see:
    
    * `Getting help on individual commands and options`_
    * `--help`_
    * `-h`_
    * `docs`_
    * `help`_


.. _--key:

--key <prefix> <path>[,<env>]
.............................

    Specify a key file and/or environment variable,
    to be used for matching URLs or git remotes etc.

    * The longest matching <prefix> is used.
    * A match is only made if ``<prefix>`` or ``<env>`` exist.
    * ``<path>`` is the path of a file containing the key.
    * ``<path>`` is ignored if it is an empty string.
    * ``<env>`` is the name of an environment variable containing the key.
    * Special pseudo-urls for uploading to pypi.org with twine:
    
      * ``https://upload.pypi.org/``
      * ``https://upload.test.pypi.org/``

    For example:

    * Use file ``thirdparty-so-key`` for accessing git remotes starting with ``git@gitlab.artifex.com:``:

      ``--key git@gitlab.artifex.com: thirdparty-so-key``

    * Also specify an environment variable for a Github repository secret,
      that allows access to gitlab when running in a Github action.

      ``--key git@gitlab.artifex.com: thirdparty-so-key,PYMUPDFPRO_SETUP_SOT_KEY``

    * Specify a file containing the pypi.org token to be used by the `upload`_ command:

      ``--key https://upload.pypi.org/ token-pypi.org``

    It can be convenient to put `--key`_ options in `~/.aptest`_, for example::

        # Key for pypi.org for use by `upload` command.
        --key https://upload.pypi.org/ token-pypi.org

        # Key for Github ReST operations used by `-r @github`.
        --key https://api.github.com/ token-github.com

        # Key for accessing repositories on Github.
        --key git@github.com: artifex-software-ssh-key,ARTIFEX_SOFTWARE_SSH_KEY

        # Key for accessing repositories on Artifex Gitlab.
        --key git@gitlab.artifex.com: thirdparty-so-key,PYMUPDFPRO_SETUP_SOT_KEY

    * When keys are used for ssh operations, Aptest runs ssh with
      ``StrictHostKeyChecking=no``,
      which may end up writing to ``~/.ssh/known_hosts``.

    Also see:

    * `Keys/tokens`_.


.. _--langchain:

--langchain <langchain-pymupdf-layout-location>
...............................................
    Specify location of package ``langchain-pymupdf-layout``.
    
    Alias for ``-i langchain_pymupdf_layout <langchain-pymupdf-layout-location>``.
    
    Also see:

    * `-i`_.
    * `--langchain-pymupdf-layout`_.


.. _--langchain-pymupdf-layout:

--langchain-pymupdf-layout <langchain-pymupdf-layout-location>
..............................................................

    Specify location of package ``langchain-pymupdf-layout``.
    
    Alias for ``-i langchain_pymupdf_layout <langchain-pymupdf-layout-location>``.
    
    Also see:

    * `-i`_.
    * `--langchain`_.


.. _--layout:

--layout <pymupdf_layout-location>
..................................
    Specify location of package ``pymupdf_layout``.
    
    Alias for ``-i pymupdf_layout <pymupdf_layout-location>``.
    
    Also see:
    
    * `-i`_.
    * `--pymupdf_layout`_.


.. _--muinfer:

--muinfer <location>
....................
    Alias for ``-i muinfer <location>``. See `MuInfer and MuOCR`_.


.. _--muocr:

--muocr <location>
..................
    Alias for ``-i muocr <location>``. See `MuInfer and MuOCR`_.


.. _--mupdf:

--mupdf <mupdf-location>
........................
    Specify location of pseudo package ``mupdf``.
    
    Alias for ``-i mupdf <mupdf-location>``.
    
    Also see:
    
    * `-i`_.
    * `-m`_.


.. _--marina:

--marina <smartoffice-marina-location>
......................................

    Specify location of pseudo package ``smartoffice-marina``.
    
    Alias for ``-i smartoffice-marina <smartoffice-marina-location>``.
    
    Also see:
    
    * `--smartoffice-marina`_.


.. _--neoso:

--neoso <smartoffice-neo-location>
....................................

    Specify location of pseudo package ``smartoffice-neo``.
    
    Alias for ``-i smartoffice-neo <smartoffice-neo-location>``.
    
    Also see:
    
    * `--smartoffice-neo`_.
    * `--sot-neo`_.


.. _--office:

--office <pymupdf_office-location>
..................................
    Specify location of package ``pymupdf_office``.
    
    Alias for ``-i pymupdf_office <pymupdf_office-location>``.
    
    Also see:
    
    * `--pymupdf_office`_.


.. _-p:

-p <pymupdf_core-location>
...............................
    Specify location of package ``pymupdf_core``.
    
    Alias for ``-i pymupd_core <location>``.
    
    Also see:
    
    * `-i`_.
    * `--pymupdf_core`_.


.. _--pdf2docx:

--pdf2docx <pdf2docx-location>
..............................
    Specify location of package ``pdf2docx``.
    
    Alias for ``-i pdf2docx <pdf2docx-location>``.
    
    Also see:
    
    * `-i`_.


.. _--pdf4llm:

--pdf4llm <pdf4llm-location>
..............................
    Specify location of package ``pdf4llm``.
    
    For local checkout this should be the root of a ``pymupdf4llm`` checkout;
    Aptest already knows to use the subdirectory `pdf4llm/`.
    
    Alias for ``-i pdf4llm <pdf4llm-location>``.
    
    Also see:
    
    * `-i`_.


.. _--pdf_feature_inspector:

--pdf_feature_inspector <pdf_feature_inspector-location>
........................................................
    Specify location of package ``pdf_feature_inspector``.
    
    Alias for ``-i pdf_feature_inspector <pdf_feature_inspector-location>``.
    
    Also see:
    
    * `-i`_.
    * `--pfi`_.


.. _--pfi:

--pfi <pdf_feature_inspector-location>
......................................
    Specify location of package ``pdf_feature_inspector``.
    
    Alias for ``-i pdf_feature_inspector <pdf_feature_inspector-location>``.
    
    Also see:
    
    * `-i`_.
    * `--pdf_feature_inspector`_.


.. _--pro:

--pro <pymupdfpro-location>
...........................
    **2026-09-01: This is obsolete and only works if deliberately building with
    an old checkout.**
    
    Specify location of package ``pymupdfpro``.
    
    Alias for ``-i pymupdfpro <pymupdfpro-location>``.
    
    Also see:
    
    * `--pymupdfpro`_.


.. _--pymupdf:

--pymupdf <pymupdf-location>
............................
    Specify location of empty package ``pymupdf``.
    
    Alias for ``-i pymupdf <pymupdf-location>``.
    
    Also see:
    
    * `-i`_.
    * `--pall`_.


.. _--pymupdfpro:

--pymupdfpro <pymupdfpro-location>
..................................
    **2026-09-01: This is obsolete and only works if deliberately building with
    an old checkout.**
    
    Specify location of package ``pymupdfpro``.
    
    Alias for ``-i pymupdfpro <pymupdfpro-location>``.
    
    Also see:
    
    * `--pro`_.


.. _--pymupdf4llm:

--pymupdf4llm <pymupdf4llm-location>
....................................
    Specify location of package ``pymupdf4llm``.
    
    Alias for ``-i pymupdf4llm <pymupdf4llm-location>``.
    
    Also see:
    
    * `-i`_.
    * `--4llm`_.

.. _--pymupdf_core:

--pymupdf_core <pymupdf_core-location>
......................................
    Specify location of package ``pymupdf_core``.
    
    Alias for ``-i pymupdf_core <pymupdf_core-location>``.
    
    Also see:
    
    * `-i`_.
    * `-p`_.


.. _--pymupdf_layout:

--pymupdf_layout <pymupdf_layout-location>
..........................................
    Specify location of package ``pymupdf_layout``.
    
    Alias for ``-i pymupdf_layout <pymupdf_layout-location>``.
    
    Also see:
    
    * `-i`_.
    * `--layout`_.


.. _--pymupdf_office:

--pymupdf_office <pymupdf_office-location>
..........................................
    Specify location of package ``pymupdf_office``.
    
    Alias for ``-i pymupdf_office <pymupdf_office-location>``.
    
    Also see:
    
    * `-i`_.
    * `--office`_.


.. _--pytest:

--pytest <pytest-flags>
.......................
    Specify extra `pytest <https://docs.pytest.org>`_ flags when Aptest runs ``pytest``.
    
    Used by the `test`_ and `cibw`_ commands.
    
    For example:
    
    * ``--pytest '-k test_123'``
    * ``--pytest '-v -k "test_123 or test_246"'``


.. _--pytest-junit-xml:

--pytest-junit-xml: (bool)
..........................
    If true, the `cibw`_ and `test`_ commands will run ``pytest`` with extra arg ``--junit-xml``
    and add the generated information
    (converted from xml to json)
    into the final ``aptest-wheelhouse/results.json`` file.
    
    Default is false.


.. _--pytest-path:

--pytest-path <pytest_path>
...........................
    Specify a directory/file/test-function to be used by
    `pytest <https://docs.pytest.org>`_
    with the `test`_ and `cibw`_ commands,
    relative to each project root directory.
    
    Can be specified multiple times.
    Default is ``<package_root>/tests/``.


.. _--pytest-timeout:

--pytest-timeout <timeout-secs>
...............................
    Install `pytest-timeout <https://pypi.org/project/pytest-timeout/>`_ and run
    pytest with ``--timeout <timeout-secs>``.
    
    * Note that this does not interrupt extension code.


.. _--pytest-timeout-method:

--pytest-timeout-method <method>
................................
    Run pytest with ``--method <method>`` (requires `--pytest-timeout`_).


.. _--pytest-wrap:

--pytest-wrap gdb | valgrind | helgrind | pyinstrument | ''
...........................................................
    Makes `test`_ command run `pytest <https://docs.pytest.org>`_ under specified tool.
    
    With ``gdb``:
    
    * Extra args can be specified with `--pytest-wrap-gdb-args`_.

    With ``pyinstrument``:
    
    * We run pytest under
      `pyinstrument <https://pyinstrument.readthedocs.io/en/latest/guide.html>`_.
    
    * We generate these files:
    
      * ``<wheelhouse_dir>/pyintrument_<package>.txt``
      * ``<wheelhouse_dir>/pyintrument_<package>.html``
      * ``<wheelhouse_dir>/pyintrument_<package>.pyisession``
    
    * The ``.pyisession`` file can be used to generate other reports.
    * With `-r`_, remote ``.pyisession`` files will be synced back to local wheelhouse.
    
    If an empty string is used, we use the default behaviour.


.. _--pytest-wrap-gdb-args:

--pytest-wrap-gdb-args <args>
.............................
    Add extra gdb args with ``--pytest-wrap gdb``; see `--pytest-wrap`_.


.. _--python:

--python <python>
.................
    Set Python to use. If set we re-run ourselves using the specified
    python command.
    
    For example ``--python python3.15t``.
    
    If `-r`_ is specified, this only effects the remote invocation.


--release-*
...........

Builds release wheels etc on Github.

General notes:

* Use upper-case package locations
  (see `-i`_'s `upper-case-package names`_ section),
  typically specified in `~/.aptest`_.

* Require that `--wheelhouse-release`_ has been specified,
  and use its value for the wheelhouse.

  * The new value must be different from the default wheelhouse,
    so that we can protect against non-release builds deleting a partially complete
    release procedure.

  * We never remove the contents of this wheelhouse,
    because multiple invocations of Aptest are required to build the release wheels. So
    `--clean-wheelhouse`_ is ignored.

* We fail if ``--MUPDF`` is specified - release builds must use ``pymupdf_core``'s hard-coded default mupdf.

* We use `--remote-github-workflow-identity`_ to gather Github workflow ids for later use with `upload2`_.

Also see:

* `Release procedure`_.
* `--wheelhouse`_.
* `--wheelhouse-release`_.

--release-1
...........
    Build release wheels for
    ``pymupdf``, ``pymupdf_office``, ``pymupdf4llm`` (empty), ``pdf4llm`` and ``pymupdf_layout`` (empty),
    for ``linux-x64``, ``windows-x64`` and ``macos-arm64``.
        
    Also builds sdists.

    See `MuInfer and MuOCR`_ for dependency selection and release staging.


--release-2
...........
    Build release wheels for
    ``pymupdf``, ``pymupdf_office``, ``pymupdf4llm`` (empty), ``pdf4llm`` and ``pymupdf_layout`` (empty),
    for ``linux-arm64``.
    
    Also see `Release procedure`_.


--release-3
...........
    Build release ``pymupdf_lite`` wheel
    for ``linux-x64``, ``windows-x64`` and ``macos-arm64``.
    
    Also builds sdists.
    
    Also see `Release procedure`_.


--release-4
...........
    Build release ``pymupdf_lite`` wheel for ``linux-x64-musl``.
    
    Also see `Release procedure`_.


--release-5
...........
    Build release ``pymupdf_lite`` wheel for ``pyodide``.
    
    Also see `Release procedure`_.


--release-6
...........
    Build  release ``pymupdf_lite`` wheel for ``linux-x64`` and python-3.14t and python-3.15t (free-threading).
    
    Also see `Release procedure`_.


--release-7
...........
    Build release ``pymupdf_lite`` wheel for ``windows-arm64``.
    
    Also see `Release procedure`_.


--release-8
...........
    Build release ``pymupdf_lite`` wheel for ``macos-intel``.
    
    Also see `Release procedure`_.


--release-9
...........
    Build release ``pymupdf_lite`` wheel for ``windows-x32``.
    
    Also see `Release procedure`_.


--release-10
............
    Build release ``pymupdf_lite`` wheel for ``linux-arm64``.
    
    Also see `Release procedure`_.


--release-11
............
    Build release ``pymupdf`` wheel for ``windows-arm64``.
    
    This does not currently build ``pymupdf-office``, because
    smartoffice/marina does not build with Github windows-arm64 VS 2026.
    
    Also see `Release procedure`_.


.. _--remote-do:

--remote-do (bool)
..................
    [For debugging.]

    Default is true.
    
    If false (``--remote-do=0``) we don't sync to remote and we don't run any
    commands on remote. But we do sync remote wheels to local.


.. _--remote-github-runners:

--remote-github-runners <github-runners-modify>
...............................................
    Comma-separated ordered list of modifications to the list of
    Github runners on which `-r @github`_ runs.

    This list defaults to runners for Linux-x64, Windows-x64
    and MacOS-arm64. Then for each comma-separated item in
    ``<github-runners-modify>``:

    * ``-<name>``: removes runner ``<name>`` from the list.
    * ``+<name>`` and ``<name>``: adds runner ``<name>`` to the list.
    * ``-`` removes all runners from the list.

    In addition if the first item does not start with ``+`` or ``-`` we
    first remove all runners from the list.

    We allow aliases for Github runners names:
    
    * ``linux``, ``linux-intel``.
    * ``linux-arm``.
    * ``macos``, ``macos-arm``.
    * ``macos-intel``.
    * ``windows``, ``windows-intel``.
    * ``windows-arm``, ``windows-arm64``.

    For example:

    * Run only on windows-arm::
      
        --remote-github-os windows-arm
        --remote-github-os -,+windows-arm


.. _--remote-github-workflow-check:

--remote-github-workflow-check (bool)
.....................................
    If true (the default), we do not download artifacts from a failed workflow.

    Otherwise we download artifacts regardless of whether the workflow failed.

    Also see:
    
    * `remote-github-wait`_
    * `-r`_


.. _--remote-github-workflow-id:

--remote-github-workflow-id <workflow_id>
.........................................
    Used with `remote-github-wait`_, specifies a workflow id to wait for and
    download from.
    
    Previous downloads are not repeated unnecessarily:
    
    * Downloads are made to a temporary file that is then atomically renamed.
    * Files that already exist locally are not downloaded again.
    
    Can be specified multiple times to wait for multiple workflows.
    
    Also see:
    
    * `--remote-github-workflow-ids`_


.. _--remote-github-workflow-ids:

--remote-github-workflow-ids <workflow_ids>
...........................................
    Like `--remote-github-workflow-id`_,
    but allows specification of multiple (space-separated) ids.


.. _--remote-github-workflow-identity:

--remote-github-workflow-identity <name>
........................................
    Adds mapping from ``<name>`` to id of Github workflow created by `-r @github`_,
    to file ``<wheelhouse>/remote_github_workflow_identities.json``.
    
    Used by `--release-*`_ to remember workflow ids, so they can be used by `upload2`_.
    
    Also see:
    
    * `--release-*`_.
    * `upload2`_.
    * `upload2-test`_.


.. _--remote-github-yml:

--remote-github-yml <yml>
.........................
    With `-r @github`_, run the specified ``.yml`` Github workflow (leafname only) instead
    of running ``aptest.py``.
    
    * If ``<yml>`` is of the form ``<package>:<yml2>``,
      we run the ``<yml2>`` workflow in ``<package>``'s Github repository.
    
    * Otherwise if no packages are specified,
      we run the ``<yml>`` workflow in Github's ``ArtifexSoftware/aptest`` repository.
    
    * Otherwise exactly one package must be specified,
      and we run the ``<yml>`` workflow in its Github repository.


.. _--remote-github-yml-inputs:

--remote-github-yml-inputs <inputs>
...................................
    Specify inputs used with `--remote-github-yml`_. ``<inputs>`` should be a
    comma-separated list of ``<name>=<value>`` pairs.
    
    For example if the ``.yml`` file has::
    
        on:
          workflow_dispatch:
            inputs:
              args:
                type: string
                default: ''
                description: 'Arguments to pass to aptest.py'
    
    Then::
    
        --remote-github-yml-inputs 'args=-o windows'


.. _--remote-prefix:

--remote-prefix <remote_prefix>
...............................
    Run remote using specified (Python) command. Ignored by `-r @github`_.


.. _--remote-prefix-default:

--remote-prefix-default <remote> <prefix>
.........................................
    Sets default remote prefix for a specific remote when specified with
    ``-r <remote>``. For example to always use python-3.12 on remote machine
    ``jules-asus``, use::

        --remote-prefix-default jules-asus python312
    
    Also see `~/.aptest`_.


.. _--remote-reverse-sync:

--remote-reverse-sync (bool)
............................
    If true, remote wheelhouse is rsync-ed to local machine after running on
    remote with `-r`_.


.. _--remote-rsync-path:

--remote-rsync-path <remote_rsync_path>
.......................................
    Specify ``--rsync-path`` when running rsync, to identify location of
    rsync on remote. E.g. ``--remote-rsync-path 'wsl rsync'`` if remote is
    a Windows machine with rsync installed in the default WSL system.


.. _--remote-rsync-wsl:

--remote-rsync-wsl (bool)
.........................
    [Experimental.]

    If true we tweak various things to cope with remote using wsl rsync.


.. _--remote-sync:

--remote-sync <path>
....................
Copy ``<path>`` (a file or directory) to remote.

* Can be specified multiple times.


.. _--results-push:

--results-push (bool)
.....................

    Experimental.
    
    After running all commands,
    push ``<wheelhouse>/results.json`` to https://github.com/ArtifexSoftware/PyMuPDF-performance-results.git.
    
    * This happens regardless of whether commands failed.
    
    * Use `--pytest-junit-xml`_ to also include pytest information in ``results.json``.

    Also see:
    
    * `results-push`_.


.. _--run:

--run <package> <command>
.........................
    Make `run`_ command run the specified command within checkout of
    ``<package>``.
    
    ``<package>`` can also be a package alias, for example ``-run p '...'``.

    If ``<package>`` is empty string, ``<command>`` is run in the current directory.


.. _--set-swig:

--set-swig <swig>
.................
    Specify what swig to use.
    
    * If ``pip:...`` we install using pip.

    * (Unix only) If ``git:...`` we clone/update/build swig from a git repository.

      We default to https://github.com/swig/swig.git branch master, so these
      are all equivalent::

          --set-swig 'git:--branch master https://github.com/swig/swig.git'
          --set-swig 'git:--branch master'
          --set-swig git:
    
    * Otherwise should be the swig binary to use.


.. _--set-swig-quick:

--set-swig-quick (bool)
.......................
    If true and `--set-swig`_'s ``<swig>`` value starts with ``git:``, we do not
    update/build swig if it is already present.


.. _--show-metadata:

--show-metadata <wheel-path>|<sdist>
....................................
    Shows contents of the METADATA file in specified wheel or sdist.
    
    * Can be specified multiple times.


.. _--smartoffice:

--smartoffice <smartoffice-location>
....................................
    Specify location of package ``smartoffice``.
    
    Alias for ``-i smartoffice <smartoffice-location>``.
    
    Also see:
    
    * `-i`_.
    * `--sot`_.


.. _--smartoffice-marina:

--smartoffice-marina <smartoffice-marina-location>
..................................................
    Specify location of package ``smartoffice-marina``, an alternative to ``--smartoffice``.
    
    Alias for ``-i smartoffice-marina <smartoffice-marina-location>``.
    
    Also see:
    
    * `-i`_.
    * `--marina`_.


.. _--smartoffice-neo:

--smartoffice-neo <smartoffice-neo-location>
............................................
    Specify location of package ``smartoffice-neo``, an alternative to ``--smartoffice``.
    
    Alias for ``-i smartoffice-neo <smartoffice-neo-location>``.
    
    Also see:
    
    * `-i`_.
    * `--neoso`_.
    * `--sot-neo`_.


.. _--sot:

--sot <smartoffice-location>
............................

    Specify location of package ``smartoffice``.
    
    Alias for ``-i smartoffice <smartoffice-location>``.
    
    Also see:
    
    * `--smartoffice`_.


.. _--sot-neo:

--sot-neo <smartoffice-neo-location>
....................................

    Specify location of package ``smartoffice-neo``.
    
    Alias for ``-i smartoffice-neo <smartoffice-neo-location>``.
    
    Also see:
    
    * `--smartoffice-neo`_.
    * `--neoso`_.


.. _--system-packages:

--system-packages (bool)
........................
    If true, automatically install required system packages such as
    Valgrind, using ``apt`` on Linux and ``brew`` on MacOS. Default is true if
    running as Github action, otherwise false.


.. _--system-site-packages:

--system-site-packages (bool)
.............................
    If true, use ``--system-site-packages`` when creating venv. Defaults is false.


.. _--tee-auto:

--tee-auto (bool)
.................
    If true, we copy log output to file ``aptest-out-YYYY-mm-dd-HH-MM-SS``, and on
    exit create convenience softlink ``aptest-out``.
    
    Otherwise we cancel any existing tee.
    
    If `-r`_ is used to run on a remote machine (not ``@github`),
    we create a second convenience softlink called ``aptest-out-<remote>``.
    
    Default is false.
    
    Can be useful to put this in `~/.aptest`_.


.. _--tee-path:

--tee-path <path>
.................
    Copy log output to file ``<path>``.
    
    Can be useful to put this in `~/.aptest`_.


.. _--test-extra-packages:

--test-extra-packages <names>
.............................
    Installs specified comma-separated packages from https://pypi.org before
    running tests in `test`_ command.


.. _--test-gnn-cache:

--test-gnn-cache (bool)
.......................
    If true, ``test-gnn*`` commands look for a matching ``test-gnn-*.json``
    file. If one is found, we do not run, instead creating softlinks to
    the matching ``.json`` file.

    To match, we require all fields in a ``.json`` file match the file
    that we would create for the current run, except for:

    * ``['results']`` - not available for the current run, obviously.
    * ``['t_start']``
    * ``['t_duration']``
    * ``['pip-list']`` - we allow changes to misc other packages, e.g. version numbers may vary.

    We require the other settings to be identical, such as:

    * OS, machine name, username etc.
    * Python version, implementation etc.
    * How Artifex packages were specified, e.g. ``-p git:`` or ``-p pip:``.
    * git sha's and diffs for Artifex packages specified with ``git:`` or local checkout.
    * https://pypi.org version numbers for Artifex packages specified with ``pip:...``.
    * Any `--test-gnn-limit`_ value.


.. _--test-gnn-det:

--test-gnn-det <gnn_det>
........................
    This is required by `test-gnn`_.
    
    Sets the Python script to be run,
    relative to the root of the ``pymupdf_layout`` checkout.
    
    For example:
    
    * ``--test-gnn-det eval/eval_pymupdf4llm.py``
    
    One can specify extra args by including them in ``<gnn_det>``, for example:
    
    ``--test-gnn-det 'eval/eval_pymupdf4llm.py --foo 3.14 --bar 2.71'``

    Aptest will append a fixed set of args, for example::
    
        cd pymupdf_layout && python eval/eval_pymupdf4llm.py
            --foo 3.14
            --bar 2.71
            --pdf_dir <pdf_dir>
            --result_csv_path <test-gnn-results/test-gnn-{YYYY-mm-dd-HH-MM-SS}.csv
            --result_json_path <test-gnn-results/test-gnn-{YYYY-mm-dd-HH-MM-SS}.json
            --limit <test_gnn_limit>
    

.. _--test-gnn-extra:

--test-gnn-extra <key>=<value>
..............................
    Adds specified ``key=value`` pair to the root of the results dict
    created by `test-gnn`_.


.. _--test-gnn-limit:

--test-gnn-limit <limit>
........................
    Set number of gnn files to tested by `test-gnn`_. Default is all.


.. _--test-gnn-out:

--test-gnn-out <path>
.....................
    Where to write json data containing test details from `test-gnn`_. Default
    is a filename containing the current date and time.


.. _--test-gnn-push:

--test-gnn-push (bool)
......................
    If true, we push gnn results from `test-gnn`_ to
    https://github.com/ArtifexSoftware/PyMuPDF-pymupdf-results. Default is false.


.. _--test-quick:

--test-quick (bool)
...................
    If true (default is false),
    we avoid running some individual tests that are known to be particularly slow.
    
    This is done by setting package-specific hard-coded environment variables:
    
    * ``pymupdf`` and ``pymupdf_lite``:
      
      ``PYMUPDF_TEST_QUICK=1``
    
    * ``aptest``:
      
      ``APTEST_TEST_QUICK=1``


.. _--ticker:

--ticker <delay>
................
    Use ticker with specified delay. Disabled if ``delay==0``. Default is
    0.5.


.. _--upload2-doit:

--upload2-doit (bool)
.....................
    If false (the default), `upload2`_ does not run the final pypa/gh-action-pypi-publish action on Github.
    
    Also see:
    
    * `--upload2-modify`_
    * `upload2`_
    

.. _--upload2-modify:

--upload2-modify <deltas>
.........................
    Allows control over what files are uploaded to pypi.org.
    
    ``<deltas>`` are as described in `--wheelhouse-modify-deltas`_.
    
    Also see:
    
    * `--upload2-doit`_
    * `upload2`_
    * `wheelhouse-modify`_
    

.. _--venv-name:

--venv-name <venv_name>
.......................
    Sets the venv name used by `-v`_.
    
    Default is ``venv-aptest-<python-version>-<word-size>``,
    for example ``venv-aptest-3.14.2-64``.


.. _--v1:

--v1 (bool)
...........
    Change internal package definitions so we build/test pre-2.0 packages.
    
    * Better to be the first command-line arg.
    * Removes package ``pymupdf_core``.
    * Removes package ``pymupdf``'s ``pure`` tag.
    * `--release-*`_ is not supported.


.. _--wheelhouse:

--wheelhouse <wheelhouse_dir>
.............................
    Directory in which to place wheels, instead of
    default ``aptest-wheelhouse``.
    
    If ``@`` we use the wheelhouse specified by `--wheelhouse-release`_.
    
    Also see:
    
    * `--clean-wheelhouse`_.
    * `--wheelhouse-release`_.
    * `cibw`_.
    * `test`_.


.. _--wheelhouse-modify-deltas:

--wheelhouse-modify-deltas <deltas>
...................................
    Comma-separated list of modifications that the `wheelhouse-modify`_ command should apply to the wheelhouse directory.
    
    ``<deltas>`` should be a comma-separated list of glob patterns, each prefixed with ``+`` or ``-``.
    
    * The glob patterns are processed in order.
    * If the prefix is ``-``, files that match the glob pattern are flagged for removal.
    * If the prefix is ``+``, flags are cleared for matching files.
    
    Also see:
    
    * `--wheelhouse-modify-doit`_
    * `wheelhouse-modify`_


.. _--wheelhouse-modify-doit:

--wheelhouse-modify-doit (bool)
...............................
    If false, `wheelhouse-modify`_ does nothing.
    
    Default is true.
    
    Also see:
    
    * `--wheelhouse-modify-deltas`_
    * `wheelhouse-modify`_


.. _--wheelhouse-release:

--wheelhouse-release <wheelhouse_release>
.........................................
    Directory in which to place wheels when building releases.
    
    Also see:
    
    * `--wheelhouse`_.
    * `--release-*`_.


.. _--4llm:

--4llm <location>
.................
    Specify location of package ``pymupdf4llm``.
    
    Alias for ``-i pymupdf4llm <location>``.
    
    Also see:
    
    * `-i`_.
    * `--pymupdf4llm`_.


Special arguments
^^^^^^^^^^^^^^^^^

completion
..........
    Must be the only arg. Writes an Aptest bash completion script to stdout.

    The completion script works by internally running ``aptest.py`` in
    completion mode (where ``COMP_LINE`` is defined), where it writes valid
    completions to stdout.

    When in completion mode, Aptest will append diagnostics to file
    ``APTEST_COMPLETION_DEBUG`` if defined.
    
    Also see `Argument completion with Bash`_.


Changelog
---------

**2026-12-30**

* Updates to release procedure.
* `--python`_ - fixed with remote invocation.
* `--results-push`_ - new option.
* `<results_dict.py>`__ - new, help for processing ``results.json``.
* `results-push`_ - new command.
* ``results.json`` - added system information.
* Use ``https://`` for hard-coded public git remotes instead of ``git@``.
  This avoids the need for an ssh key when cloning etc,
  for example simplifies testing PRs that use an external fork.


**2026-12-18**

* Added `Environment variables`_ section.
* Fixed breakage of bash completion.
* In `<README.rst.html>`__, hide older changelog entries by default,
  using ``<details>...</details>``.
* Removed use of APTEST_VENV=0 to disable create/enter venv.
  Instead use AUTOVENV_DOIT=0 - see `Python virtual environments`_.
* Show help text for individual command/option if followed by ``-h`` or ``--help``.
  See `Getting help on individual commands and options`_.
* `--pytest-wrap`_
  
  * Added support for ``valgrind drd``.
  * Fixed use of ``valgrind`` and ``helgrind`` with free threading Python.
  * Accept empty string, uses the default behaviour.
* `--remote-reverse-sync`_ - new, controls whether we copy remote wheelhouse back to local machine;
  default is now false.
* `-r @github`_ - ignore git hooks when committing/pushing local checkouts to user branch on github.


.. raw:: html

    <details>
    <summary>Show/hide full changelog</summary>


**2026-12-15**

* In `Release procedure`_, added section about finding issues/tests that are fixed by a new mupdf version.
* Aptest's own tests now default to not running the very slow tests.
  These tests can be enabled with ``--test-quick=0``.


**2026-12-14**

* Added `Motivations for release procedure`_.
* Show Aptest version on startup.
* `-r @github`_ - allow push to Github even if checkout has detached head.
  (For example allows use with ``git bisect``.)
* ``.github/workflows/test_pyodide.yml`` - experimental workflow to test Pymupdf on Pyodide.
* `help`_ - new, builds `<README.rst.html>`__ and opens in web browser.


**2026-12-08**

* Added new README section `Why Aptest was written`_.
* On windows-arm64, test ``pymupdf`` instead of just ``pymupdf-lite``.
* Warn if `test`_ is specified before `build`_.
* `--check-glob-num`_ - new, checks number of files matching a glob pattern.
* `--release-11`_ - new, for ``pymupdf-windows-arm64``.
* `Release procedure`_ - update to use `upload2`_.
* `upload2`_ - check number of wheels and sdists matches hard-coded expectations.


**2026-11-30**

* Use a file lock when creating <wheelhouse>/simple/.


**2026-11-25 b**

* Fixed uploads to pypi.org.
  However currently `upload2-test`_ uploads to pypi.org, same as `upload2`_.


**2026-11-25**

* Fixed generation of aptest-wheelhouse/simple/ with multiple architectures.


**2026-11-24 b**

* Fixed spelling of 'provenance'.
* Fixed .github/workflows/test_aptest.py on macos.


**2026-11-24**

* Lint fixes.


**2026-11-23 b**

* Fixed `pip install` of aptest - need to include new file
  simple_repository.py.


**2026-11-23**

* Fix to cope with removal of piprepo from pypi.org.

  * We now use our own code to create <wheelhouse>/simple/.
* `upload2`_: added information about configuring pypi projects to create provenance information.


**2026-11-19**

* `--key`_ - added support for test.pypi.org.
* `--remote-github-workflow-check`_ - new.
* `--remote-github-workflow-id`_ - can now be specified multiple times.
* `--remote-github-workflow-identity`_ - new.
* `--remote-github-workflow-ids`_ - new.
* `--wheelhouse-modify-deltas`_ - new.
* `--wheelhouse-modify-doit`_ - new.
* `remote-github-wait`_ - new command to wait for existing github workflows.
  Allows waiting for existing workflow when running on github itself.
* `upload-test`_ - new.
* `wheelhouse-modify`_ - new.
* Improved how we cope with varying availability of ``onxxruntime``.
* Experimental changes to allow releases to pypi with provenance.
  
  * `upload2`_ - new.
  * `upload2-test`_ - new.
  * `--upload2-doit`_ - new.
  * `--upload2-modify`_ - new.


**2026-11-06**

* Fixed use of separate build and test locations with `cibw`_ - see `-i`_.
* Added `--check-identical-versions`_ and use with `--release-*`_.


**2026-11-02**

* `Release procedure`_: - added lock/unlock of Pymupdf branch ``main``.
* Avoid error when parsing output of ``git ls-remote``,
  for `--check-pulled`_ and `--check-pushed`_.


**2026-10-30**

* Added support for empty package ``pymupdfpro``.
* Created special failing sdist for ``pymupdfpro``.
* Fixed errors in autovenv tests.
* Improved `Release procedure`_.
* Make generated ``pymupdf_layout`` and ``pymupdf4llm`` wheels require python>=3.11.
* Make generated ``pymupdf_layout`` and ``pymupdf4llm`` wheels require specific version of ``pymupdf``.
* Make generated ``pymupdf_layout`` and ``pymupdf4llm`` wheels require specific versions of each other.
* Set ``APTEST_WHEELHOUSE`` when running tests via `test`_ or `cibw`_.
* `--git-compare-remotes`_: this is now a bool option.
* `--history`_: new.
* `--show-metadata`_: also work with ``.tar.gz`` sdist files, and improved auto-complete.
* ``--sdist``: removed.
* `sdist`_: new.


**2026-10-16**

* Added `--check-pulled`_.
* Added `--git-compare-remote`_.
* Added `--git-compare-remotes`_.
* In `--release-*`_, also build ``pymupdf-lite`` for core architectures.


**2026-10-15**

* Added `--show-metadata`_, for showing contents of METADATA in a wheel.
* Added `--test-quick`_.
* Use pymupdf_layout and pymupdf4llm's README.md when creating empty pymupdf_layout and pymupdf4llm wheels.


**2026-10-14 b**

* With `cibw`_, restrict python version when testing ``pymupdf`` to exclude 3.15
  (because onnxruntime not currently available).
* Added example command to install python3.15 on macos.


**2026-10-14**

* Removed support for legacy packages: ``smartoffice``, ``smartoffice_neo``, ``pdf_feature_inspector`` ``presidio``.
* Changed default git remotes for ``mupdf``, ``pymupdf_layout`` and ``pymupdf4llm`` to use ``https://`` instead of ``git@``.
  This allows use from non-privileged PyMuPDF test_quick.yml, e.g. in PRs.
* Added experimental pymupdf_mid package containing 4llm code but not layout code.
* Added `--release-8`_.
* Increased maximum python version to 3.15 (which has recently been released).


**2026-10-08**

* Added `--bt`_, to simultaneously change build and test lists.
* Fixed `-b`_ and `-t`_, where build and test lists could become unsorted.
* Don't include sha in local checkout name with `--git-local-detailed`_.
* Release builds:

  * Use `--bt`_ instead of just `-b`_, so correct tests are run.
  * Build ``pymupdf_lite`` wheels if layout/4llm are not supported, e.g. on Pyodide.
  * Added `--release-8`_ for macos-intel pymupdf-lite (onnxruntime not available).
  * Aavoid github/windows/pymupdf-office problems with long file paths.
* Increment minimum python version to 3.11, as 3.10 is end of life.
* Removed ``--v1``, we don't currently attempt to be able to build old releases.
* Support v2.0 ``pymupdf`` and ``pymupdf-lite`` packages.
* Updated default github macos machine to macos-15, as macos-14 is being retired.
* Use existing venv if we are already in one.


**2026-09-28 b**

* Possible fix for test_multiple python3.14t build+test.


**2026-09-28**

* Updated to use new version 2.0 package names and dependencies etc.

* Changes to usage:

  * Added `--pytest-wrap-gdb-args`_.
  * Added support for ``--<package> @``; this uses location specified by ``<PACKAGE> <location>`` (e.g. in `~/.aptest`_). See `upper-case-package names`_.
  * Added `--v1`_ to allow limited support for pre-2.0 packages.
  * Improved `--remote-github-yml`_ to allow specification of package.
  * Improved `--wheelhouse`_ to convert ``@`` to the wheelhouse specified by `--wheelhouse-release`_.
  * Main Pymupdf package is now called ``pymupdf_core``; see `--pymupdf_core`_, `-p`_.
  * Package alias `-p`_ now means the ``pymupdf_core`` package, not the (now empty) ``pymupdf`` package.
  * Package ``pymupdf`` is now an empty package that depends on ``pymupdf_core`` and ``pymupdf4llm``; see `--pymupdf`_ and `--pall`_.
  * Removed ``--use-release-args`` (this was always for internal use only).

* Other:

  * Added generic support for packages that are in subdirectories of a Git repository; used for existing ``pdf4llm`` and new ``pymupdf_core``.
  * Added support for new package ``pymupdf_core`` - see `--pymupdf_core`_, `-p`_.
  * Fixed `cibw`_'s handling of pure packages with dependencies.
  * Fixed `cibw`_ with mutually-dependent packages such as ``pymupdf-2.0`` and ``pymupdf4llm-2.0``; we now run ``cibuildwheel`` twice, the first time without running tests.
  * Fixed handling of circular dependencies when building packages.
  * Fixed handling of wheel names with common prefix.
  * Improved error diagnostics when getting git information.
  * Improved internal tests - those that run ``aptest.py`` now ignore `~/.aptest`_.


**2026-09-04**

* Fix of `cibw`_ - don't test pure python packages that are excluded by `-t`_.
* Don't enter venv if ``AUTOVENV_DOIT=0``.
* Minor updates to docs for legacy `--pro`_ builds.


**2026-09-01**

* Avoid mixed ``/`` and ``\`` in paths.
* Only show git diff if we are verbose.


**2026-08-31**

* Fixed `--release-*`_ to use `--office`_.
* Changed general documentation to talk about ``pymupdf_office`` instead of ``pymupdfpro``.
* Added documentation for new ``pymupdf_office`` package - see `--pymupdf_office`_, `--office`_.


**2026-08-30**

* Update git workflows to use ``--office``.

**2026-08-28**

* Added autovenv tests.
* Added package ``pymupdf_office`` (with alias ``office``) for renamed pymupdfpro package.
* Added control over whether we enter a venv with environment variable ``APTEST_VENV``,
  see ``Use of Python venv virtual environments``.
* Fixed `--run`_'s handling of empty package name.
* Don't show output of ``git diff`` on Windows because can have spurious output from newline diffs.
* Various improvements to autovenv.


**2026-08-26**

* Added Github tests with pre-release tools.
  Currently this means pymupdf with python-3.14t, python-3.15, python-3.15t.


**2026-08-25**

* Added `Building pymupdf_office libraries for .net`_.
* Allow `--mupdf`_ without `--pymupdf`_ if `run`_ is specified.
* Fix windows failure if venv path contains `/`.
* Improved autovenv.py.
* Added daily Github free-threading test.


**2026-08-06**

* Improved generation of machine-readable information.

  * Always create file ``aptest-wheelhouse/results.json``,
    containing information about package checkouts.
  * If `--pytest-junit-xml`_ is specified, the `cibw`_ and `test`_ commands
    add pytest information.
* In `Release procedure`_, removed specific instructions for Pyodide wheels.
  They are now uploaded to pypi.org along with the other wheels.
* Don't allow `--git-local-detailed`_ with `--release-*`_,
  because the resulting long directory path can break ``PyMuPDF:docs/samples/code-printer.py``.
* Fixed `--check-pushed`_ and `--check-unchanged`_ with ``-r @github``.
  We now check before commit+push to remote branch.


**2026-07-24**

* `--run`_: also accept package aliases.
* Added support for package ``parse_bench`` - see `--parse_bench`_ and `Running parse_bench`_.


**2026-07-20**

* Added `--release-7`_, builds pymupdf wheel for windows-arm64.
* Deliberately fail if ``mupdf`` specified without ``pymupdf``, because this
  will not use ``mupdf``.
* Reduce startup delay when installing packages.
* Reinstated setting of ``PYMUPDF_SETUP_VERSION``,
  so that packages build with the specified ``pymupdf``.


**2026-07-16**

* Minor improvements to `--atexit-speak`_.
* Added `--git-modify`_. Allows modifications of local checkouts of packages specified with ``git:``.
* Fixed quoting bug on some Windows systems when creating venv,
  for example when pip installing ``setuptools<81``.


**2026-07-15**

* Added `--atexit-speak`_ option.
* Added Github pre-push test.
* Fix minor test failures on Windows.


**2026-07-14**

* `--remote-sync`_: new, copies files/directories to remote.
* `test`_: also generate ``<wheelhouse>/results.json``,
* `run`_: generate ``aptest-run-results.json`` file
  containing information from ``pytest --junit-xml``
  and information about packages etc.
* `--run`_: allow specification of package-independent commands.
* `--pytest-wrap`_: also support use of the ``pyinstrument`` profiler.
* Update default ``pymupdf_layout`` remote to new ``git@github.com:ArtifexSoftware/pymupdf_layout.git``.
* Add Github test of ``pymupdf`` on windows-arm64.
* `--test-gnn-det`_:

  * Allow any script path to be specified
    instead of having a hard-coded list of allowed scripts.
  * Document how to add miscellaneous args.


**2026-07-02**

* Allow upload from non-release wheelhouse.
* Allow use of lower-case ``--mupdf`` in release builds.
* Fixed potential exception when sorting keys on Github.


**2026-06-30**

* Added support for ``+=`` when setting an environment variable with `-e`_.
* Fix `upload`_ to use `--wheelhouse-release`_ directory.
* The `upload`_ command now also uploads Pyodide wheels to pypi.org.
* Fix import error if `test-gnn`_ runs ``pymupdf_layout:eval/eval_pymupdf_layout.py``.
* Added `--gnn-doclaynet-dir`_, sets the DocLayNet directory.


**2026-06-24**

* In ``.github/workflows/test_release.yml``,
  temporarily use mupdf-1.28.x until there is a mupdf 1.28.0 tag.
* Fixed key handling for pymupdfpro and marina.


**2026-06-22**

* Fixed ``.github/workflows/test_release.yml``.


**2026-06-19**

* Added AGPL-3.0-only license - see `License`_.
* Updated Github workflow to test mupdf-1.28.x branch.


**2026-06-18**

* Added section on creating/using development wheels, `Making internal development releases`_.
* Don't delete wheelhouse if it contains a file called ``_aptest_wheelhouse_preserve``.
* Improved use of ``piprepo`` to create pypi-style database in wheelhouse:

  * Remove all wheels that are unknown to Aptest.
  * Recreate pypi-style database before uploading with `draft`_.
  * Recreate pypi-style database before exiting.
* Minor improvements to output from autoenv on startup.
* Modify ``.github/workflows/test_multiple.yml`` to match pymupdfpro now defaulting to marina.
* Show current directory on startup.
* With `upload`_, also upload pyodide wheels to pypi, which now accepts them.


**2026-06-15**

* Simplified where we put wheels:

  * Removed ``--wheelhouse-union``.
  * Removed ``--wheelhouse-union-release``.
  * Added `--wheelhouse-release`_.
  * When building on Github, download wheels into our wheelhouse.

* Various fixes to `--release-*`_.
* Improved display of args - show ``~.aptest``, ``APTEST_options`` and command line separately.


**2026-06-14**

* Further fix of ``.github/workflows/test_multiple.yml`` artifact names.


**2026-06-12**

* Write command line to log output on startup.
* In ``.github/workflows/test_multiple.yml``, fix creation of artifacts containing wheels.


**2026-06-10**

* Fix Windows builds with `cibw`_ by disabling wheel repair with
  ``CIBW_REPAIR_WHEEL_COMMAND_WINDOWS=''``.
  
  (This is because ``cibuildwheel`` has started to use ``delvewheel``,
  which apparently cannot find our ``mupdfcpp64.dll``.)


**2026-06-01**

* Added `--build-pip-no-clean`_, to preserve ``pip wheel`` build directory.
* Fixed detection of free-thread python.
* Show Aptest git info on startup.
* Change whether we clean wheelhouse; see `--clean-wheelhouse`_.
* Don't run pytest with ``--junit-xml`` by default; see `--pytest-junit-xml`_.
* Added `--git-local-detailed`_.


**2026-05-14**

* Improved handling of EOF on command line.


**2026-05-10**

* Updated test_multiple, we currently need to patch marina.


**2026-05-07**

* Fix `--pytest-wrap`_.


**2026-05-03**

* More concise command-line diagnostics if `~/.aptest`_ or `$APTEST_options`_
  are used.
* If we fail to create softlink to venv, output warning instead of failing.


**2026-04-31**

* Fix bug if python executable path has spaces, e.g. on Windows.
* Fix incorrect warnings about directories not being a git checkout, e.g. with case changes on Windows or trailing slash.


**2026-04-30**

* Improved `How to run Aptest`_, and added pipx examples.
* Improved pro/marina builds with `cibw`_.


**2026-04-27**

* Improved `Release procedure`_.
* Improved description of how to install aptest with pip; see `How to run Aptest`_.
* Avoid unnecessary backtraces after some command line errors.


**2026-04-23**

* Improved diagnostics/backtraces on errors.
* Added `--pytest-timeout`_ and `--pytest-timeout-method`_.
* Fix git errors in manylinux docker with `cibw`_ by setting ``safe.directory``.
* Set correct ssh/git key if building ``pymupdfpro`` with ``smartoffice-marina``.
* Special-case ``CIBW_BUILD=all``; see `cibw`_.
* Default to deleting wheelhouse if `build`_ or `cibw`_ commands are specified;
  see `--clean-wheelhouse`_.
* Control of venv with `-v`_ is currently unsupported.


**2026-04-18**

* Fixed building of pipcl.
* Fixed handling of PIP_EXTRA_INDEX_URL on manylinux.
* Avoid spurious differences between line endings in wheels when building on Windows.


**2026-04-16**

* Added `--git-remote-modify`_.
* Added `--wheelhouse`_.
* Fix `--cibw-pyodide-version`_.
* Add support on Unix for building/installing as a Python package, providing console command ``aptest``.
  
  * Can still be used directly from a checkout.
* Uses `pipcl package from pypi.org <https://pypi.org/project/pipcl/>`_
  (have removed local pipcl.py and wdev.py).


**2026-04-09**

* When a package location is specified with ``git:...``,
  allow ``<remote>`` to be a local checkout. See `-i`_.


**2026-04-02**

* Fixed bug in release builds.
* Document that the `cibw`_ command requires that package versions are compatible.
* Added `--clean-wheelhouse`_.


**2026-04-02**

* Fix build of ``pymupdfpro`` on Github.


**2026-04-01**

* Fixed scheduled Github tests - use Aptest repository secrets for Github/Gitlab keys.
  See `Default keys when running on Github`_.


**2026-03-31**

* Added control of git depth; see `--git-depth`_.
* Improve internal specification of packages - use explicit git remote.
* With `cibw`_, improve handling of old versions of pymupdf.
* Improved key handling, removing hard-coded key file paths in favour of new option `--key`_.
* Added support for (pseudo) package ``smartoffice-marina`` with pymupdfpro.
* Added pymupdf4llm to scheduled Github tests in ``.github/workflows/test_multiple.yml``.
* Ignore `-r @github`_ if already running on Github.
* Fixed `-r @github`_ forgetting about newly added files.
* Removed ``--4llm-unified`` as we decided not to unify ``pymupdf4llm`` and ``pymupdf_layout``.
* Make ``--tee-auto=0`` cancel an existing tee.

**2026-03-20**

* Fix use of `--smartoffice`_ with `cibw`_.


**2026-03-19**

* Fix handling of ``pdf4llm`` wheels when making releases.

  (Like ``pymupdf4llm`` wheels, these are pure python but differ if created on
  Windows due to carriage return characters.)

* Minor improvements to diagnostics.


**2026-03-18**

* Added ``pymupdf4llm`` and ``pdf4llm`` to `Release procedure`_.
* With `cibw`_, don't build/test ``pymupdf4llm`` and ``pdf4llm`` on macos/intel/python-3.14,
  because ``onnxruntime`` not available.
* Added `--check-pushed`_.


**2026-03-17**

* Added ``pymupdf4llm`` and ``pdf4llm`` to ``.github/workflows/test_release.yml``.
* Add handling of `--check-unchanged`_ when running on Github.
* Don't install extra packages when testing ``pymupdf4llm`` - is now unnecessary.


**2026-03-16**

* Added support for pdf4llm.
* Add pdf4llm to release.


**2026-03-12**

* Use Github's native linux-arm runner instead of CIBW_ARCHS_LINUX=aarch64 and emulation.
* Run pytest in 4llm's top-level tests/ directory, not test/pymupdf4llm/llama_index/.
* Create pretty-printed version of pytest's pytest-junit.xml.


**2026-03-10**

* Don't overwrite ``--tee`` output when doing bash command completion.
* Cope with windows pure python ``pymupdf4llm`` wheels differing because of DOS line endings.
* Improved release procedure.
  
  * Build all wheels/sdists in local directory using multiple invocations of Aptest.
  * Upload everything to https://pypi.org in one operation.
  
* New option `--check-unchanged`_.
* New option `--draft-location`_.
* New option `--log-prefix`_.
* New option ``--wheelhouse-union``.
* New option ``--wheelhouse-union-release``.
* New command `draft`_.
* New command `upload`_.


**2026-03-05**

* Disabled backtraces in args diagnostics, unless `--devel`_ is specified.
* Fixed build ordering of ``pymupdf_4llm`` because it now requires ``pymupdf_layout``.


**2026-03-04**

* Avoid problems on Github caused by pytest searching for a pytest.ini file.
* With `cibw`_, avoid extra prerequisite wheels for pure-python packages in aptest-wheelhouse.

**2026-03-04**

* Removed aliases ``-l``, ``-s``, ``-P``.
* Internal fix to not use ``|head -n 1`` with ``git log -1``.
* Added `--neoso`_ alias for `--smartoffice-neo`_.

**2026-03-04**

* Avoid git delays on Windows - use ``git log -1`` instead of ``git show``.
* Added ``smartoffice-neo`` package, an alternative to ``smartoffice``.
  See `--smartoffice-neo`_.

**2026-03-04**

* Renamed ``--swig`` and ``--swig-quick`` to `--set-swig`_ and `--set-swig-quick`_.
* Added support for package ``swig``.
* Changes to `test-gnn`_.
* ``--4llm-unified`` now expects layout to be in 4llm
  (previously 4llm was moved into layout).
* Fixed handling of ``pymupdf4llm``.
* Also build sdists for ``pymupdf4llm`` and ``pdf2docx`` (as well as ``pymupdf``).
* Added pymupdf4llm to `--release-1`_.
* Allow trailing `/` in local package checkout paths.
* Run ``git`` with ``-no-pager`` to attempt to avoid long delays on Windows.


**2026-02-26**

* Fixed build of ``pymupdf-cp314t`` wheel in  `--release-6`_ command.
* Use stylesheet in `docs`_ command when producing `<README.rst.html>`__.


**2026-02-25**

* With `cibw`_ command, support `--pytest-path`_ (was previously ignored).
* Fix `--python`_.
* Generate junit ``.xml`` file when running pytest.
* Fix `--clean-setup`_ with pymupdf's mupdf.
* Avoid duplicate ``aptest-out-*`` files when re-running ourselves in venv or on remote machine.
* Add support for ``pip:...`` to ``--swig``.
* Added `--release-6`_ for python-3.14t (free threading) wheel.
* Added `docs`_ command.


**2026-02-18**

* New command line parser.

  * Accepts ``--foo=bar`` as well as ``--foo bar``.
  * Special case for Bool args:
  
    * Bools are now specified as ``--foo`` or  ``--foo=<value>``.
    * Previous ``--foo <value>`` must be changed to ``--foo`` or ``--foo=<value>``,
      for example in `~/.aptest`_ and `$APTEST_options`_.
  * See `Option values`_.
* Ignore `~/.aptest`_ if ``APTEST_DOT_APTEST=0``.
* Added new command `windows-show-vs-instances`_.
* Allow control over what Github runners are used with ``-r @github`` - see new option `--remote-github-runners`_.

**2026-02-12**

* Added ``--token-github-path``.
* Added ``--token-pypi-path``.
* Fixed ``-r @github`` on Windows.

**2026-02-11**

* Fixed `-u`_ upload.
* Fixed checking of `--release-*`_ options.
* Fixed bug in `run`_ command.

**2026-02-10**

* Improved output after downloading from Github.
* Added `--cibw-ignore-test-failures`_.
* Renamed ``--log-tee`` to `--tee-auto`_.
* Added `--tee-path`_.
* Added `--atexit`_.
* Added support for ``pdf2docx`` - see `--pdf2docx`_.


**2026-02-09**

* Changed `-V <-VV_>`__ to take the verbose level (0 or 1) instead of incrementing it.
* Changed default verbose level to 1.
* Show git sha and diff of Aptest itself on startup if verbose.
* `cibw`_: don't attempt to build/test layout on macos-intel-python3.14
  because onnxruntime not available.
* Fixed ``.github/workflows/test_multiple.yml`` failures.
* Improved error diagnostics.
* Improved clean options.


**2026-02-05**

* Added `--atexit`_
* Fix `--smartoffice`_ to use ``thirdparty-so-key``.
* Optionally copy output to date-stamped file. See ``--log-tee``.
* Improved sorting of options in ``README.rst``.
* Improved handling of ``-p pip:`` - we now set ``PYMUPDF_SETUP_VERSION`` so other
  packages will match correctly.
* Fix ``--smartoffice git:`` on Github - use ``PYMUPDFPRO_SETUP_SOT_KEY`` if set.
* Added test of pymupdfpro with latest smartoffice to Github tests.
* Fix `-b`_ and `-t`_ to do nothing if given empty string value.
* In ``~/.aptest``, ignore lines starting with ``#``.


**2026-01-31**

* Update tests to use mupdf 1.27.x branch.
* Added experimental support for unified 4llm+layout package; see ``--4llm-unified``.


**2026-01-30**

* Allow testing of Aptest itself.
* Added `--release-5`_ for building pyodide pymupdf wheel.
* Avoid remaining potential for ``build`` command to end up installing incorrect package versions.


**2026-01-15**

* Fix potentially incorrect package versions if ``pip:`` is used.
* Fix flake8 errors.
* Fix codespell errors.
* All docs are now in `<README.rst>`__.


.. raw:: html

    </details>
