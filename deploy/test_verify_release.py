import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("verify_release", Path(__file__).with_name("verify-release.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class VerifyReleaseTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.site = Path(self.temp.name)
        self.routes = {}
        for lang in module.LANGUAGES:
            prefix = f"/{lang}"
            xieqi = f"{prefix}/projects/xieqi.html"
            privacy = f"{prefix}/privacy/offline-apps.html"
            self.routes[f"{prefix}/projects/sanqi.html"] = {"kind": "redirect", "to": xieqi}
            for url in (xieqi, privacy):
                self.routes[url] = {"kind": "page"}
                path = self.site / url[1:]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("page")
        self.manifest = {"schema": 1, "routes": self.routes}

    def test_valid(self):
        module.verify(self.site, self.manifest)

    def test_placeholder(self):
        self.routes["/de/projects/xieqi.html"] = {"kind": "placeholder"}
        with self.assertRaises(ValueError):
            module.verify(self.site, self.manifest)

    def test_wrong_language_redirect(self):
        self.routes["/de/projects/sanqi.html"]["to"] = "/en/projects/xieqi.html"
        with self.assertRaises(ValueError):
            module.verify(self.site, self.manifest)

    def test_missing_file(self):
        (self.site / "de/projects/xieqi.html").unlink()
        with self.assertRaises(ValueError):
            module.verify(self.site, self.manifest)

    def test_symlink(self):
        (self.site / "unsafe").symlink_to(self.site / "de")
        with self.assertRaises(ValueError):
            module.verify(self.site, self.manifest)
