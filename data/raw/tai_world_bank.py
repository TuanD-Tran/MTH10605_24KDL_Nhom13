import json
import time
from pathlib import Path

import requests

CHI_TIEU = {"SP.POP.TOTL": "dan_so", "NY.GDP.MKTP.CD": "gdp_usd"}
THU_MUC = Path("data/raw/world_bank")
THU_MUC.mkdir(parents=True, exist_ok=True)

for ma, ten in CHI_TIEU.items():
    trang = 1
    while True:
        tep = THU_MUC / f"{ten}_trang{trang:02d}.json"
        if tep.exists():
            noi_dung = json.loads(tep.read_text(encoding="utf-8"))
        else:
            r = requests.get(
                f"https://api.worldbank.org/v2/country/all/indicator/{ma}",
                params={
                    "format": "json",
                    "date": "2000:2025",
                    "per_page": 1000,
                    "page": trang,
                },
                timeout=60,
            )
            r.raise_for_status()
            noi_dung = r.json()
            tep.write_text(json.dumps(noi_dung, ensure_ascii=False), encoding="utf-8")
            time.sleep(0.5)
        so_trang = noi_dung[0]["pages"]
        print(ten, trang, "/", so_trang)
        if trang >= so_trang:
            break
        trang += 1
