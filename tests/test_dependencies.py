"""Dependency metadata exposed to package installers."""

import unittest
from importlib.metadata import requires

from packaging.requirements import Requirement
from packaging.version import Version


def _engine_requirements() -> list[Requirement]:
    requirements = [Requirement(value) for value in requires("yamcps-extras") or []]
    return [value for value in requirements if value.name == "yamcps"]


class DependencyTests(unittest.TestCase):
    def test_standard_install_requests_engine_without_dev_tools(self):
        base = [value for value in _engine_requirements() if value.marker is None]
        self.assertEqual(len(base), 1)
        requirement = base[0]
        self.assertEqual(requirement.extras, set())
        self.assertIn(Version("0.6.0"), requirement.specifier)
        self.assertNotIn(Version("0.5.0"), requirement.specifier)
        self.assertNotIn(Version("0.7.0"), requirement.specifier)

    def test_dev_extra_requests_engine_dev_dependencies(self):
        dev = [
            value
            for value in _engine_requirements()
            if value.marker is not None and value.marker.evaluate({"extra": "dev"})
        ]
        self.assertEqual(len(dev), 1)
        requirement = dev[0]
        self.assertEqual(requirement.extras, {"dev"})
        self.assertIn(Version("0.6.0"), requirement.specifier)
        self.assertNotIn(Version("0.5.0"), requirement.specifier)
        self.assertNotIn(Version("0.7.0"), requirement.specifier)


if __name__ == "__main__":
    unittest.main()
