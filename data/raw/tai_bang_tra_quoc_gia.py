import json
from pathlib import Path

import requests

r = requests.get(
    "https://api.worldbank.org/v2/country",
    params={"format": "json", "per_page": 400},
    timeout=60,
)
r.raise_for_status()
Path("data/external").mkdir(parents=True, exist_ok=True)
Path("data/external/bang_tra_quoc_gia.json").write_text(
    json.dumps(r.json(), ensure_ascii=False), encoding="utf-8"
)
