"""Kiem thu ham va lop ve bieu do."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ha_tang_sac_ev import ve_bieu_do
from ha_tang_sac_ev.lam_sach import COT_KET_QUA
from ha_tang_sac_ev.lop_co_so import LoiDuAn, LoiThieuCot


def _tao_bang_ve_mau() -> pd.DataFrame:
    """Tao bang sach gia lap du dieu kien ve tat ca cac bieu do."""
    dong = []
    cac_nuoc = [
        ("VNM", True, 98000000.0, 410000000000.0, 420.0),
        ("THA", True, 71000000.0, 515000000000.0, 480.0),
        ("SGP", True, 5900000.0, 501000000000.0, 380.0),
        ("NOR", False, 5500000.0, 500000000000.0, 25.0),
    ]
    pid = 1
    for nam in (2016, 2018, 2021, 2024):
        for iso3, asean, dan_so, gdp, phat_thai in cac_nuoc:
            for loai, kw in (
                ("AC", 22.0),
                ("DC_nhanh", 60.0),
                ("DC_sieu_nhanh", 150.0),
            ):
                dong.append(
                    {
                        "poi_id": pid,
                        "iso3": iso3,
                        "nam_ghi_nhan": nam,
                        "nha_van_hanh": f"NVH_{iso3}",
                        "phan_loai_sac": loai,
                        "cong_suat_kw": kw,
                        "so_dau_sac": 50,
                        "phat_thai_gco2_kwh": phat_thai,
                        "ti_trong_tai_tao_pct": 40.0,
                        "ti_trong_than_pct": 30.0,
                        "dan_so": dan_so,
                        "gdp_usd": gdp,
                        "gdp_dau_nguoi_usd": gdp / dan_so,
                        "la_asean": asean,
                    }
                )
                pid += 1
    return pd.DataFrame(dong, columns=COT_KET_QUA)


def test_ve_bieu_do_hop_le(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do xuat cac tep PNG hop le vao thu_muc_ra."""
    df = _tao_bang_ve_mau()
    ket_qua = ve_bieu_do(df, tmp_path)

    assert isinstance(ket_qua, list)
    assert len(ket_qua) >= 3
    for duong_dan in ket_qua:
        tep = Path(duong_dan)
        assert tep.exists()
        assert tep.suffix.lower() == ".png"
        assert tep.stat().st_size > 0
        assert tep.parent.resolve() == tmp_path.resolve()


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien: nem LoiThieuCot khi DataFrame dau vao thieu cot bat buoc."""
    df_thieu = pd.DataFrame({"iso3": ["VNM"], "nam_ghi_nhan": [2022]})
    with pytest.raises(LoiThieuCot):
        ve_bieu_do(df_thieu, tmp_path)


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: ve_bieu_do voi bang rong xu ly an toan (tra danh sach hoac LoiDuAn)."""
    df_rong = pd.DataFrame(columns=COT_KET_QUA)
    try:
        ket_qua = ve_bieu_do(df_rong, tmp_path)
    except LoiDuAn:
        return
    assert isinstance(ket_qua, list)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien: cot phat_thai_gco2_kwh toan NaN van xuat bieu do khong loi."""
    df = _tao_bang_ve_mau()
    df["phat_thai_gco2_kwh"] = np.nan

    ket_qua = ve_bieu_do(df, tmp_path)
    assert isinstance(ket_qua, list)
    assert all(Path(p).exists() for p in ket_qua)
