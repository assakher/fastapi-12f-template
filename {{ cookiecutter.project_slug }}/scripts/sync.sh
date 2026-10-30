#!/bin/sh

set -eu

if ! pip_sync=$(command -v pip-sync); then
    echo "pip-sync not found, make sure it's available in venv" >&2
    exit 1
fi

req_main="requirements.txt"
req_dev="requirements-dev.txt"
req_test="requirements-test.txt"

for file in "$req_main" "$req_dev" "$req_test"; do
    if [ ! -f "$file" ]; then
        echo "Missing required file: $file" >&2
        exit 1
    fi
done

"$pip_sync" "$req_main" "$req_dev" "$req_test"

exit 0
