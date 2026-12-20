"""Kiem thu cac lop va ham lam sach du lieu."""

from pathlib import Path

import pandas as pd
import pytest

from ha_tang_sac_ev import lam_sach, thong_ke_lam_sach
from ha_tang_sac_ev.lam_sach import (
    COT_KET_QUA,
    BoLamSach,
    ChuanHoaDanhMuc,
    ChuanHoaKieu,
    GhepBang,
    LoaiTrungLap,
    XuLyThieu,
)
from ha_tang_sac_ev.lop_co_so import COT_XEP_CHONG, LoiThieuCot

DU_LIEU_MAU = Path(__file__).parent / "du_lieu_mau"


def _tao_bang_xep_chong_mau() -> pd.DataFrame:
    """Tao DataFrame xep chong chuan COT_XEP_CHONG phuc vu kiem thu."""
    dong = [
        {
            "nguon": "ocm",
            "ma_quoc_gia": "VNM",
            "nam": pd.NA,
            "chi_tieu": pd.NA,
            "gia_tri": pd.NA,
            "poi_id": "101",
            "ngay_tao": "2022-05-10T08:00:00Z",
            "nha_van_hanh": "1",
            "loai_dong_dien": "10",
            "cong_suat_kw": "22.0",
            "so_dau_sac": "2",
        },
        {
            "nguon": "ocm",
            "ma_quoc_gia": "VNM",
            "nam": pd.NA,
            "chi_tieu": pd.NA,
            "gia_tri": pd.NA,
            "poi_id": "101",
            "ngay_tao": "2022-05-10T08:00:00Z",
            "nha_van_hanh": "1",
            "loai_dong_dien": "10",
            "cong_suat_kw": "22.0",
            "so_dau_sac": "2",
        },
        {
            "nguon": "ocm",
            "ma_quoc_gia": "THA",
            "nam": pd.NA,
            "chi_tieu": pd.NA,
            "gia_tri": pd.NA,
            "poi_id": "102",
            "ngay_tao": "2023-06-01T00:00:00Z",
            "nha_van_hanh": "2",
            "loai_dong_dien": "30",
            "cong_suat_kw": "khong_hop_le",
            "so_dau_sac": "0",
        },
        {
            "nguon": "ember",
            "ma_quoc_gia": "VNM",
            "nam": "2022",
            "chi_tieu": "phat_thai_gco2_kwh",
            "gia_tri": "420.5",
            "poi_id": pd.NA,
            "ngay_tao": pd.NA,
            "nha_van_hanh": pd.NA,
            "loai_dong_dien": pd.NA,
            "cong_suat_kw": pd.NA,
            "so_dau_sac": pd.NA,
        },
        {
            "nguon": "wb",
            "ma_quoc_gia": "VNM",
            "nam": "2022",
            "chi_tieu": "SP.POP.TOTL",
            "gia_tri": "98000000",
            "poi_id": pd.NA,
            "ngay_tao": pd.NA,
            "nha_van_hanh": pd.NA,
            "loai_dong_dien": pd.NA,
            "cong_suat_kw": pd.NA,
            "so_dau_sac": pd.NA,
        },
    ]
    return pd.DataFrame(dong, columns=COT_XEP_CHONG)


def test_lam_sach_hop_le_va_bat_bien_dau_vao() -> None:
    """Kiem tra lam_sach tra ve bang rong dung luoc do, khong sua df dau vao."""
    df_goc = _tao_bang_xep_chong_mau()
    ban_sao = df_goc.copy(deep=True)

    kq1 = lam_sach(df_goc)
    kq2 = lam_sach(df_goc)

    pd.testing.assert_frame_equal(df_goc, ban_sao)
    pd.testing.assert_frame_equal(kq1, kq2)
    assert list(kq1.columns) == COT_KET_QUA
    assert len(kq1) == 2
    assert bool(kq1["la_asean"].all())


def test_lam_sach_bang_rong() -> None:
    """Ca bien: lam_sach voi DataFrame rong tra ve bang rong dung COT_KET_QUA."""
    df_rong = pd.DataFrame(columns=COT_XEP_CHONG)
    kq = lam_sach(df_rong)

    assert kq.empty
    assert list(kq.columns) == COT_KET_QUA


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien: nem LoiThieuCot khi thieu cot trong COT_XEP_CHONG."""
    df_thieu = pd.DataFrame({"nguon": ["ocm"], "ma_quoc_gia": ["VNM"]})
    with pytest.raises(LoiThieuCot):
        lam_sach(df_thieu)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien: cot ngay_tao toan gia tri thieu khong gay loi, tra ve bang rong."""
    df = _tao_bang_xep_chong_mau()
    df["ngay_tao"] = pd.NA

    kq = lam_sach(df)
    assert kq.empty
    assert list(kq.columns) == COT_KET_QUA


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Ca bien: thong_ke_lam_sach tren bang rong tra ve 0 cho ca 4 khoa."""
    df_rong = pd.DataFrame(columns=COT_XEP_CHONG)
    sau_rong = pd.DataFrame(columns=COT_KET_QUA)

    tk = thong_ke_lam_sach(df_rong, sau_rong)
    assert tk == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_lam_sach_bat_bien_tinh_tay(tmp_path: Path) -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so lieu tinh tay."""
    import json

    tep_quoc_gia = tmp_path / "bang_tra_quoc_gia.json"
    tep_tham_chieu = tmp_path / "referencedata.json"
    tep_quoc_gia.write_text(
        json.dumps(
            [
                {"page": 1},
                [
                    {
                        "id": "VNM",
                        "iso2Code": "VN",
                        "region": {"value": "East Asia & Pacific"},
                    },
                    {
                        "id": "THA",
                        "iso2Code": "TH",
                        "region": {"value": "East Asia & Pacific"},
                    },
                ],
            ]
        ),
        encoding="utf-8",
    )
    tep_tham_chieu.write_text(
        json.dumps(
            {
                "Operators": [
                    {"ID": 1, "Title": "VinFast"},
                    {"ID": 2, "Title": "EA Anywhere"},
                ],
                "CurrentTypes": [
                    {"ID": 10, "Title": "AC (Single-Phase)"},
                    {"ID": 30, "Title": "DC"},
                ],
            }
        ),
        encoding="utf-8",
    )

    chuan_danh_muc = ChuanHoaDanhMuc.tu_tep(
        tep_quoc_gia,
        tep_tham_chieu,
        bat_buoc=True,
    )
    bo = BoLamSach(
        [
            ChuanHoaKieu(),
            chuan_danh_muc,
            LoaiTrungLap(),
            XuLyThieu(cong_suat_mac_dinh_kw=22.0),
            GhepBang(2015, 2025, ["VNM", "THA"], 50.0, 150.0, "AC"),
        ]
    )

    du_lieu = pd.DataFrame(
        [
            {
                "nguon": "ocm",
                "ma_quoc_gia": "VN",
                "nam": pd.NA,
                "chi_tieu": pd.NA,
                "gia_tri": pd.NA,
                "poi_id": "201",
                "ngay_tao": "2022-01-01T00:00:00Z",
                "nha_van_hanh": "1",
                "loai_dong_dien": "10",
                "cong_suat_kw": "abc",
                "so_dau_sac": "2",
            },
            {
                "nguon": "ocm",
                "ma_quoc_gia": "VN",
                "nam": pd.NA,
                "chi_tieu": pd.NA,
                "gia_tri": pd.NA,
                "poi_id": "201",
                "ngay_tao": "2022-01-01T00:00:00Z",
                "nha_van_hanh": "1",
                "loai_dong_dien": "10",
                "cong_suat_kw": "abc",
                "so_dau_sac": "2",
            },
            {
                "nguon": "ocm",
                "ma_quoc_gia": "TH",
                "nam": pd.NA,
                "chi_tieu": pd.NA,
                "gia_tri": pd.NA,
                "poi_id": "202",
                "ngay_tao": "2023-01-01T00:00:00Z",
                "nha_van_hanh": "2",
                "loai_dong_dien": "30",
                "cong_suat_kw": "100.0",
                "so_dau_sac": "-5",
            },
            {
                "nguon": "ember",
                "ma_quoc_gia": "VNM",
                "nam": "2022",
                "chi_tieu": "phat_thai_gco2_kwh",
                "gia_tri": "420.5",
                "poi_id": pd.NA,
                "ngay_tao": pd.NA,
                "nha_van_hanh": pd.NA,
                "loai_dong_dien": pd.NA,
                "cong_suat_kw": pd.NA,
                "so_dau_sac": pd.NA,
            },
        ],
        columns=COT_XEP_CHONG,
    )

    dem = bo.dem_loi_tung_buoc(du_lieu)
    assert len(bo) == 5
    assert dem["kieu_sai"] == 2
    assert dem["danh_muc_chuan_hoa"] == 9
    assert dem["ban_ghi_trung"] == 1
    assert dem["gia_tri_thieu"] == 2

    sau = lam_sach(du_lieu)
    tk_cong_khai = thong_ke_lam_sach(du_lieu, sau)
    assert set(tk_cong_khai.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) for v in tk_cong_khai.values())
