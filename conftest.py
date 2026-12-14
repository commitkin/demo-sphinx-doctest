"""Report provenance after the original Sphinx test has run."""
import hashlib
import json
import platform
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile


def pytest_sessionfinish(session):
    import docutils
    import docutils.parsers.rst.states as states
    import sphinx
    import sphinx.transforms as transforms

    root = Path(__file__).resolve().parent
    dist = distribution("docutils")
    print(platform.python_implementation(), platform.python_version(), platform.system(), platform.machine())
    print("Sphinx", sphinx.__version__, sphinx.__file__)
    print("Docutils", docutils.__version__, "distribution", dist.version, docutils.__file__)
    for module in (sphinx, transforms, docutils, states):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(root / "sphinx" if module in (sphinx, transforms) else Path(dist.locate_file("docutils")).resolve())
        print(hashlib.sha256(path.read_bytes()).hexdigest(), path)
    archive = Path("/inputs/change.whl")
    if archive.exists():
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        assert digest == json.loads(dist.read_text("direct_url.json"))["archive_info"]["hashes"]["sha256"]
        with ZipFile(archive) as wheel:
            assert wheel.read("docutils/parsers/rst/states.py") == Path(states.__file__).read_bytes()
        print("Loaded parser matches installed wheel SHA-256", digest)
