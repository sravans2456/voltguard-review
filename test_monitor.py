import json
import unittest
from monitor import review


def sample(seconds, speed, valve):
    return json.dumps(dict(seconds=seconds, pump_speed_rpm=speed, valve_position_pct=valve, pressure_bar=4))


class ReviewTests(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(list(review([sample(0, 1200, 9)])), [])

    def test_interlocks(self):
        self.assertEqual(list(review([sample(0, 1300, 1)]))[0]["issues"], ["INTLK-001", "INTLK-002"])

    def test_elapsed_time(self):
        records = [sample(0, 1200, 60), sample(2, 1800, 60), sample(3, 2200, 30)]
        self.assertEqual(list(review(records)), [{"line": 3, "issues": ["pump_ramp", "valve_slew"]}])

    def test_bad_data_breaks_continuity(self):
        records = [sample(0, 1200, 60), "bad", sample(1, 2000, 60)]
        self.assertEqual(list(review(records)), [{"line": 2, "issues": ["invalid_sample"]}])
