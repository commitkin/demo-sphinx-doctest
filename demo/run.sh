#!/bin/sh
# Run in a fresh container. Pass a wheel and optionally "fix".
set -eu
mkdir /inputs /work
cp -R /source/. /work/
cd /work
if [ "${2:-}" = fix ]; then
    git apply demo/fix.patch
fi
python -m venv /tmp/commitkin-venv
. /tmp/commitkin-venv/bin/activate
export PIP_DISABLE_PIP_VERSION_CHECK=1 CI=true
pip install -q --no-index --find-links=/deps --require-hashes -r requirements.txt
if [ "$1" != locked ]; then
    cp "$1" /inputs/change.whl
    pip install --no-index --no-deps --force-reinstall "$1"
fi
pip check
sha256sum requirements.txt tests/test_extensions/test_ext_doctest.py tests/roots/test-ext-doctest/*
pip list
python -m pytest -q --tb=short tests/test_extensions/test_ext_doctest.py::test_highlight_language_default
