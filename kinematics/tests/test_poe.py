import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kinematics.episode1_model import fk
from kinematics.episode1_poe import (HOME_M, HOME_Q_DEG, SCREWS,
                                      exp_screw, fk_poe, fk_poe_delta)


class TestEpisode1PoE(unittest.TestCase):
    def test_home_pose(self):
        T = fk_poe(HOME_Q_DEG)
        np.testing.assert_allclose(T, HOME_M, atol=1e-12)

    def test_matches_dh_home(self):
        T = fk_poe([0, 90, 0, 0, 0, 0])
        np.testing.assert_allclose(T, fk(np.deg2rad([0, 90, 0, 0, 0, 0])),
                                   atol=1e-10)

    def test_matches_dh_on_random_poses(self):
        rng = np.random.default_rng(42)
        for _ in range(20):
            q = rng.uniform([-100, 20, -70, 0, -90, -100],
                            [100, 160, 70, 250, 90, 250])
            T_poe = fk_poe(q)
            T_dh = fk(np.deg2rad(q))
            np.testing.assert_allclose(T_poe, T_dh, atol=1e-8)

    def test_measured_poses(self):
        for q in ([0, 85, -5, 0, 0, 0],
                  [0, 90, -10, 0, 0, 0],
                  [0, 80.57, 0, 0, 0, 0]):
            np.testing.assert_allclose(fk_poe(q), fk(np.deg2rad(q)),
                                       atol=1e-8)

    def test_product_order_is_not_commutative(self):
        d = np.deg2rad([0, -5, -5, 0, 0, 0])
        a = fk_poe_delta(d)
        b = HOME_M.copy()
        for S, di in zip(SCREWS, d):
            b = exp_screw(S, di) @ b
        self.assertFalse(np.allclose(a, b, atol=1e-3))


if __name__ == "__main__":
    unittest.main()
