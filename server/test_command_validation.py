import unittest

from command_validation import CommandError, validate_command


class CommandValidationTests(unittest.TestCase):
    def test_forward_is_normalized(self):
        result = validate_command(
            "move_forward",
            {"distance_cm": 30, "speed_pct": 25},
            timeout_ms=5000,
        )
        self.assertEqual(result["args"]["distance_cm"], 30.0)
        self.assertEqual(result["args"]["speed_pct"], 25)

    def test_stop_has_no_arguments(self):
        self.assertEqual(validate_command("stop")["command"], "stop")

    def test_rejects_unknown_command(self):
        with self.assertRaises(CommandError):
            validate_command("fly", {})

    def test_rejects_fast_command(self):
        with self.assertRaises(CommandError):
            validate_command("move_forward", {"distance_cm": 10, "speed_pct": 80})

    def test_rejects_long_command(self):
        with self.assertRaises(CommandError):
            validate_command("turn_left", {"angle_deg": 181, "speed_pct": 20})

    def test_rejects_extra_arguments(self):
        with self.assertRaises(CommandError):
            validate_command(
                "move_backward",
                {"distance_cm": 10, "speed_pct": 20, "foo": 1},
            )


if __name__ == "__main__":
    unittest.main()
