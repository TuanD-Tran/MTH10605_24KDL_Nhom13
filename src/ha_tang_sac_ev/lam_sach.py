"""Cac buoc lam sach tren bang xep chong."""

import json
import logging
from abc import ABC, abstractmethod
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import COT_XEP_CHONG, LoiNapDuLieu, LoiThieuCot

NHAT_KY = logging.getLogger(__name__)
TEP_CAU_HINH = "cau_hinh.yaml"
COT_KET_QUA = [
    "poi_id",
    "iso3",
    "nam_ghi_nhan",
    "nha_van_hanh",
    "phan_loai_sac",
    "cong_suat_kw",
    "so_dau_sac",
    "phat_thai_gco2_kwh",
    "ti_trong_tai_tao_pct",
    "ti_trong_than_pct",
    "dan_so",
    "gdp_usd",
    "gdp_dau_nguoi_usd",
    "la_asean",
]


class BuocLamSach(ABC):
    """Lop truu tuong cho mot buoc lam sach."""

    KHOA_THONG_KE = ""

    @abstractmethod
    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Tra ve ban sao da lam sach, khong sua bang dau vao.

        Tham so:
            bang: Bang xep chong tu nap_du_lieu.

        Tra ve:
            DataFrame moi.

        Ngoai le:
            LoiThieuCot: Bang thieu cot buoc lam sach can.
        """

    @abstractmethod
    def dem_loi(self, bang: pd.DataFrame) -> int:
        """Dem so o ma buoc lam sach se sua tren bang dau vao.

        Tham so:
            bang: Bang xep chong tu nap_du_lieu.

        Tra ve:
            So o se bi sua.
        """

    @staticmethod
    def kiem_tra_cot(bang: pd.DataFrame, cac_cot: Iterable[str]) -> None:
        """Nem LoiThieuCot neu bang thieu mot trong cac cot.

        Tham so:
            bang: Bang can kiem tra.
            cac_cot: Ten cac cot bat buoc.

        Ngoai le:
            LoiThieuCot: Bang thieu cot dau tien trong cac cot.
        """
        for cot in cac_cot:
            if cot not in bang.columns:
                raise LoiThieuCot("bang nap", cot)


class ChuanHoaKieu(BuocLamSach):
    """Ep kieu so va ngay, gia tri khong ep duoc thanh o trong."""

    KHOA_THONG_KE = "kieu_sai"

    COT_SO = (
        "nam",
        "gia_tri",
        "poi_id",
        "cong_suat_kw",
        "so_dau_sac",
    )
    COT_NGAY = "ngay_tao"

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu cac cot so va ngay.

        Tham so:
            bang: Bang xep chong tu nap_du_lieu.

        Tra ve:
            DataFrame moi, nam kieu Int64, ngay_tao kieu datetime UTC.

        Ngoai le:
            LoiThieuCot: Thieu cot trong COT_SO hoac COT_NGAY.
        """
        self.kiem_tra_cot(bang, (*self.COT_SO, self.COT_NGAY))
        bang = bang.copy()

        for cot in self.COT_SO:
            bang[cot] = pd.to_numeric(bang[cot], errors="coerce")

        bang["nam"] = bang["nam"].astype("Int64")
        bang[self.COT_NGAY] = pd.to_datetime(
            bang[self.COT_NGAY], format="ISO8601", errors="coerce", utc=True
        )

        return bang

    def dem_loi(self, bang: pd.DataFrame) -> int:
        """Dem o co gia tri nhung bi ep thanh rong.

        Tham so:
            bang: Bang xep chong tu nap_du_lieu.

        Tra ve:
            So o sai kieu.
        """
        sau = self.xu_ly(bang)
        cot = [*self.COT_SO, self.COT_NGAY]

        return int((bang[cot].notna() & sau[cot].isna()).to_numpy().sum())


class ChuanHoaDanhMuc(BuocLamSach):
    """Doi ma quoc gia ve ISO3, doi ma nha van hanh va loai dong dien thanh ten."""

    KHOA_THONG_KE = "danh_muc_chuan_hoa"

    KHOA_ISO3 = "id"
    KHOA_ISO2 = "iso2Code"
    KHOA_VUNG = "region"
    NHA_VAN_HANH_KHONG_RO = ("(Unknown Operator)", "")

    def __init__(
        self,
        iso2_sang_iso3: dict[str, str],
        ten_nha_van_hanh: dict[int, str],
        ten_loai_dong_dien: dict[int, str],
    ) -> None:
        """Khoi tao bo chuan hoa danh muc voi cac tu dien tra cuu.

        Tham so:
            iso2_sang_iso3: Anh xa ma quoc gia 2 ky tu sang 3 ky tu.
            ten_nha_van_hanh: Anh xa ID nha van hanh sang ten chuan.
            ten_loai_dong_dien: Anh xa ID loai dong dien sang ten chuan.
        """
        self._iso2_sang_iso3 = dict(iso2_sang_iso3)
        self._ten_nha_van_hanh = dict(ten_nha_van_hanh)
        self._ten_loai_dong_dien = dict(ten_loai_dong_dien)

    @classmethod
    def tu_tep(
        cls, bang_tra: Path, tham_chieu: Path, bat_buoc: bool = True
    ) -> "ChuanHoaDanhMuc":
        """Doc bang tra quoc gia va referencedata.json cua OCM.

        Tham so:
            bang_tra: Duong dan den data/external/bang_tra_quoc_gia.json.
            tham_chieu: Duong dan den data/raw/ocm/referencedata.json.
            bat_buoc: Neu False, tra ve bang tra rong khi tep chua ton tai.

        Tra ve:
            Doi tuong ChuanHoaDanhMuc.

        Ngoai le:
            LoiNapDuLieu: Khi bat_buoc=True ma tep khong ton tai, hong JSON
                          hoac thieu khoa cau truc.
        """
        if not bat_buoc and (
            not Path(bang_tra).exists() or not Path(tham_chieu).exists()
        ):
            NHAT_KY.warning(
                "Khong tim thay tep danh muc tham chieu, dung bang tra rong"
            )
            return cls({}, {}, {})

        try:
            with open(bang_tra, encoding="utf-8") as file:
                du_lieu_nuoc = json.load(file)
            with open(tham_chieu, encoding="utf-8") as file:
                goc = json.load(file)

            cac_nuoc = du_lieu_nuoc[1]
            iso = {
                n[cls.KHOA_ISO2]: n[cls.KHOA_ISO3]
                for n in cac_nuoc
                if n[cls.KHOA_VUNG]["value"] != "Aggregates"
            }
            nha_van_hanh = {int(m["ID"]): m["Title"] for m in goc["Operators"]}
            dong_dien = {int(m["ID"]): m["Title"] for m in goc["CurrentTypes"]}
        except (
            OSError,
            json.JSONDecodeError,
            KeyError,
            IndexError,
            TypeError,
            ValueError,
        ) as loi:
            raise LoiNapDuLieu(
                f"Khong doc duoc tep tham chieu danh muc: {loi}"
            ) from loi

        return cls(iso, nha_van_hanh, dong_dien)

    @staticmethod
    def _tra_ma(cot: pd.Series, ten: dict[int, str]) -> pd.Series:
        """Doi cot ID thanh ten, ID thieu hoac khong co trong bang tra thanh o trong.

        Tham so:
            cot: Cot chua ma ID can tra cuu.
            ten: Tu dien anh xa tu ma ID kieu int sang ten kieu str.

        Tra ve:
            Series kieu string chua ten tuong ung, gia tri khong khop thanh NA.
        """
        ma = pd.to_numeric(cot, errors="coerce")

        return ma.map(ten).astype("string")

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Doi ISO2 sang ISO3, doi ID nha van hanh va loai dong dien thanh ten.

        Tham so:
            bang: Bang xep chong tu nap_du_lieu, hai cot nha_van_hanh va
                  loai_dong_dien chi chua ID cua OCM.

        Tra ve:
            DataFrame moi, ma khong co trong bang tra thanh o trong.

        Ngoai le:
            LoiThieuCot: Thieu cot ma_quoc_gia, nha_van_hanh hoac loai_dong_dien.
        """
        self.kiem_tra_cot(bang, ("ma_quoc_gia", "nha_van_hanh", "loai_dong_dien"))
        bang = bang.copy()
        ma = bang["ma_quoc_gia"].astype("string").str.strip().str.upper()

        bang["ma_quoc_gia"] = ma.where(ma.str.len() != 2, ma.map(self._iso2_sang_iso3))
        ten = self._tra_ma(bang["nha_van_hanh"], self._ten_nha_van_hanh)
        ten = ten.str.split().str.join(" ")
        bang["nha_van_hanh"] = ten.mask(ten.isin(self.NHA_VAN_HANH_KHONG_RO))
        bang["loai_dong_dien"] = self._tra_ma(
            bang["loai_dong_dien"], self._ten_loai_dong_dien
        )

        return bang

    def dem_loi(self, bang: pd.DataFrame) -> int:
        """Dem o ma quoc gia, nha van hanh hoac loai dong dien bi doi.

        Tham so:
            bang: Bang xep chong tu nap_du_lieu.

        Tra ve:
            So o bi doi.
        """
        sau = self.xu_ly(bang)
        cot = ["ma_quoc_gia", "nha_van_hanh", "loai_dong_dien"]
        khac = bang[cot].astype("string").fillna("") != sau[cot].astype(
            "string"
        ).fillna("")

        return int(khac.to_numpy().sum())


class LoaiTrungLap(BuocLamSach):
    """Bo cac dong giong het nhau o moi cot, giu dong xuat hien dau tien."""

    KHOA_THONG_KE = "ban_ghi_trung"

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Bo dong trung.

        Tham so:
            bang: Bang xep chong da ep kieu va chuan hoa danh muc.

        Tra ve:
            DataFrame moi, chi so dat lai tu 0.
        """
        return bang.drop_duplicates(ignore_index=True)

    def dem_loi(self, bang: pd.DataFrame) -> int:
        """Dem dong trung voi mot dong truoc do.

        Tham so:
            bang: Bang xep chong da ep kieu va chuan hoa danh muc.

        Tra ve:
            So dong se bi bo.
        """
        return int(bang.duplicated().sum())


class XuLyThieu(BuocLamSach):
    """Dien cong suat va so dau sac thieu hoac khong duong, chi tren dong OCM."""

    KHOA_THONG_KE = "gia_tri_thieu"

    COT = ("cong_suat_kw", "so_dau_sac")

    def __init__(self, cong_suat_mac_dinh_kw: float) -> None:
        """Khoi tao voi cong suat dung khi toan bang khong co gia tri nao.

        Tham so:
            cong_suat_mac_dinh_kw: Cong suat du phong, lay tu cau_hinh.yaml.
        """
        self._mac_dinh = float(cong_suat_mac_dinh_kw)

    def _o_loi(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Danh dau o thieu hoac khong duong tren cac dong OCM.

        Tham so:
            bang: DataFrame can kiem tra, phai co cot nguon va cac cot trong COT.

        Tra ve:
            DataFrame kieu bool cung kich thuoc voi bang[COT], True tai cac o
            thuoc nguon ocm bi thieu (NA) hoac co gia tri nho hon hoac bang 0.
        """
        so = bang[list(self.COT)]
        loi = so.isna() | (so <= 0)
        loi.loc[bang["nguon"] != "ocm", :] = False

        return loi

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Dien cong suat bang trung vi theo loai dong dien, so dau sac bang 1.

        Tham so:
            bang: Bang da ep kieu va chuan hoa danh muc.

        Tra ve:
            DataFrame moi, dong khong phai OCM giu nguyen.

        Ngoai le:
            LoiThieuCot: Thieu cot nguon, loai_dong_dien, cong_suat_kw hoac so_dau_sac.
        """
        self.kiem_tra_cot(bang, ("nguon", "loai_dong_dien", *self.COT))
        kq = bang.copy()
        la_ocm = kq["nguon"] == "ocm"
        kw = kq["cong_suat_kw"].where(kq["cong_suat_kw"] > 0)
        kw_ocm = kw.where(la_ocm)
        trung_vi = kw_ocm.groupby(kq["loai_dong_dien"], dropna=False).transform(
            "median"
        )
        chung = kw_ocm.median()
        chung = self._mac_dinh if pd.isna(chung) else chung
        kq["cong_suat_kw"] = kw.where(~la_ocm, kw_ocm.fillna(trung_vi).fillna(chung))
        dau = kq["so_dau_sac"].where(kq["so_dau_sac"] > 0)
        kq["so_dau_sac"] = dau.where(~la_ocm, dau.fillna(1)).round().astype("Int64")

        return kq

    def dem_loi(self, bang: pd.DataFrame) -> int:
        """Dem o cong_suat_kw, so_dau_sac thieu hoac khong duong tren dong OCM.

        Tham so:
            bang: Bang da ep kieu va chuan hoa danh muc.

        Tra ve:
            So o se duoc dien.
        """
        return int(self._o_loi(bang).to_numpy().sum())


class GhepBang(BuocLamSach):
    """Tach ba nguon, tao cot dan xuat va ghep thanh bang rong theo (iso3, nam)."""

    KHOA_THONG_KE = "dong_bi_loai"

    CHI_TIEU_WB = (
        ("SP.POP.TOTL", "dan_so"),
        ("NY.GDP.MKTP.CD", "gdp_usd"),
    )
    COT_EMBER = ("ti_trong_tai_tao_pct", "ti_trong_than_pct", "phat_thai_gco2_kwh")

    def __init__(
        self,
        nam_dau: int,
        nam_cuoi: int,
        asean: list[str],
        nguong_dc_nhanh_kw: float,
        nguong_dc_sieu_nhanh_kw: float,
        tien_to_ac: str,
    ) -> None:
        """Khoi tao voi cac tham so lay tu cau_hinh.yaml.

        Tham so:
            nam_dau: Nam dau cua so phan tich.
            nam_cuoi: Nam cuoi cua so phan tich.
            asean: Danh sach ma ISO3 cac nuoc ASEAN.
            nguong_dc_nhanh_kw: Tu muc nay tro len la DC nhanh.
            nguong_dc_sieu_nhanh_kw: Tu muc nay tro len la DC sieu nhanh.
            tien_to_ac: Tien to ten loai dong dien AC.
        """
        self._nam_dau = int(nam_dau)
        self._nam_cuoi = int(nam_cuoi)
        self._asean = list(asean)
        self._dc_nhanh = float(nguong_dc_nhanh_kw)
        self._dc_sieu_nhanh = float(nguong_dc_sieu_nhanh_kw)
        self._tien_to_ac = tien_to_ac.upper()

    def phan_loai(self, bang: pd.DataFrame) -> pd.Series:
        """Gan AC, DC_nhanh hoac DC_sieu_nhanh theo loai dong dien va cong suat.

        Tham so:
            bang: Bang OCM co cot loai_dong_dien (ten) va cong_suat_kw.

        Tra ve:
            Series ten nhom, cung chi so voi bang.
        """
        kw = bang["cong_suat_kw"]
        nhanh = kw >= self._dc_nhanh
        sieu_nhanh = kw >= self._dc_sieu_nhanh

        theo_kw = np.where(
            sieu_nhanh, "DC_sieu_nhanh", np.where(nhanh, "DC_nhanh", "AC")
        )
        theo_dc = np.where(sieu_nhanh, "DC_sieu_nhanh", "DC_nhanh")

        ten = bang["loai_dong_dien"].astype("string").str.upper()
        la_ac = ten.str.startswith(self._tien_to_ac).fillna(False).to_numpy(dtype=bool)
        thieu = ten.isna().to_numpy()

        return pd.Series(
            np.where(la_ac, "AC", np.where(thieu, theo_kw, theo_dc)), index=bang.index
        )

    def _rong(
        self, bang: pd.DataFrame, nguon: str, ten_cot: dict[str, str] | None
    ) -> pd.DataFrame:
        """Xoay chi tieu cua mot nguon thanh bang rong theo (iso3, nam_ghi_nhan).

        Tham so:
            bang: Bang xep chong dang dai chua du lieu tu cac nguon.
            nguon: Ten nguon can trich xuat.
            ten_cot: Tu dien anh xa ten chi tieu goc sang ten cot moi;
                     truyen None de giu nguyen ten chi tieu goc.

        Tra ve:
            DataFrame dang rong voi khoa (iso3, nam_ghi_nhan) va moi chi tieu
            la mot cot rieng biet.
        """
        phan = bang[
            (bang["nguon"] == nguon) & bang["ma_quoc_gia"].notna() & bang["nam"].notna()
        ]
        if phan.empty:
            return pd.DataFrame(columns=["iso3", "nam_ghi_nhan"])

        phan = phan.assign(
            iso3=phan["ma_quoc_gia"].astype(str),
            nam_ghi_nhan=phan["nam"].astype("int64"),
            chi_tieu=phan["chi_tieu"].map(ten_cot) if ten_cot else phan["chi_tieu"],
        )
        rong = phan.pivot_table(
            index=["iso3", "nam_ghi_nhan"],
            columns="chi_tieu",
            values="gia_tri",
            aggfunc="mean",
        )

        return rong.reset_index()

    def xu_ly(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Loc dong OCM trong cua so nam, gan nhom sac va ghep Ember, World Bank.

        Tham so:
            bang: Bang xep chong da qua cac buoc lam sach tren.

        Tra ve:
            Bang rong theo COT_KET_QUA, mot dong moi dau noi.

        Ngoai le:
            LoiThieuCot: Thieu mot cot trong COT_XEP_CHONG.
        """
        self.kiem_tra_cot(bang, COT_XEP_CHONG)
        ocm = bang[bang["nguon"] == "ocm"].copy()
        ocm["iso3"] = ocm["ma_quoc_gia"].astype("string")
        ocm["nam_ghi_nhan"] = ocm["ngay_tao"].dt.year

        trong_cua_so = ocm["nam_ghi_nhan"].between(self._nam_dau, self._nam_cuoi)
        giu = ocm["poi_id"].notna() & ocm["iso3"].notna() & trong_cua_so
        ocm = ocm[giu].copy()
        if ocm.empty:
            return pd.DataFrame(columns=COT_KET_QUA)

        ocm["poi_id"] = ocm["poi_id"].astype("int64")
        ocm["nam_ghi_nhan"] = ocm["nam_ghi_nhan"].astype("int64")
        ocm["iso3"] = ocm["iso3"].astype(str)
        ocm["phan_loai_sac"] = self.phan_loai(ocm)

        ember = self._rong(bang, "ember", None).reindex(
            columns=["iso3", "nam_ghi_nhan", *self.COT_EMBER]
        )
        wb = self._rong(bang, "wb", dict(self.CHI_TIEU_WB)).reindex(
            columns=["iso3", "nam_ghi_nhan", "dan_so", "gdp_usd"]
        )
        ocm = ocm.merge(ember, on=["iso3", "nam_ghi_nhan"], how="left")
        ocm = ocm.merge(wb, on=["iso3", "nam_ghi_nhan"], how="left")

        ocm["gdp_dau_nguoi_usd"] = ocm["gdp_usd"] / ocm["dan_so"].replace(0, np.nan)
        ocm["la_asean"] = ocm["iso3"].isin(self._asean)

        return ocm[COT_KET_QUA].reset_index(drop=True)

    def dem_loi(self, bang: pd.DataFrame) -> int:
        """Dem dong OCM bi loai vi ngoai cua so nam, thieu ma nuoc hoac thieu poi_id.

        Tham so:
            bang: Bang xep chong da qua cac buoc lam sach tren.

        Tra ve:
            So dong bi loai.
        """
        return int((bang["nguon"] == "ocm").sum() - len(self.xu_ly(bang)))


class BoLamSach:
    """Chuoi cac buoc lam sach chay lan luot."""

    def __init__(self, cac_buoc: list[BuocLamSach]) -> None:
        """Khoi tao voi danh sach buoc theo thu tu chay.

        Tham so:
            cac_buoc: Cac doi tuong BuocLamSach.
        """
        self._cac_buoc = list(cac_buoc)

    @classmethod
    def mac_dinh(cls, ch: CauHinh, bat_buoc_tep: bool = True) -> "BoLamSach":
        """Dung bo buoc mac dinh tu cau hinh.

        Tham so:
            ch: Cau hinh da doc tu cau_hinh.yaml.
            bat_buoc_tep: Neu False, bo qua loi thieu tep danh muc ngoai.

        Tra ve:
            BoLamSach gom nam buoc theo thu tu.

        Ngoai le:
            LoiCauHinh: Thieu khoa trong nhanh phan_tich.
            LoiNapDuLieu: Khi bat_buoc_tep=True ma tep danh muc khong doc duoc.
        """
        duong_dan = ch.duong_dan
        return cls(
            [
                ChuanHoaKieu(),
                ChuanHoaDanhMuc.tu_tep(
                    duong_dan["bang_tra_quoc_gia"],
                    duong_dan["referencedata"],
                    bat_buoc=bat_buoc_tep,
                ),
                LoaiTrungLap(),
                XuLyThieu(ch.tham_so("cong_suat_mac_dinh_kw")),
                GhepBang(
                    ch.tham_so("nam_dau"),
                    ch.tham_so("nam_cuoi"),
                    ch.tham_so("asean"),
                    ch.tham_so("nguong_dc_nhanh_kw"),
                    ch.tham_so("nguong_dc_sieu_nhanh_kw"),
                    ch.tham_so("tien_to_ac"),
                ),
            ]
        )

    def __len__(self) -> int:
        """So buoc trong bo lam sach.

        Tra ve:
            So buoc.
        """
        return len(self._cac_buoc)

    def chay(self, bang: pd.DataFrame) -> pd.DataFrame:
        """Chay lan luot tung buoc va ghi so dong vao nhat ky.

        Tham so:
            bang: Bang xep chong.

        Tra ve:
            Bang rong.
        """
        NHAT_KY.info("Bat dau chay %d buoc lam sach", len(self))
        hien_tai = bang
        for buoc in self._cac_buoc:
            hien_tai = buoc.xu_ly(hien_tai)
            NHAT_KY.info("%s: Con %d dong", type(buoc).__name__, len(hien_tai))

        return hien_tai

    def dem_loi_tung_buoc(self, bang: pd.DataFrame) -> dict[str, int]:
        """Dem o hoac dong bi xu ly o tung buoc, tren dau ra cua buoc truoc do.

        Tham so:
            bang: Bang xep chong.

        Tra ve:
            Tu dien KHOA_THONG_KE cua buoc sang so o hoac dong.
        """
        dem: dict[str, int] = {}
        hien_tai = bang
        for buoc in self._cac_buoc:
            dem[buoc.KHOA_THONG_KE] = buoc.dem_loi(hien_tai)
            hien_tai = buoc.xu_ly(hien_tai)

        return dem


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang xep chong, tra ve bang rong.

    Tham so:
        df: Bang xep chong do nap_du_lieu tra ve.

    Tra ve:
        Bang rong, moi dong la mot dau noi tram sac, cot theo COT_KET_QUA.

    Ngoai le:
        LoiThieuCot: Khi thieu cot bat buoc.
        LoiCauHinh: Khi cau_hinh.yaml thieu hoac sai khoa.
    """
    BuocLamSach.kiem_tra_cot(df, COT_XEP_CHONG)
    if df.empty:
        return pd.DataFrame(columns=COT_KET_QUA)
    ch = CauHinh.tu_tep(Path(TEP_CAU_HINH))

    return BoLamSach.mac_dinh(ch, bat_buoc_tep=False).chay(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Dem cac thay doi lam sach da lam.

    Tham so:
        truoc: Bang xep chong truoc khi lam sach.
        sau: Bang rong sau khi lam sach.

    Tra ve:
        Tu dien gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        LoiThieuCot: Khi truoc thieu cot bat buoc.
        LoiCauHinh: Khi cau_hinh.yaml thieu hoac sai khoa.
    """
    BuocLamSach.kiem_tra_cot(truoc, COT_XEP_CHONG)
    if truoc.empty:
        return {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }
    ch = CauHinh.tu_tep(Path(TEP_CAU_HINH))
    dem = BoLamSach.mac_dinh(ch, bat_buoc_tep=False).dem_loi_tung_buoc(truoc)
    con_thieu = int(
        (sau[list(XuLyThieu.COT)].isna() | (sau[list(XuLyThieu.COT)] <= 0))
        .to_numpy()
        .sum()
    )

    return {
        "gia_tri_thieu": max(dem["gia_tri_thieu"] - con_thieu, 0),
        "ban_ghi_trung": dem["ban_ghi_trung"],
        "kieu_sai": dem["kieu_sai"],
        "danh_muc_chuan_hoa": dem["danh_muc_chuan_hoa"],
    }
