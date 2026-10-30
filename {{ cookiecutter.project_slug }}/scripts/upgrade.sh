#!/bin/sh

set -eu

if [ $# -eq 0 ]; then
    echo "Usage: $0 <package1> [package2 ...]" >&2
    exit 1
fi

if ! pip_compile=$(command -v pip-compile); then
    echo "pip-compile not found, make sure it's available in venv or system" >&2
    exit 1
fi

upgrade_args=""
for pkg in "$@"; do
    upgrade_args="$upgrade_args -P $pkg"
done

"$pip_compile" --quiet $upgrade_args requirements.in
"$pip_compile" --quiet $upgrade_args --output-file requirements-dev.txt requirements-dev.in
"$pip_compile" --quiet $upgrade_args --output-file requirements-test.txt requirements-test.in

exit 0
