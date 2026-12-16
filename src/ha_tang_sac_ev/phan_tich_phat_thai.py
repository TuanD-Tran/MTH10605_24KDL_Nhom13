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


class PhanTichPhanRa(BuocPhanTich):
    """Phan ra thay doi phat thai gia quyen giua giai doan dau va giai doan cuoi."""

    COT_KET_QUA = (
        "iso3",
        "ty_trong_dau",
        "ty_trong_cuoi",
        "phat_thai_dau",
        "phat_thai_cuoi",
        "hieu_ung_co_cau",
        "hieu_ung_luoi",
        "phan_du",
    )

    def __init__(self, nam_dau: int, nam_cuoi: int, so_nam: int) -> None:
        """Khoi tao voi cua so nam va do dai moi giai doan.

        Tham so:
            nam_dau: Nam dau cua cua so phan tich.
            nam_cuoi: Nam cuoi cua cua so phan tich.
            so_nam: So nam cua moi giai doan so sanh, giai doan dau va cuoi khong chong nhau.

        Ngoai le:
            LoiDuAn: Khi hai giai doan chong nhau hoac so_nam khong duong.
        """
        if so_nam <= 0 or 2 * so_nam > nam_cuoi - nam_dau + 1:
            raise LoiDuAn("so_nam_giai_doan khong hop le voi cua so nam")
        self._dau = (int(nam_dau), int(nam_dau) + int(so_nam) - 1)
        self._cuoi = (int(nam_cuoi) - int(so_nam) + 1, int(nam_cuoi))

    @property
    def giai_doan(self) -> tuple[tuple[int, int], tuple[int, int]]:
        """Hai khoang nam (nam dau, nam cuoi) cua giai doan dau va giai doan cuoi.

        Tra ve:
            Cap hai bo (nam bat dau, nam ket thuc).
        """
        return self._dau, self._cuoi

    @staticmethod
    def _theo_nuoc(bang: pd.DataFrame, khoang: tuple[int, int]) -> pd.DataFrame:
        """Ty trong dau sac moi va phat thai binh quan cua tung nuoc trong mot khoang nam."""
        co = (
            bang["nam_ghi_nhan"].between(*khoang)
            & bang["phat_thai_gco2_kwh"].notna()
            & (bang["so_dau_sac"] > 0)
        )
        d = bang[co]
        w = d["so_dau_sac"].astype(float)
        g = pd.DataFrame({"iso3": d["iso3"], "w": w, "we": w * d["phat_thai_gco2_kwh"]})
        g = g.groupby("iso3").sum()
        g["ty_trong"] = g["w"] / g["w"].sum()
        g["e"] = g["we"] / g["w"]
        return g[["ty_trong", "e"]]

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Phan ra theo tung nuoc: hieu ung co cau, hieu ung luoi, phan du.

        Tham so:
            bang: Bang rong co nam_ghi_nhan, iso3, so_dau_sac, phat_thai_gco2_kwh.

        Tra ve:
            DataFrame theo COT_KET_QUA, rong neu mot giai doan khong co du lieu.

        Ngoai le:
            LoiThieuCot: Thieu mot cot can thiet.
        """
        self.kiem_tra_cot(
            bang, ("nam_ghi_nhan", "iso3", "so_dau_sac", "phat_thai_gco2_kwh")
        )
        dau, cuoi = self._theo_nuoc(bang, self._dau), self._theo_nuoc(bang, self._cuoi)
        if dau.empty or cuoi.empty:
            return pd.DataFrame(columns=list(self.COT_KET_QUA))
        ghep = dau.join(cuoi, how="outer", lsuffix="_dau", rsuffix="_cuoi")
        w_dau, w_cuoi = ghep["ty_trong_dau"].fillna(0), ghep["ty_trong_cuoi"].fillna(0)
        e_dau = ghep["e_dau"].fillna(ghep["e_cuoi"])
        e_cuoi = ghep["e_cuoi"].fillna(ghep["e_dau"])
        kq = pd.DataFrame(
            {
                "ty_trong_dau": w_dau,
                "ty_trong_cuoi": w_cuoi,
                "phat_thai_dau": e_dau,
                "phat_thai_cuoi": e_cuoi,
                "hieu_ung_co_cau": (w_cuoi - w_dau) * e_dau,
                "hieu_ung_luoi": w_dau * (e_cuoi - e_dau),
                "phan_du": (w_cuoi - w_dau) * (e_cuoi - e_dau),
            }
        )
        kq.index.name = "iso3"
        return kq.reset_index()[list(self.COT_KET_QUA)]

    def tong(self, bang: pd.DataFrame) -> dict[str, float]:
        """Cong cac hieu ung va hai muc phat thai gia quyen cua hai giai doan.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Tu dien phat_thai_dau, phat_thai_cuoi, thay_doi, co_cau, luoi, phan_du;
            tu dien rong khi mot giai doan khong co du lieu.

        Ngoai le:
            LoiThieuCot: Thieu mot cot can thiet.
        """
        kq = self.chay(bang)
        if kq.empty:
            return {}
        muc_dau = float((kq["ty_trong_dau"] * kq["phat_thai_dau"]).sum())
        muc_cuoi = float((kq["ty_trong_cuoi"] * kq["phat_thai_cuoi"]).sum())
        return {
            "phat_thai_dau": muc_dau,
            "phat_thai_cuoi": muc_cuoi,
            "thay_doi": muc_cuoi - muc_dau,
            "co_cau": float(kq["hieu_ung_co_cau"].sum()),
            "luoi": float(kq["hieu_ung_luoi"].sum()),
            "phan_du": float(kq["phan_du"].sum()),
        }