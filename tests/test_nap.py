"""Kiem thu cac lop va ham nap du lieu."""

import gzip
import json
from pathlib import Path

import pandas as pd
import pytest

from ha_tang_sac_ev import nap_du_lieu
from ha_tang_sac_ev.lop_co_so import COT_XEP_CHONG, LoiNapDuLieu, LoiThieuCot
from ha_tang_sac_ev.nap import BoNap, NapOCM, NapWorldBank

DU_LIEU_MAU = Path(__file__).parent / "du_lieu_mau"


def test_nap_du_lieu_hop_le() -> None:
    """Kiem tra nap_du_lieu doc va xep chong du ba nguon tu du_lieu_mau."""
    df = nap_du_lieu(DU_LIEU_MAU)

    assert isinstance(df, pd.DataFrame)
    assert list(df.columns) == COT_XEP_CHONG
    assert set(df["nguon"].unique()) == {"ocm", "ember", "wb"}
    assert len(df) == 129


def test_nap_du_lieu_thu_muc_rong(tmp_path: Path) -> None:
    """Ca bien: nem LoiNapDuLieu khi thu muc nguon khong ton tai tep."""
    with pytest.raises(LoiNapDuLieu):
        nap_du_lieu(tmp_path)


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien: nem LoiThieuCot khi tep Ember thieu cot bat buoc."""
    (tmp_path / "ocm").mkdir()
    (tmp_path / "ember").mkdir()
    (tmp_path / "worldbank").mkdir()

    with gzip.open(tmp_path / "ocm" / "poi.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(json.dumps({"iso2": "VN", "poi": {"ID": 1}}) + "\n")

    (tmp_path / "ember" / "sai.csv").write_text(
        "ISO 3 code,Year,Area type,Electricity source,Share of generation (%)\n"
        "VNM,2022,Country or economy,Renewables,45.0\n",
        encoding="utf-8",
    )

    with pytest.raises(LoiThieuCot):
        nap_du_lieu(tmp_path)


def test_nap_du_lieu_ocm_thieu_khoa_iso2(tmp_path: Path) -> None:
    """Ca bien: nem LoiThieuCot khi ban ghi OCM thieu khoa iso2."""
    (tmp_path / "ocm").mkdir()
    with gzip.open(tmp_path / "ocm" / "poi.jsonl.gz", "wt", encoding="utf-8") as f:
        f.write(json.dumps({"poi": {"ID": 1}}) + "\n")

    with pytest.raises(LoiThieuCot):
        NapOCM(tmp_path).doc()


def test_nap_du_lieu_json_hong(tmp_path: Path) -> None:
    """Ca bien: nem LoiNapDuLieu khi tep World Bank bi hong JSON."""
    (tmp_path / "worldbank").mkdir()
    (tmp_path / "worldbank" / "wb_trang1.json").write_text(
        "{hong_json", encoding="utf-8"
    )

    with pytest.raises(LoiNapDuLieu):
        NapWorldBank(tmp_path).doc()


def test_bo_nap_giao_dien_dac_biet() -> None:
    """Kiem tra __len__ va __iter__ cua BoNap."""
    bo = BoNap.mac_dinh(DU_LIEU_MAU)
    assert len(bo) == 3
    ten_nguon = [n.ten_nguon for n in bo]
    assert ten_nguon == ["ocm", "ember", "wb"]
