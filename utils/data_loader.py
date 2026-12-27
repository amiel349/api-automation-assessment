import json
from pathlib import Path
from typing import Any

TEST_DATA_DIR = Path(__file__).parent.parent / "test_data"


def load_test_data(file_name: str) -> Any:
    return json.loads((TEST_DATA_DIR / file_name).read_text(encoding="utf-8"))
