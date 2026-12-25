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
            validate_command("move_forward", {"distance_cm": 10, "speed_pct": 80}, timeout_ms=1000)

    def test_rejects_long_command(self):
        with self.assertRaises(CommandError):
            validate_command("turn_left", {"angle_deg": 181, "speed_pct": 20}, timeout_ms=1000)

    def test_rejects_extra_arguments(self):
        with self.assertRaises(CommandError):
            validate_command(
                "move_backward",
                {"distance_cm": 10, "speed_pct": 20, "foo": 1}, timeout_ms=1000,
            )


    def test_finite(self):
        for value in (float("nan"), float("inf"), -float("inf"), 10**500, True, "5"):
            for key in ("distance_cm", "speed_pct"):
                with self.subTest(key=key, value=value), self.assertRaises(CommandError):
                    validate_command("move_forward", {"distance_cm": 1, "speed_pct": 10, key: value}, timeout_ms=50)

    def test_timeout_is_required_for_motion(self):
        for timeout in (None, True, 0, -1, 10001, 3.5):
            with self.assertRaises(CommandError):
                validate_command("turn_right", {"angle_deg": 90, "speed_pct": 20}, timeout_ms=timeout)

    def test_malformed_args(self):
        for args in ([], [("speed_pct", 10)], False, 0, "abc"):
            with self.assertRaises(CommandError):
                validate_command("ping", args)
        with self.assertRaises(CommandError):
            validate_command("turn_left", {"angle_deg": 90, "speed_pct": 10.8}, timeout_ms=1)

    def test_endpoints(self):
        for command in ("turn_left", "turn_right", "move_forward", "move_backward"):
            for speed, timeout in ((5, 1), (30, 10000)):
                args = {"angle_deg": 180} if command.startswith("turn") else {"distance_cm": 100}
                args["speed_pct"] = speed
                self.assertEqual(validate_command(command, args, timeout_ms=timeout)["args"], args)


if __name__ == "__main__":
    unittest.main()
