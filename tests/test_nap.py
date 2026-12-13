"""Kiem thu giai doan nap."""

from pathlib import Path

import pandas as pd
import pytest

from src.ha_tang_sac_ev import nap_du_lieu
from src.ha_tang_sac_ev.lop_co_so import COT_XEP_CHONG, LoiThieuCot
from src.ha_tang_sac_ev.nap import NapEmber

DU_LIEU_MAU = Path(__file__).parent / "du_lieu_mau"


def test_nap_du_lieu_ba_nguon_dung_cot() -> None:
    bang = nap_du_lieu(DU_LIEU_MAU)
    assert list(bang.columns) == COT_XEP_CHONG
    assert set(bang["nguon"]) == {"ocm", "ember", "wb"}


def test_nap_du_lieu_khong_ghi_tep() -> None:
    truoc = sorted(p.name for p in DU_LIEU_MAU.rglob("*"))
    nap_du_lieu(DU_LIEU_MAU)
    sau = sorted(p.name for p in DU_LIEU_MAU.rglob("*"))
    assert truoc == sau


def test_nap_ember_nem_loi_thieu_cot(tmp_path: Path) -> None:
    thu_muc = tmp_path / "ember"
    thu_muc.mkdir()
    mau = next((DU_LIEU_MAU / "ember").glob("*.csv"))
    pd.read_csv(mau, dtype=str).drop(columns=["Year"]).to_csv(
        thu_muc / "mau.csv", index=False
    )
    with pytest.raises(LoiThieuCot) as loi:
        NapEmber(tmp_path).doc()
    assert loi.value.cot == "Year"
