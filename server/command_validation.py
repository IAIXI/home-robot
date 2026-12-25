"""Hardware-independent safety validation for tracked robot commands.

This module does not drive motors. It validates the command contract before a
future serial/Wi-Fi/MCP adapter is allowed to send an action to firmware.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any, Mapping


class CommandError(ValueError):
    """Raised when a command violates the safe first-version limits."""


@dataclass(frozen=True)
class Limits:
    min_speed_pct: int = 5
    max_speed_pct: int = 30
    max_distance_cm: float = 100.0
    max_angle_deg: float = 180.0
    max_timeout_ms: int = 10_000


DEFAULT_LIMITS = Limits()
MOVEMENT_COMMANDS = {"move_forward", "move_backward", "turn_left", "turn_right"}
CONTROL_COMMANDS = {"stop", "get_state", "ping"}


def _number(args: Mapping[str, Any], name: str) -> float:
    value = args.get(name)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CommandError(f"{name} must be a number")
    try:
        result = float(value)
    except OverflowError as exc:
        raise CommandError(f"{name} is too large") from exc
    if not isfinite(result):
        raise CommandError(f"{name} must be finite")
    return result


def validate_command(
    command: str,
    args: Mapping[str, Any] | None = None,
    *,
    timeout_ms: int | None = None,
    limits: Limits = DEFAULT_LIMITS,
) -> dict[str, Any]:
    """Return a normalized command or raise CommandError.

    The returned dictionary is safe to hand to a transport adapter. It still
    does not execute anything.
    """
    if not isinstance(command, str):
        raise CommandError("command must be a string")
    if args is not None and not isinstance(args, Mapping):
        raise CommandError("args must be an object")
    args = dict(args or {})

    if command not in MOVEMENT_COMMANDS | CONTROL_COMMANDS:
        raise CommandError(f"unknown command: {command}")

    if timeout_ms is not None:
        if isinstance(timeout_ms, bool) or not isinstance(timeout_ms, int):
            raise CommandError("timeout_ms must be an integer")
        if timeout_ms <= 0 or timeout_ms > limits.max_timeout_ms:
            raise CommandError("timeout_ms is outside the safe range")

    if command in {"stop", "get_state", "ping"}:
        if args:
            raise CommandError(f"{command} does not accept arguments")
        return {"command": command, "args": {}, "timeout_ms": timeout_ms}

    if timeout_ms is None:
        raise CommandError("motion requires timeout_ms")
    speed = _number(args, "speed_pct")
    if not speed.is_integer():
        raise CommandError("speed_pct must be an integer")
    if speed < limits.min_speed_pct or speed > limits.max_speed_pct:
        raise CommandError("speed_pct is outside the safe range")

    if command.startswith("move_"):
        distance = _number(args, "distance_cm")
        if distance <= 0 or distance > limits.max_distance_cm:
            raise CommandError("distance_cm is outside the safe range")
        if set(args) != {"distance_cm", "speed_pct"}:
            raise CommandError("movement arguments are incomplete or unknown")
        normalized = {"distance_cm": distance, "speed_pct": int(speed)}
    else:
        angle = _number(args, "angle_deg")
        if angle <= 0 or angle > limits.max_angle_deg:
            raise CommandError("angle_deg is outside the safe range")
        if set(args) != {"angle_deg", "speed_pct"}:
            raise CommandError("turn arguments are incomplete or unknown")
        normalized = {"angle_deg": angle, "speed_pct": int(speed)}

    return {"command": command, "args": normalized, "timeout_ms": timeout_ms}
