"""Cac lop phan tich phat thai gia quyen, phan ra thay doi va tuong quan."""

import numpy as np
import pandas as pd

from .lop_co_so import LoiDuAn
from .phan_tich_co_cau import BuocPhanTich, PhanTichQuocGia


def spearman(x: pd.Series, y: pd.Series) -> float:
    """Tuong quan hang Spearman giua hai chuoi, NaN neu duoi 3 cap hop le.

    Tham so:
        x: Chuoi thu nhat.
        y: Chuoi thu hai, cung chi so voi x.

    Tra ve:
        He so tuong quan hang trong khoang tu -1 den 1.
    """
    cap = pd.concat([x, y], axis=1).dropna()
    if len(cap) < 3:
        return float("nan")
    return float(cap.iloc[:, 0].rank().corr(cap.iloc[:, 1].rank()))


class PhanTichPhatThaiGiaQuyen(BuocPhanTich):
    """Phat thai luoi dien binh quan gia quyen theo so dau sac moi moi nam."""

    COT_KET_QUA = (
        "nam_ghi_nhan",
        "so_dau_sac_moi_toan_cau",
        "do_phu_toan_cau_pct",
        "phat_thai_toan_cau_gco2_kwh",
        "so_dau_sac_moi_asean",
        "phat_thai_asean_gco2_kwh",
    )

    def __init__(self, asean: list[str]) -> None:
        """Khoi tao voi danh sach ma ISO3 cac nuoc ASEAN.

        Tham so:
            asean: Ma ISO3 cac nuoc ASEAN.
        """
        self._asean = list(asean)

    @staticmethod
    def _cong(phan: pd.DataFrame) -> pd.DataFrame:
        """Cong trong so, tich trong so va trong so co du lieu phat thai theo nam."""
        return phan.groupby("nam_ghi_nhan")[["w", "we", "w_co"]].sum()

    def _chuan_bi(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tinh trong so w = so dau sac, we = w x phat thai, w_co = w neu co phat thai."""
        w = bang["so_dau_sac"].astype(float)
        co = bang["phat_thai_gco2_kwh"].notna() & (w > 0)
        return pd.DataFrame(
            {
                "nam_ghi_nhan": bang["nam_ghi_nhan"],
                "w": w,
                "we": (w * bang["phat_thai_gco2_kwh"]).where(co, 0.0),
                "w_co": w.where(co, 0.0),
                "la_asean": bang["iso3"].isin(self._asean),
            }
        )

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tinh phat thai gia quyen moi nam cho toan cau va ASEAN.

        Tham so:
            bang: Bang rong co nam_ghi_nhan, iso3, so_dau_sac, phat_thai_gco2_kwh.

        Tra ve:
            DataFrame theo COT_KET_QUA, mot dong moi nam; NaN neu khong co phat thai.

        Ngoai le:
            LoiThieuCot: Thieu mot cot can thiet.
        """
        self.kiem_tra_cot(
            bang, ("nam_ghi_nhan", "iso3", "so_dau_sac", "phat_thai_gco2_kwh")
        )
        if bang.empty:
            return pd.DataFrame(columns=list(self.COT_KET_QUA))
        d = self._chuan_bi(bang)
        toan = self._cong(d)
        asean = self._cong(d[d["la_asean"]]).reindex(toan.index)
        kq = pd.DataFrame(
            {
                "so_dau_sac_moi_toan_cau": toan["w"],
                "do_phu_toan_cau_pct": 100
                * toan["w_co"]
                / toan["w"].where(toan["w"] > 0),
                "phat_thai_toan_cau_gco2_kwh": toan["we"]
                / toan["w_co"].where(toan["w_co"] > 0),
                "so_dau_sac_moi_asean": asean["w"],
                "phat_thai_asean_gco2_kwh": asean["we"]
                / asean["w_co"].where(asean["w_co"] > 0),
            }
        )
        return kq.reset_index()[list(self.COT_KET_QUA)]

    def trung_binh(self, bang: pd.DataFrame, chi_asean: bool = False) -> float:
        """Phat thai gia quyen gop ca giai doan, NaN neu khong co du lieu.

        Tham so:
            bang: Bang rong tu lam_sach.
            chi_asean: Chi tinh cac nuoc ASEAN khi True.

        Tra ve:
            Phat thai binh quan gia quyen, don vi gCO2e/kWh.

        Ngoai le:
            LoiThieuCot: Thieu mot cot can thiet.
        """
        self.kiem_tra_cot(
            bang, ("nam_ghi_nhan", "iso3", "so_dau_sac", "phat_thai_gco2_kwh")
        )
        d = self._chuan_bi(bang)
        if chi_asean:
            d = d[d["la_asean"]]
        mau = d["w_co"].sum()
        return float(d["we"].sum() / mau) if mau > 0 else float("nan")
