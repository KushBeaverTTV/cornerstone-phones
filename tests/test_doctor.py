"""cornerstone-bridge doctor, and the missing-dependency message a bridge gives.

    python3 -m unittest tests.test_doctor

The Python modules are replaced by stubs on PYTHONPATH, so the result does not
depend on what this machine has installed: "present" is an empty package,
"missing" is a package that raises ImportError on import.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIDGE = os.path.join(HERE, "bridges", "cornerstone-bridge")
SETUP = 4  # core.headset.SETUP


def stub_tree(root, present):
    """Write a dbus and gi package under root; they import cleanly or raise."""
    body = "" if present else 'raise ImportError("stub: not installed")\n'
    for package in ("dbus", "gi"):
        os.makedirs(os.path.join(root, package))
        with open(os.path.join(root, package, "__init__.py"), "w") as handle:
            handle.write(body)
    os.makedirs(os.path.join(root, "gi", "repository"))
    with open(os.path.join(root, "gi", "repository", "__init__.py"), "w") as handle:
        handle.write(body)
    with open(os.path.join(root, "gi", "repository", "GLib.py"), "w") as handle:
        handle.write(body)


class Doctor(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.present = os.path.join(self.work, "present")
        self.missing = os.path.join(self.work, "missing")
        os.makedirs(self.present)
        os.makedirs(self.missing)
        stub_tree(self.present, True)
        stub_tree(self.missing, False)

    def tearDown(self):
        shutil.rmtree(self.work, ignore_errors=True)

    def run_bridge(self, root, *args):
        env = dict(os.environ, PYTHONPATH=root, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, BRIDGE] + list(args), capture_output=True,
                              text=True, env=env, stdin=subprocess.DEVNULL, timeout=20)

    def test_doctor_reports_present_modules_ok(self):
        result = self.run_bridge(self.present, "doctor")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ok       dbus", result.stdout)
        self.assertIn("ok       gi.repository.GLib", result.stdout)
        self.assertNotIn("missing", result.stdout)

    def test_doctor_names_each_missing_module_and_its_package(self):
        result = self.run_bridge(self.missing, "doctor")
        self.assertEqual(result.returncode, SETUP, result.stdout + result.stderr)
        self.assertIn("missing  dbus (Arch package: python-dbus)", result.stdout)
        self.assertIn("missing  gi.repository.GLib (Arch package: python-gobject)", result.stdout)

    def test_bridge_reports_missing_dependency_before_the_device(self):
        # The device address is not paired here; the dependency message must win.
        result = self.run_bridge(self.missing, "moto", "00:11:22:33:44:55", "moto buds+")
        self.assertEqual(result.returncode, SETUP, result.stdout + result.stderr)
        self.assertIn("missing python dependency", result.stdout)
        self.assertIn("python-dbus", result.stdout)
        self.assertIn("cornerstone-bridge doctor", result.stdout)
        self.assertNotIn("paired", result.stdout)

    def test_usage_lists_doctor(self):
        result = self.run_bridge(self.present, "--help")
        self.assertIn("cornerstone-bridge doctor", result.stdout)


if __name__ == "__main__":
    unittest.main()
