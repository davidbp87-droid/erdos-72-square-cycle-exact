#!/bin/sh
set -e
cd "$(dirname "$0")"
nice -n 10 python3 code/compute_ex.py 9
nice -n 10 python3 code/lower_bounds.py
nice -n 10 python3 code/verify_ex.py
