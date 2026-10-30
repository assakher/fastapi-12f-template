from __future__ import annotations

from pathlib import Path

project_dir = Path.cwd()


def main() -> None:
    if not {{ cookiecutter.include_db }}:
        # No DB requested: drop the alembic.ini orphan (it exists only as a seed
        # for services that need migrations from day one).
        (project_dir / "alembic.ini").unlink(missing_ok=True)
        (project_dir / "app" / "repos" / "base_pg.py").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
