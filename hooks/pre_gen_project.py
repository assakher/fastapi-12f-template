from __future__ import annotations

import re
import sys

SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")


def main() -> None:
    slug = "{{ cookiecutter.project_slug }}"
    if not SLUG_RE.fullmatch(slug):
        sys.exit(
            "project_slug must be kebab-case: lowercase letters, digits and single dashes "
            f"between words (got {slug!r}). It is used as the Docker system user, "
            "pyproject name and log service-name."
        )


if __name__ == "__main__":
    main()