#!/bin/sh
# Renders the template (default answers) into a temp dir and runs the full check
# suite on the render: pytest, ruff check, ruff format --check, mypy.
# Also asserts the include_db=false default removes alembic.ini.
set -e

REPO_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

echo "==> rendering template into $TMP_DIR"
python3 -m venv "$TMP_DIR/venv"
"$TMP_DIR/venv/bin/pip" install -q --disable-pip-version-check cookiecutter pip-tools

cd "$REPO_DIR"
"$TMP_DIR/venv/bin/cookiecutter" --no-input --output-dir "$TMP_DIR" .

PROJECT="$TMP_DIR/fastapi-service"
cd "$PROJECT"

echo "==> no-db render must not contain alembic.ini"
test ! -f alembic.ini || { echo "FAIL: alembic.ini present in no-db render"; exit 1; }

echo "==> no unrendered cookiecutter tokens left in the render"
if grep -rIn "{{ cookiecutter" . --exclude-dir=.git; then
    echo "FAIL: unrendered tokens (binaryornot likely skipped a file)"
    exit 1
fi

echo "==> compiling dependencies (requirements.txt first: dev/test constrain against it)"
"$TMP_DIR/venv/bin/pip-compile" --quiet requirements.in
"$TMP_DIR/venv/bin/pip-compile" --quiet --output-file requirements-dev.txt requirements-dev.in
"$TMP_DIR/venv/bin/pip-compile" --quiet --output-file requirements-test.txt requirements-test.in
"$TMP_DIR/venv/bin/pip" install -q --disable-pip-version-check \
    -r requirements.txt -r requirements-dev.txt -r requirements-test.txt

echo "==> pytest"
"$TMP_DIR/venv/bin/python" -m pytest -q
echo "==> ruff check"
"$TMP_DIR/venv/bin/ruff" check app tests
echo "==> ruff format --check"
"$TMP_DIR/venv/bin/ruff" format --check app tests
echo "==> mypy"
"$TMP_DIR/venv/bin/mypy" app

echo "OK: template renders and passes all checks -> $PROJECT"