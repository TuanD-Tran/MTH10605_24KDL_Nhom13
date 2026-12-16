"""Cac lop phan tich tang truong, tong hop, xep hang quoc gia va co cau sac."""

from abc import ABC, abstractmethod
from collections.abc import Iterable

import numpy as np
import pandas as pd

from .lop_co_so import LoiDuAn, LoiThieuCot

NHOM_SAC = ("AC", "DC_nhanh", "DC_sieu_nhanh")
COT_RONG = (
    "poi_id",
    "iso3",
    "nam_ghi_nhan",
    "nha_van_hanh",
    "phan_loai_sac",
    "so_dau_sac",
    "phat_thai_gco2_kwh",
    "dan_so",
    "gdp_usd",
    "la_asean",
)


class BuocPhanTich(ABC):
    """Lop truu tuong cho mot phep phan tich tren bang rong."""

    @abstractmethod
    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Chay phep phan tich.

        Tham so:
            bang: Bang rong tu buoc lam sach.

        Tra ve:
            DataFrame ket qua.
        """

    @staticmethod
    def kiem_tra_cot(bang: pd.DataFrame, cac_cot: Iterable[str]) -> None:
        """Nem LoiThieuCot neu bang thieu mot trong cac cot.

        Tham so:
            bang: Bang can kiem tra.
            cac_cot: Ten cac cot bat buoc.

        Ngoai le:
            LoiThieuCot: Thieu cot dau tien trong cac_cot.
        """
        for cot in cac_cot:
            if cot not in bang.columns:
                raise LoiThieuCot("bang sach", cot)

class PhanTichTangTruong(BuocPhanTich):
    """So diem sac moi va tich luy theo quoc gia, nam."""

    COT_CAN_THIET = ("poi_id", "iso3", "nam_ghi_nhan")
    COT_KET_QUA = ("iso3", "nam_ghi_nhan", "so_diem_sac_moi", "tich_luy_diem_sac")

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Dem diem sac moi moi nam va cong don theo quoc gia.

        Tham so:
            bang: Bang rong co cot poi_id, iso3, nam_ghi_nhan.

        Tra ve:
            DataFrame cot iso3, nam_ghi_nhan, so_diem_sac_moi, tich_luy_diem_sac.

        Ngoai le:
            LoiThieuCot: Thieu cot trong COT_CAN_THIET.
        """
        self.kiem_tra_cot(bang, self.COT_CAN_THIET)
        if bang.empty:
            return pd.DataFrame(columns=list(self.COT_KET_QUA))
        diem_sac_moi = (
            bang.drop_duplicates("poi_id")
            .groupby(["iso3", "nam_ghi_nhan"])
            .size()
            .rename("so_diem_sac_moi")
            .reset_index()
            .sort_values(["iso3", "nam_ghi_nhan"], ignore_index=True)
        )
        diem_sac_moi["tich_luy_diem_sac"] = diem_sac_moi.groupby("iso3")[
            "so_diem_sac_moi"
        ].cumsum()
        return diem_sac_moi

    @staticmethod
    def cagr(dau: float, cuoi: float, so_nam: int) -> float:
        """Toc do tang truong kep hang nam.

        Tham so:
            dau: Gia tri nam dau.
            cuoi: Gia tri nam cuoi.
            so_nam: So nam giua hai moc.

        Tra ve:
            CAGR, NaN neu dau hoac so_nam khong duong.
        """
        if dau <= 0 or so_nam <= 0:
            return float("nan")
        return float((cuoi / dau) ** (1 / so_nam) - 1)


class PhanTichTongHop(BuocPhanTich):
    """Tong hop so diem, dau sac, cong suat va phat thai theo cac cot chi dinh."""

    COT_THONG_KE = (
        "poi_id",
        "so_dau_sac",
        "cong_suat_kw",
        "phan_loai_sac",
        "phat_thai_gco2_kwh",
    )
    COT_KET_QUA = (
        "so_diem_sac",
        "so_dau_sac",
        "cong_suat_trung_vi_kw",
        "ty_le_dau_noi_dc_pct",
        "phat_thai_trung_binh_gco2_kwh",
    )

    def __init__(self, theo: list[str]) -> None:
        """Khoi tao voi danh sach cot nhom.

        Tham so:
            theo: Ten cac cot dung de nhom, khong rong.

        Ngoai le:
            LoiDuAn: Khi theo rong.
        """
        if not theo:
            raise LoiDuAn("tong_hop: danh sach cot nhom `theo` khong duoc rong")
        self._theo = list(dict.fromkeys(theo))

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tong hop theo cac cot nhom.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Bang moi, moi dong la mot nhom, cot nhom roi den COT_KET_QUA.

        Ngoai le:
            LoiThieuCot: Thieu cot nhom hoac cot thong ke.
        """
        self.kiem_tra_cot(bang, [*self._theo, *self.COT_THONG_KE])
        if bang.empty:
            return pd.DataFrame(columns=[*self._theo, *self.COT_KET_QUA])
        la_dc = (bang["phan_loai_sac"] != "AC").astype(float)
        nhom = bang.assign(_la_dc=la_dc).groupby(self._theo)
        return nhom.agg(
            so_diem_sac=("poi_id", "nunique"),
            so_dau_sac=("so_dau_sac", "sum"),
            cong_suat_trung_vi_kw=("cong_suat_kw", "median"),
            ty_le_dau_noi_dc_pct=("_la_dc", lambda s: 100 * s.mean()),
            phat_thai_trung_binh_gco2_kwh=("phat_thai_gco2_kwh", "mean"),
        ).reset_index()