"""Tests of the release selection in daemon_image.py.

Run: python -m unittest discover -s scripts
"""

import unittest

from daemon_image import PREFIX, newest

TAGS = [
    "latest-lightnet",
    "master-latest-lightnet",
    "develop-latest-lightnet",
    "mesa-rc2-lightnet",
    "4.0.2-devnet",
    "4.0.2-lightnet",
    "4.0.4-devnet",
    "4.0.4-lightnet",
    "4.0.10-lightnet",
    "4.1.0-beta1-lightnet",
    "4.1.0-beta2-lightnet",
    "4.1.0-alpha3-lightnet",
    "5.0.0-beta1-devnet",
    "40.0.0-lightnet",
]


class Newest(unittest.TestCase):
    def test_major_takes_the_newest_stable_or_beta(self):
        self.assertEqual(newest("4", TAGS), "4.1.0-beta2")

    def test_numbers_are_compared_as_numbers(self):
        self.assertEqual(newest("4.0", TAGS), "4.0.10")

    def test_full_number_is_that_release(self):
        self.assertEqual(newest("4.0.4", TAGS), "4.0.4")

    def test_beta_is_older_than_its_stable_release(self):
        tags = TAGS + ["4.1.0-lightnet"]
        self.assertEqual(newest("4", tags), "4.1.0")
        self.assertEqual(newest("4.1.0", tags), "4.1.0")

    def test_full_number_without_stable_release_is_its_newest_beta(self):
        self.assertEqual(newest("4.1.0", TAGS), "4.1.0-beta2")

    def test_exact_beta(self):
        self.assertEqual(newest("4.1.0-beta1", TAGS), "4.1.0-beta1")

    def test_prefix_ends_at_a_number_boundary(self):
        self.assertEqual(newest("40", TAGS), "40.0.0")
        self.assertIsNone(newest("4.0.1", TAGS))

    def test_other_profiles_and_alphas_are_not_releases(self):
        self.assertIsNone(newest("5", TAGS))
        self.assertIsNone(newest("4.1.0-alpha3", TAGS))

    def test_no_release(self):
        self.assertIsNone(newest("3", TAGS))


class Prefix(unittest.TestCase):
    def test_valid(self):
        for prefix in ["4", "4.0", "4.0.4", "4.1.0-beta1"]:
            self.assertIsNotNone(PREFIX.fullmatch(prefix), prefix)

    def test_invalid(self):
        for prefix in ["", "v4", "4.", "latest", "4.0.4.1", "4.1.0-alpha1", "4 "]:
            self.assertIsNone(PREFIX.fullmatch(prefix), prefix)


if __name__ == "__main__":
    unittest.main()
