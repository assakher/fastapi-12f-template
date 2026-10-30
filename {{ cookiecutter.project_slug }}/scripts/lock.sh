#!/bin/sh

set -eu

if ! pip_compile=$(command -v pip-compile); then
    echo "pip-compile not found, make sure it's available in venv" >&2
    exit 1
fi

echo "Installing main deps"
"$pip_compile" --quiet requirements.in
echo "Installing dev deps" 
"$pip_compile" --quiet --output-file requirements-dev.txt requirements-dev.in
echo "Installing test deps"
"$pip_compile" --quiet --output-file requirements-test.txt requirements-test.in

exit 0
