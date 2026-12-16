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
        
class PhanTichQuocGia(BuocPhanTich):
    """Gom bang rong thanh mot dong moi quoc gia va chuan hoa theo dan so, GDP."""

    COT_CAN_THIET = (
        "poi_id",
        "iso3",
        "nam_ghi_nhan",
        "so_dau_sac",
        "dan_so",
        "gdp_usd",
        "phat_thai_gco2_kwh",
        "la_asean",
    )
    COT_KET_QUA = (
        "iso3",
        "so_diem",
        "so_dau_sac",
        "dau_sac_moi_nam",
        "dan_so",
        "gdp_usd",
        "gdp_dau_nguoi_usd",
        "phat_thai",
        "la_asean",
        "dau_sac_tren_100k_dan",
        "dau_sac_tren_ty_usd",
        "du_dieu_kien",
        "hang_tho",
        "hang_theo_dan_so",
        "hang_theo_gdp",
        "doi_hang_dan_so",
        "doi_hang_gdp",
    )

    def __init__(
        self, nam_dau: int, nam_cuoi: int, nguong_dan_so: float, nguong_dau_sac: int
    ) -> None:
        """Khoi tao voi cua so nam va hai nguong chon nuoc so sanh.

        Tham so:
            nam_dau: Nam dau cua cua so phan tich.
            nam_cuoi: Nam cuoi cua cua so phan tich.
            nguong_dan_so: Dan so toi thieu de nuoc vao bang xep hang.
            nguong_dau_sac: So diem sac toi thieu de nuoc vao bang xep hang.

        Ngoai le:
            LoiDuAn: Khi nam_cuoi nho hon nam_dau.
        """
        if nam_cuoi < nam_dau:
            raise LoiDuAn("nam_cuoi phai lon hon hoac bang nam_dau")
        self._so_nam = int(nam_cuoi) - int(nam_dau) + 1
        self._nguong_dan_so = float(nguong_dan_so)
        self._nguong_dau_sac = int(nguong_dau_sac)

    @staticmethod
    def _gan_nhat(bang: pd.DataFrame, cot: str) -> pd.Series:
        """Lay gia tri co du lieu o nam gan nhat cua moi quoc gia."""
        return (
            bang.dropna(subset=[cot])
            .sort_values("nam_ghi_nhan")
            .groupby("iso3")[cot]
            .last()
        )

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tinh so diem, so dau sac, toc do moi nam va hang theo ba cach dem.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            DataFrame mot dong moi quoc gia theo COT_KET_QUA; hang tinh trong cac nuoc
            du_dieu_kien, hang 1 la lon nhat; doi_hang duong nghia la len hang khi chuan hoa.

        Ngoai le:
            LoiThieuCot: Thieu mot cot trong COT_CAN_THIET.
        """
        self.kiem_tra_cot(bang, self.COT_CAN_THIET)
        if bang.empty:
            rong = pd.DataFrame(columns=list(self.COT_KET_QUA))
            chu = ("iso3", "la_asean", "du_dieu_kien")
            return rong.astype({c: "float" for c in rong.columns if c not in chu})
        nhom = bang.groupby("iso3")
        tq = pd.DataFrame(
            {
                "so_diem": nhom["poi_id"].nunique(),
                "so_dau_sac": nhom["so_dau_sac"].sum(),
                "dan_so": self._gan_nhat(bang, "dan_so"),
                "gdp_usd": self._gan_nhat(bang, "gdp_usd"),
                "phat_thai": self._gan_nhat(bang, "phat_thai_gco2_kwh"),
                "la_asean": nhom["la_asean"].max().astype(bool),
            }
        )
        tq.index.name = "iso3"
        tq["dau_sac_moi_nam"] = tq["so_dau_sac"] / self._so_nam
        tq["gdp_dau_nguoi_usd"] = tq["gdp_usd"] / tq["dan_so"].replace(0, np.nan)
        tq["dau_sac_tren_100k_dan"] = (
            tq["so_dau_sac"] / tq["dan_so"].replace(0, np.nan) * 1e5
        )
        tq["dau_sac_tren_ty_usd"] = tq["so_dau_sac"] / (
            tq["gdp_usd"].replace(0, np.nan) / 1e9
        )
        tq["du_dieu_kien"] = (tq["dan_so"] >= self._nguong_dan_so) & (
            tq["so_diem"] >= self._nguong_dau_sac
        )
        cac_hang = (
            ("hang_tho", "so_dau_sac"),
            ("hang_theo_dan_so", "dau_sac_tren_100k_dan"),
            ("hang_theo_gdp", "dau_sac_tren_ty_usd"),
        )
        for ten, cot in cac_hang:
            tq[ten] = (
                tq[cot].where(tq["du_dieu_kien"]).rank(ascending=False, method="min")
            )
        tq["doi_hang_dan_so"] = tq["hang_tho"] - tq["hang_theo_dan_so"]
        tq["doi_hang_gdp"] = tq["hang_tho"] - tq["hang_theo_gdp"]
        return tq.reset_index()[list(self.COT_KET_QUA)]


class PhanTichCoCau(BuocPhanTich):
    """Ty trong dau sac AC, DC nhanh, DC sieu nhanh theo quoc gia hoac nha van hanh."""

    COT_TY_LE = tuple(f"ty_le_{nhom.lower()}_pct" for nhom in NHOM_SAC)

    def __init__(self, theo: str) -> None:
        """Khoi tao voi ten cot nhom.

        Tham so:
            theo: iso3 hoac nha_van_hanh.

        Ngoai le:
            LoiDuAn: Khi theo khong phai hai cot tren.
        """
        if theo not in ("iso3", "nha_van_hanh"):
            raise LoiDuAn("PhanTichCoCau: theo phai la iso3 hoac nha_van_hanh")
        self._theo = theo

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le dau sac theo ba nhom, dong co nhom rong bi bo.

        Tham so:
            bang: Bang rong co cot phan_loai_sac va so_dau_sac.

        Tra ve:
            DataFrame cot nhom, so_dau_sac, ba cot COT_TY_LE, xep giam dan theo so_dau_sac.

        Ngoai le:
            LoiThieuCot: Thieu cot nhom, phan_loai_sac hoac so_dau_sac.
        """
        self.kiem_tra_cot(bang, (self._theo, "phan_loai_sac", "so_dau_sac"))
        cot = [self._theo, "so_dau_sac", *self.COT_TY_LE]
        if bang.empty:
            return pd.DataFrame(columns=cot)
        dem = bang.pivot_table(
            index=self._theo,
            columns="phan_loai_sac",
            values="so_dau_sac",
            aggfunc="sum",
            fill_value=0,
        ).reindex(columns=list(NHOM_SAC), fill_value=0)
        tong = dem.sum(axis=1)
        ty_le = dem.div(tong.where(tong > 0), axis=0) * 100
        ty_le.columns = list(self.COT_TY_LE)
        kq = ty_le.assign(so_dau_sac=tong).reset_index()
        return kq[cot].sort_values("so_dau_sac", ascending=False, ignore_index=True)
