#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -f "$tmp/interlock" "$tmp/pads.json" "$tmp/contacts.json" "$tmp/margins.json"; rmdir "$tmp"' EXIT
if [ "$(uname -s)" = Darwin ]; then
    sdk=$(xcrun --show-sdk-path)
    set -- -isysroot "$sdk" -isystem "$sdk/usr/include/c++/v1"
else
    set --
fi
"${CXX:-c++}" "$@" -std=c++17 -Wall -Wextra -Werror -pedantic firmware/chassis/test_interlock.cpp -o "$tmp/interlock"
"$tmp/interlock"
python3 -B -m unittest discover -s server -p 'test_*.py'
python3 -B hardware/ax-01/verify_interfaces.py
python3 -B hardware/ax-01/AX-C01/check_power.py
python3 -B hardware/ax-01/verify_a2.py
python3 -B hardware/ax-01/AX-C01/check_inputs_a2.py
python3 -B hardware/ax-01/verify_pads.py >"$tmp/pads.json"
cmp hardware/ax-01/pad-audit.json "$tmp/pads.json"
python3 -B mechanical/concept/orbit/round-8/sim/kinematics.py
python3 -B hardware/ax-01/pcb/contacts.py >"$tmp/contacts.json"
cmp hardware/ax-01/pcb/contacts.json "$tmp/contacts.json"
python3 -B mechanical/concept/orbit/round-8/sim/margins.py >"$tmp/margins.json"
cmp mechanical/concept/orbit/round-8/sim/margins.json "$tmp/margins.json"
echo 'PASS pad, contact and load estimates match recorded results'
