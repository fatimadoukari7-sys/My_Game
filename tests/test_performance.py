import unittest
from unittest.mock import patch

from game.model.performance import measure_performance


class PerformanceMeasurementTests(unittest.TestCase):
    def test_records_aggregated_timings_and_preserves_return_values(self):
        @measure_performance("test.operation", report_every=2)
        def operation(value):
            return value * 2

        with patch("game.model.performance.PERFORMANCE_LOGGER.info") as log:
            self.assertEqual(operation(3), 6)
            log.assert_not_called()

            self.assertEqual(operation(4), 8)

        log.assert_called_once()
        self.assertEqual(log.call_args.args[1], "test.operation")
        self.assertEqual(log.call_args.args[2], 2)

    def test_logs_duration_without_swallowing_operation_errors(self):
        @measure_performance("test.failure")
        def operation():
            raise RuntimeError("expected failure")

        with patch("game.model.performance.PERFORMANCE_LOGGER.info") as log:
            with self.assertRaisesRegex(RuntimeError, "expected failure"):
                operation()

        log.assert_called_once()

    def test_rejects_nonpositive_reporting_interval(self):
        with self.assertRaises(ValueError):
            measure_performance("test.operation", report_every=0)


if __name__ == "__main__":
    unittest.main()
