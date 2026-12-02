#!/bin/sh
set -eu
PROJECT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHONPATH="$PROJECT_DIR/src" exec python3 -m configlang.cli "$@"
