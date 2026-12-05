"""Regression tests for two routing failures you found in the recordings.

Write at least two methods whose names start with test_regression_. Each one rebuilds one failing
case (an intake record and the proposal the model made) and checks that your code now handles it
with no store lookup.
"""

import unittest


class RoutingRegressions(unittest.TestCase):
    def test_regression_first_failure(self):
        # TODO: rebuild the first routing failure
        self.skipTest("not written yet")

    def test_regression_second_failure(self):
        # TODO: rebuild the second routing failure
        self.skipTest("not written yet")


if __name__ == "__main__":
    unittest.main()
