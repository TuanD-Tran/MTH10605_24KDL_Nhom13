"""Kiem thu cac lop va ham phan tich so lieu."""

import numpy as np
import pandas as pd
import pytest

from ha_tang_sac_ev import tong_hop, tra_loi_cau_hoi
from ha_tang_sac_ev.lam_sach import COT_KET_QUA
from ha_tang_sac_ev.lop_co_so import LoiDuAn, LoiThieuCot
from ha_tang_sac_ev.phan_tich import (
    PhanTichCoCau,
    PhanTichPhanRa,
    PhanTichQuocGia,
    PhanTichTangTruong,
    spearman,
)


def _tao_bang_sach_mau() -> pd.DataFrame:
    """Tao bang sach gia lap da nam, da quoc gia de kiem thu phan tich."""
    cac_dong = [
        {
            "poi_id": 1,
            "iso3": "VNM",
            "nam_ghi_nhan": 2016,
            "nha_van_hanh": "VinFast",
            "phan_loai_sac": "AC",
            "cong_suat_kw": 22.0,
            "so_dau_sac": 40,
            "phat_thai_gco2_kwh": 450.0,
            "ti_trong_tai_tao_pct": 35.0,
            "ti_trong_than_pct": 40.0,
            "dan_so": 93000000.0,
            "gdp_usd": 250000000000.0,
            "gdp_dau_nguoi_usd": 2688.17,
            "la_asean": True,
        },
        {
            "poi_id": 2,
            "iso3": "VNM",
            "nam_ghi_nhan": 2023,
            "nha_van_hanh": "VinFast",
            "phan_loai_sac": "DC_sieu_nhanh",
            "cong_suat_kw": 150.0,
            "so_dau_sac": 80,
            "phat_thai_gco2_kwh": 410.0,
            "ti_trong_tai_tao_pct": 45.0,
            "ti_trong_than_pct": 30.0,
            "dan_so": 99000000.0,
            "gdp_usd": 430000000000.0,
            "gdp_dau_nguoi_usd": 4343.43,
            "la_asean": True,
        },
        {
            "poi_id": 3,
            "iso3": "THA",
            "nam_ghi_nhan": 2017,
            "nha_van_hanh": "EA Anywhere",
            "phan_loai_sac": "DC_nhanh",
            "cong_suat_kw": 60.0,
            "so_dau_sac": 60,
            "phat_thai_gco2_kwh": 500.0,
            "ti_trong_tai_tao_pct": 15.0,
            "ti_trong_than_pct": 20.0,
            "dan_so": 69000000.0,
            "gdp_usd": 450000000000.0,
            "gdp_dau_nguoi_usd": 6521.74,
            "la_asean": True,
        },
        {
            "poi_id": 4,
            "iso3": "NOR",
            "nam_ghi_nhan": 2024,
            "nha_van_hanh": "Tesla",
            "phan_loai_sac": "DC_sieu_nhanh",
            "cong_suat_kw": 250.0,
            "so_dau_sac": 150,
            "phat_thai_gco2_kwh": 25.0,
            "ti_trong_tai_tao_pct": 98.0,
            "ti_trong_than_pct": 0.0,
            "dan_so": 5500000.0,
            "gdp_usd": 500000000000.0,
            "gdp_dau_nguoi_usd": 90909.09,
            "la_asean": False,
        },
    ]
    return pd.DataFrame(cac_dong, columns=COT_KET_QUA)


def test_tong_hop_hop_le() -> None:
    """Kiem tra tong_hop tinh dung so diem, so dau sac, trung vi va ty le DC."""
    df = _tao_bang_sach_mau()
    kq = tong_hop(df, theo=["iso3"])

    assert len(kq) == 3
    vnm = kq[kq["iso3"] == "VNM"].iloc[0]
    assert vnm["so_diem_sac"] == 2
    assert vnm["so_dau_sac"] == 120
    assert vnm["cong_suat_trung_vi_kw"] == pytest.approx(86.0)
    assert vnm["ty_le_dau_noi_dc_pct"] == pytest.approx(50.0)


def test_tong_hop_bang_rong() -> None:
    """Ca bien: tong_hop tren bang rong tra ve bang rong dung cot."""
    df_rong = pd.DataFrame(columns=COT_KET_QUA)
    kq = tong_hop(df_rong, theo=["iso3"])

    assert kq.empty
    assert "iso3" in kq.columns
    assert "so_diem_sac" in kq.columns


def test_tong_hop_thieu_cot_bat_buoc() -> None:
    """Ca bien: nem LoiThieuCot khi cot nhom khong co trong df."""
    df = _tao_bang_sach_mau()
    with pytest.raises(LoiThieuCot):
        tong_hop(df, theo=["cot_khong_ton_tai"])


def test_tong_hop_theo_rong() -> None:
    """Ca bien: nem LoiDuAn khi danh sach cot nhom theo rong."""
    df = _tao_bang_sach_mau()
    with pytest.raises(LoiDuAn):
        tong_hop(df, theo=[])


def test_tra_loi_cau_hoi_hop_le() -> None:
    """Kiem tra tra_loi_cau_hoi tra ve du dien giai so va chuoi cho A1..C2."""
    df = _tao_bang_sach_mau()
    kq = tra_loi_cau_hoi(df)

    assert isinstance(kq, dict)
    assert len(kq) >= 10
    assert kq["so_diem_sac_asean"] == 3
    assert kq["so_dau_sac_asean"] == 180
    assert kq["phan_ra_giai_doan_dau"] == "2015-2019"
    assert kq["phan_ra_giai_doan_cuoi"] == "2021-2025"
    tong_thanh_phan = (
        kq["phan_ra_hieu_ung_co_cau_nuoc_gco2_kwh"]
        + kq["phan_ra_hieu_ung_luoi_tu_sach_gco2_kwh"]
        + kq["phan_ra_phan_du_gco2_kwh"]
    )
    assert kq["phan_ra_thay_doi_gco2_kwh"] == pytest.approx(tong_thanh_phan, abs=0.2)


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Ca bien: tra_loi_cau_hoi tren bang rong khong crash va tra ve gia tri mac dinh."""
    df_rong = pd.DataFrame(columns=COT_KET_QUA)
    kq = tra_loi_cau_hoi(df_rong)

    assert kq["so_nuoc_du_dieu_kien"] == 0
    assert kq["top5_dau_sac_moi_tho"] == "Khong co du lieu"


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu() -> None:
    """Ca bien: cot phat_thai_gco2_kwh toan NaN van tinh toan an toan."""
    df = _tao_bang_sach_mau()
    df["phat_thai_gco2_kwh"] = np.nan

    kq = tra_loi_cau_hoi(df)
    assert kq["phat_thai_gia_quyen_toan_cau_gco2_kwh"] == 0.0
    assert kq["huong_dich_chuyen_gia_quyen_toan_cau"] == "Khong co du lieu"


def test_phan_tich_lop_phu_tro() -> None:
    """Kiem tra CAGR, Spearman va tham so khoi tao khong hop le."""
    assert np.isnan(PhanTichTangTruong.cagr(0, 100, 5))
    assert PhanTichTangTruong.cagr(100, 121, 2) == pytest.approx(0.1)
    assert np.isnan(spearman(pd.Series([1, 2]), pd.Series([2, 3])))

    with pytest.raises(LoiDuAn):
        PhanTichQuocGia(2025, 2015, 1e6, 10)
    with pytest.raises(LoiDuAn):
        PhanTichCoCau("cot_sai")
    pr = PhanTichPhanRa(2015, 2025, 5)
    assert pr.giai_doan == ((2015, 2019), (2021, 2025))
