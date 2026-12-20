import gzip
import json
from pathlib import Path

GOC = Path("../ocm-export/data")
DICH = Path("data/raw/ocm")
DICH.mkdir(parents=True, exist_ok=True)

so_dong = 0
so_tep_loi = 0

with gzip.open(DICH / "poi.jsonl.gz", "wt", encoding="utf-8") as f:
    for thu_muc in sorted(p for p in GOC.iterdir() if p.is_dir()):
        for tep in sorted(thu_muc.glob("*.json")):
            try:
                poi = json.loads(tep.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                so_tep_loi += 1
                continue
            f.write(
                json.dumps({"iso2": thu_muc.name, "poi": poi}, ensure_ascii=False)
                + "\n"
            )
            so_dong += 1

(DICH / "referencedata.json").write_bytes((GOC / "referencedata.json").read_bytes())
print("So dong:", so_dong, "| So tep loi:", so_tep_loi)
