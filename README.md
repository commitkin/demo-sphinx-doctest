# Sphinx native doctest highlighting

[Commitkin](https://www.commitkin.com) runs one existing Sphinx test against the [Docutils demo](https://github.com/commitkin/demo-docutils). This independent replay covers prerelease compatibility CI described in [Sphinx issue 14680](https://github.com/sphinx-doc/sphinx/issues/14680). It makes no claim about end users or stable releases. The separate table-width changes are outside this test.

## Historical inputs

* The producer's main and native-doctest trees are the complete `docutils/` subdirectories of [r10398](https://github.com/docutils/docutils/tree/f7b99cdf72ebd7fa2e2f6f0f9ba50c53edd7aeac/docutils) and [r10399](https://github.com/docutils/docutils/tree/fb0064c5f8b7fc84b75cfc28e50d034c0a7efadd/docutils). The parser changed from a doctest node to a literal block classified as code, pycon and doctest. The report used the next revision [r10400](https://github.com/docutils/docutils/commit/335c924f838ac9180231cf2164f301cc6f6b4ca1).
* This checkout has the entire [pre-fix Sphinx source](https://github.com/sphinx-doc/sphinx/tree/378a332a8fb7cc608d51c17e3732e57ef3ab0543/sphinx) and the unchanged test module, its support files, pytest configuration and test-ext-doctest fixture. The root conftest only records and verifies imports. Sphinx reports 9.1.1 from the development source. The [reported snapshot](https://github.com/sphinx-doc/sphinx/tree/e44a40eb2f810558ccd9da1425421270ccb81351) differs in one unrelated autodoc file under sphinx/. The test, fixture and uv.lock match.
* The separate control applies `git diff 378a332a8fb7 d19cbb5083c5 -- sphinx` from [the Sphinx fix](https://github.com/sphinx-doc/sphinx/commit/d19cbb5083c5f2f1588ee3a78a0cc3b2f03bbe01). This includes the upstream transform that defaults the language to pycon for the new doctest blocks. No test changes are applied. The sphinx/ Git tree changes from c00072aedd3f008a24c45dd2d1429f5cb8d8a872 to 5559fdcd1b1cf4acc25b23982880d03ee32aaaae.

## Reproduction

Run `python -m pytest -q --tb=short tests/test_extensions/test_ext_doctest.py::test_highlight_language_default`. The dummy builder reads a real document and the test inspects the language of each literal block.

The workflow pins Linux amd64 CPython 3.13.13 on Debian Bookworm. This matches the reported interpreter version but uses a different system image. The focused requirements file contains the Linux runtime and pytest dependencies from the [upstream lock](https://github.com/sphinx-doc/sphinx/blob/378a332a8fb7cc608d51c17e3732e57ef3ab0543/uv.lock) plus flit-core 3.12.0 for the offline build. The default backend download now includes Flit 4, outside Docutils’ build range. Sphinx runs from source without installing its project metadata. Like the reporter's explicit override, installing the development wheel replaces locked Docutils 0.22.3 outside Sphinx’s declared >=0.21,<0.23 range. The module reports 1.0b1.dev and wheel metadata normalizes this to 1.0b1.dev0 on all three revisions.

With this checkout as the working directory and the selected demo producer tree in a sibling directory named demo-docutils, run the following in the workflow image. Mount this checkout read-only at /source and the producer read-only at /producer. Start a fresh container per attempt. The touch step normalizes file times for reproducible wheels.

```sh
pip download --only-binary=:all: --require-hashes -r /source/requirements.txt -d /deps
cp -R /producer /build
find /build -type f -exec touch -d @1788642527 {} +
pip wheel --no-index --find-links=/deps --no-deps -w /wheels /build
sh /source/demo/run.sh /wheels/docutils-*.whl
```

For the control append `fix` to the last command with the r10399 wheel. Use `sh /source/demo/run.sh locked` for the locked version. For the report repeat with the archived e44a40eb2f81 sphinx/ directory and r10400 producer. Local test containers ran offline with pre-downloaded wheels.
