import os
from pathlib import Path


def pytest_configure(config) -> None:
    """Keep pytest temporary directories strictly inside the repository's `local_data/temp/`."""
    repo_root = Path(__file__).resolve().parents[1]
    temp_dir = repo_root / "local_data" / "temp"
    pytest_basetemp = temp_dir / "pytest"
    pytest_basetemp.mkdir(parents=True, exist_ok=True)

    os.environ["TMP"] = str(temp_dir)
    os.environ["TEMP"] = str(temp_dir)

    if not getattr(config.option, "basetemp", None):
        config.option.basetemp = str(pytest_basetemp)
