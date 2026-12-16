"""Bo dieu phoi cac phep phan tich va tra loi cau hoi nghien cuu cua de tai."""

from pathlib import Path

import numpy as np
import pandas as pd

from .lam_sach import TEP_CAU_HINH
from .phan_tich_co_cau import (
    COT_RONG,
    NHOM_SAC,
    BuocPhanTich,
    PhanTichCoCau,
    PhanTichQuocGia,
    PhanTichTangTruong,
    PhanTichTongHop,
)
from .phan_tich_phat_thai import (
    PhanTichPhanRa,
    PhanTichPhatThaiGiaQuyen,
    PhanTichTuongQuan,
    spearman,
)
from .src.ha_tang_sac_ev.cau_hinh import CauHinh

__all__ = [
    "COT_RONG",
    "NHOM_SAC",
    "BoPhanTich",
    "BuocPhanTich",
    "CauHoiDeTai",
    "PhanTichCoCau",
    "PhanTichPhanRa",
    "PhanTichPhatThaiGiaQuyen",
    "PhanTichQuocGia",
    "PhanTichTangTruong",
    "PhanTichTongHop",
    "PhanTichTuongQuan",
    "spearman",
    "tong_hop",
    "tra_loi_cau_hoi",
]


class BoPhanTich:
    """Cac phep phan tich cua de tai, dung chung cho tra loi cau hoi va ve bieu do."""

    def __init__(
        self,
        quoc_gia: PhanTichQuocGia,
        co_cau_nuoc: PhanTichCoCau,
        co_cau_nha_van_hanh: PhanTichCoCau,
        gia_quyen: PhanTichPhatThaiGiaQuyen,
        phan_ra: PhanTichPhanRa,
        tuong_quan: PhanTichTuongQuan,
        tang_truong: PhanTichTangTruong,
        top_n: int,
    ) -> None:
        """Khoi tao voi cac phep phan tich da dung san.

        Tham so:
            quoc_gia: Bang theo quoc gia va xep hang.
            co_cau_nuoc: Co cau AC, DC theo quoc gia.
            co_cau_nha_van_hanh: Co cau AC, DC theo nha van hanh.
            gia_quyen: Phat thai gia quyen theo nam.
            phan_ra: Phan ra thay doi phat thai gia quyen.
            tuong_quan: Tuong quan hang va rieng phan.
            tang_truong: Tich luy so diem sac theo nam.
            top_n: So nuoc va so nha van hanh trong bang xep hang.
        """
        self.quoc_gia = quoc_gia
        self.co_cau_nuoc = co_cau_nuoc
        self.co_cau_nha_van_hanh = co_cau_nha_van_hanh
        self.gia_quyen = gia_quyen
        self.phan_ra = phan_ra
        self.tuong_quan = tuong_quan
        self.tang_truong = tang_truong
        self.top_n = int(top_n)

    @classmethod
    def mac_dinh(cls, ch: CauHinh) -> "BoPhanTich":
        """Dung bo phan tich tu cau hinh.

        Tham so:
            ch: Cau hinh da doc tu cau_hinh.yaml.

        Tra ve:
            Doi tuong BoPhanTich.

        Ngoai le:
            LoiCauHinh: Thieu khoa trong nhanh phan_tich.
            LoiDuAn: Khi so_nam_giai_doan khong hop le.
        """
        nam_dau, nam_cuoi = ch.tham_so("nam_dau"), ch.tham_so("nam_cuoi")
        quoc_gia = PhanTichQuocGia(
            nam_dau,
            nam_cuoi,
            ch.tham_so("nguong_dan_so_toi_thieu"),
            ch.tham_so("nguong_dau_sac_toi_thieu"),
        )
        return cls(
            quoc_gia,
            PhanTichCoCau("iso3"),
            PhanTichCoCau("nha_van_hanh"),
            PhanTichPhatThaiGiaQuyen(ch.tham_so("asean")),
            PhanTichPhanRa(nam_dau, nam_cuoi, ch.tham_so("so_nam_giai_doan")),
            PhanTichTuongQuan(quoc_gia),
            PhanTichTangTruong(),
            ch.tham_so("top_n"),
        )

    def bang_ket_qua(self, bang: pd.DataFrame) -> dict[str, pd.DataFrame]:
        """Chay cac phep phan tich chinh de ghi thanh bang ket qua.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Tu dien ten bang (khong co duoi .csv) sang DataFrame.

        Ngoai le:
            LoiThieuCot: Thieu mot cot can thiet.
        """
        return {
            "b4_quoc_gia_chuan_hoa": self.quoc_gia.chay(bang),
            "b5_co_cau_theo_nuoc": self.co_cau_nuoc.chay(bang),
            "b6_co_cau_theo_nha_van_hanh": self.co_cau_nha_van_hanh.chay(bang),
            "b7_phat_thai_gia_quyen_theo_nam": self.gia_quyen.chay(bang),
            "b8_phan_ra_theo_nuoc": self.phan_ra.chay(bang),
            "b9_tang_truong_theo_nam": self.tang_truong.chay(bang),
        }

class CauHoiDeTai:
    """Tra loi cac cau hoi A1, A2, B1, B2, C1, C2 cua de tai bang cac con so."""

    KHONG_DU_LIEU = "Khong co du lieu"

    def __init__(
        self, bo: BoPhanTich, nam_cuoi: int, asean: list[str], nguong_luoi: list[float]
    ) -> None:
        """Khoi tao voi bo phan tich va cac tham so con lai.

        Tham so:
            bo: Doi tuong BoPhanTich.
            nam_cuoi: Nam cuoi cua cua so phan tich.
            asean: Ma ISO3 cac nuoc ASEAN.
            nguong_luoi: Hai moc phat thai (gCO2e/kWh) chia luoi sach, trung binh, nhieu than.
        """
        self._bo = bo
        self._nam_cuoi = int(nam_cuoi)
        self._asean = list(asean)
        self._nguong_luoi = sorted(float(m) for m in nguong_luoi)

    @classmethod
    def tu_cau_hinh(cls, ch: CauHinh) -> "CauHoiDeTai":
        """Dung doi tuong tu cau hinh.

        Tham so:
            ch: Cau hinh da doc tu cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHoiDeTai.

        Ngoai le:
            LoiCauHinh: Thieu khoa trong nhanh phan_tich.
        """
        return cls(
            BoPhanTich.mac_dinh(ch),
            ch.tham_so("nam_cuoi"),
            ch.tham_so("asean"),
            ch.tham_so("nguong_nhom_luoi_gco2_kwh"),
        )

    @staticmethod
    def _so(gia_tri: float, chu_so: int = 2) -> float:
        """Lam tron, doi NaN thanh 0.0 de bao dam kieu so hop le trong tom_tat.json."""
        return 0.0 if pd.isna(gia_tri) else round(float(gia_tri), chu_so)

    def _nhom_luoi(self, phat_thai: float) -> str:
        """Gan nhom luoi theo hai moc phat thai."""
        thap, cao = self._nguong_luoi
        if phat_thai < thap:
            return "sach"
        return "trung_binh" if phat_thai <= cao else "nhieu_than"

    @classmethod
    def _top(cls, bang: pd.DataFrame, cot: str, so: int) -> str:
        """Ma cac nuoc dung dau theo cot, ngan cach bang dau phay."""
        if bang.empty:
            return cls.KHONG_DU_LIEU
        return ",".join(bang.nlargest(so, cot)["iso3"])

    def _a1(self, tq: pd.DataFrame) -> dict[str, object]:
        """A1: xep hang toc do tang truong tho va sau khi chia dan so, GDP."""
        dk = tq[tq["du_dieu_kien"].astype(bool)]
        tho = self._top(dk, "so_dau_sac", 5)
        dan = self._top(dk, "dau_sac_tren_100k_dan", 5)
        gdp = self._top(dk, "dau_sac_tren_ty_usd", 5)
        tang = dk.dropna(subset=["doi_hang_dan_so"])
        tap_tho = set() if dk.empty else set(tho.split(","))
        tap_dan = set() if dk.empty else set(dan.split(","))
        tap_gdp = set() if dk.empty else set(gdp.split(","))
        return {
            "so_nuoc_du_dieu_kien": len(dk),
            "top5_so_diem_sac_moi_tho": self._top(dk, "so_diem", 5),
            "top5_dau_sac_moi_tho": tho,
            "top5_dau_sac_moi_tren_100k_dan": dan,
            "top5_dau_sac_moi_tren_ty_usd_gdp": gdp,
            "so_nuoc_roi_top5_khi_chia_dan_so": len(tap_tho - tap_dan),
            "so_nuoc_roi_top5_khi_chia_gdp": len(tap_tho - tap_gdp),
            "nuoc_len_hang_nhieu_nhat_khi_chia_dan_so": (
                self.KHONG_DU_LIEU
                if tang.empty
                else str(tang.loc[tang["doi_hang_dan_so"].idxmax(), "iso3"])
            ),
            "so_bac_len_hang_nhieu_nhat_khi_chia_dan_so": (
                0 if tang.empty else round(tang["doi_hang_dan_so"].max())
            ),
        }

    def _asean_tom_tat(self, tq: pd.DataFrame, bang: pd.DataFrame) -> dict[str, object]:
        """Tom tat rieng khoi ASEAN: tong so, nuoc dan dau, toc do tang truong tich luy."""
        asean = tq[tq["la_asean"].astype(bool) & tq["dau_sac_tren_100k_dan"].notna()]
        tren = asean.set_index("iso3")["dau_sac_tren_100k_dan"]
        return {
            "so_diem_sac_asean": int(asean["so_diem"].sum()),
            "so_dau_sac_asean": int(asean["so_dau_sac"].sum()),
            "so_nuoc_asean_co_du_lieu": len(asean),
            "nuoc_dan_dau_asean_tren_100k_dan": (
                self.KHONG_DU_LIEU if tren.empty else str(tren.idxmax())
            ),
            "dau_sac_tren_100k_dan_cao_nhat_asean": (
                0.0 if tren.empty else self._so(tren.max())
            ),
            "dau_sac_tren_100k_dan_thap_nhat_asean": (
                0.0 if tren.empty else self._so(tren.min())
            ),
            "cagr_diem_sac_5_nam_asean_pct": self._cagr_asean(bang),
        }

    def _a2(self, tq: pd.DataFrame, bang: pd.DataFrame) -> dict[str, object]:
        """A2: co cau AC, DC nhanh, DC sieu nhanh cua nuoc dan dau va nha van hanh lon."""
        dk = tq[tq["du_dieu_kien"].astype(bool)]
        nuoc = self._bo.co_cau_nuoc.chay(bang)
        dan_dau = nuoc[
            nuoc["iso3"].isin(dk.nlargest(self._bo.top_n, "so_dau_sac")["iso3"])
        ]
        tong = dan_dau["so_dau_sac"].sum()
        ty = {}
        for cot in PhanTichCoCau.COT_TY_LE:
            ty[cot] = (
                0.0
                if tong <= 0
                else self._so((dan_dau["so_dau_sac"] * dan_dau[cot]).sum() / tong)
            )
        nvh = self._bo.co_cau_nha_van_hanh.chay(bang).head(self._bo.top_n)
        dc = (100 - nvh["ty_le_ac_pct"]).rename("dc")
        nvh = nvh.assign(dc=dc).dropna(subset=["dc"])
        return {
            "top_nuoc_ty_le_ac_pct": ty["ty_le_ac_pct"],
            "top_nuoc_ty_le_dc_nhanh_pct": ty["ty_le_dc_nhanh_pct"],
            "top_nuoc_ty_le_dc_sieu_nhanh_pct": ty["ty_le_dc_sieu_nhanh_pct"],
            "nha_van_hanh_lon_dc_cao_nhat": (
                self.KHONG_DU_LIEU
                if nvh.empty
                else str(nvh.loc[nvh["dc"].idxmax(), "nha_van_hanh"])
            ),
            "nha_van_hanh_lon_dc_cao_nhat_pct": (
                0.0 if nvh.empty else self._so(nvh["dc"].max())
            ),
            "nha_van_hanh_lon_dc_thap_nhat": (
                self.KHONG_DU_LIEU
                if nvh.empty
                else str(nvh.loc[nvh["dc"].idxmin(), "nha_van_hanh"])
            ),
            "nha_van_hanh_lon_dc_thap_nhat_pct": (
                0.0 if nvh.empty else self._so(nvh["dc"].min())
            ),
            "nha_van_hanh_lon_chenh_lech_ty_le_dc_diem_phan_tram": (
                0.0 if nvh.empty else self._so(nvh["dc"].max() - nvh["dc"].min())
            ),
        }

    def _b1(self, tq: pd.DataFrame) -> dict[str, object]:
        """B1: nhom luoi dien cua cac nuoc co mat do dau sac tang nhanh nhat."""
        dk = tq[tq["du_dieu_kien"].astype(bool)].dropna(
            subset=["dau_sac_tren_100k_dan", "phat_thai"]
        )
        nhom = dk["phat_thai"].map(self._nhom_luoi)
        top = nhom[dk.nlargest(self._bo.top_n, "dau_sac_tren_100k_dan").index]
        dem = top.value_counts()
        trung_vi = dk.groupby(nhom)["dau_sac_tren_100k_dan"].median()
        dan_dau = dk.nlargest(1, "dau_sac_tren_100k_dan").index
        return {
            "nhom_luoi_cua_top_tang_nhanh": ",".join(
                f"{ten}:{int(dem.get(ten, 0))}"
                for ten in ("sach", "trung_binh", "nhieu_than")
            ),
            "nhom_luoi_cua_nuoc_tang_nhanh_nhat": (
                self.KHONG_DU_LIEU if dk.empty else str(nhom[dan_dau[0]])
            ),
            "trung_vi_tren_100k_luoi_sach": self._so(trung_vi.get("sach", np.nan)),
            "trung_vi_tren_100k_luoi_trung_binh": self._so(
                trung_vi.get("trung_binh", np.nan)
            ),
            "trung_vi_tren_100k_luoi_nhieu_than": self._so(
                trung_vi.get("nhieu_than", np.nan)
            ),
        }

    def _b2(self, bang: pd.DataFrame) -> dict[str, object]:
        """B2: chieu va do manh tuong quan, co kiem soat GDP dau nguoi."""
        t = self._bo.tuong_quan.chay(bang).iloc[0]
        return {
            "so_nuoc_so_sanh_toan_cau": int(t["so_nuoc"]),
            "tuong_quan_spearman_mat_do_vs_phat_thai": self._so(
                t["rho_mat_do_phat_thai"], 3
            ),
            "tuong_quan_spearman_gdp_dau_nguoi_vs_phat_thai": self._so(
                t["rho_gdp_phat_thai"], 3
            ),
            "tuong_quan_spearman_gdp_dau_nguoi_vs_mat_do": self._so(
                t["rho_gdp_mat_do"], 3
            ),
            "tuong_quan_rieng_phan_mat_do_vs_phat_thai_kiem_soat_gdp": self._so(
                t["rho_rieng_phan_mat_do_phat_thai"], 3
            ),
        }

    def _c1(self, bang: pd.DataFrame) -> dict[str, object]:
        """C1: phat thai gia quyen cua dau sac moi va xu huong theo nam."""
        gq = self._bo.gia_quyen
        theo_nam = gq.chay(bang).dropna(subset=["phat_thai_toan_cau_gco2_kwh"])
        huong = self.KHONG_DU_LIEU
        he_so = float("nan")
        if len(theo_nam) >= 3:
            he_so = float(
                np.polyfit(
                    theo_nam["nam_ghi_nhan"].astype(float),
                    theo_nam["phat_thai_toan_cau_gco2_kwh"],
                    1,
                )[0]
            )
            huong = "giam" if he_so < 0 else "tang"
        return {
            "phat_thai_gia_quyen_toan_cau_gco2_kwh": self._so(gq.trung_binh(bang), 1),
            "phat_thai_gia_quyen_asean_gco2_kwh": self._so(
                gq.trung_binh(bang, True), 1
            ),
            "phat_thai_gia_quyen_toan_cau_nam_dau": (
                0.0 if theo_nam.empty else self._so(theo_nam.iloc[0, 3], 1)
            ),
            "phat_thai_gia_quyen_toan_cau_nam_cuoi": (
                0.0 if theo_nam.empty else self._so(theo_nam.iloc[-1, 3], 1)
            ),
            "he_so_xu_huong_gia_quyen_toan_cau_gco2_kwh_moi_nam": self._so(he_so, 2),
            "huong_dich_chuyen_gia_quyen_toan_cau": huong,
        }

    def _c2(self, bang: pd.DataFrame) -> dict[str, object]:
        """C2: phan ra thay doi gia quyen thanh hieu ung co cau, hieu ung luoi va phan du."""
        (a0, a1), (b0, b1) = self._bo.phan_ra.giai_doan
        t = self._bo.phan_ra.tong(bang)
        return {
            "phan_ra_giai_doan_dau": f"{a0}-{a1}",
            "phan_ra_giai_doan_cuoi": f"{b0}-{b1}",
            "phan_ra_thay_doi_gco2_kwh": self._so(t.get("thay_doi", float("nan")), 1),
            "phan_ra_hieu_ung_co_cau_nuoc_gco2_kwh": self._so(
                t.get("co_cau", float("nan")), 1
            ),
            "phan_ra_hieu_ung_luoi_tu_sach_gco2_kwh": self._so(
                t.get("luoi", float("nan")), 1
            ),
            "phan_ra_phan_du_gco2_kwh": self._so(t.get("phan_du", float("nan")), 1),
        }

    def tra_loi(self, bang: pd.DataFrame) -> dict[str, object]:
        """Tra loi cau hoi phan tich bang cac con so.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Tu dien ten khoa sang so hoac chuoi.

        Ngoai le:
            LoiThieuCot: Thieu mot cot trong COT_RONG.
        """
        BuocPhanTich.kiem_tra_cot(bang, COT_RONG)
        tq = self._bo.quoc_gia.chay(bang)
        return {
            **self._a1(tq),
            **self._asean_tom_tat(tq, bang),
            **self._a2(tq, bang),
            **self._b1(tq),
            **self._b2(bang),
            **self._c1(bang),
            **self._c2(bang),
        }

    def _cagr_asean(self, bang: pd.DataFrame) -> float:
        """CAGR tong so diem sac tich luy cua ASEAN trong 5 nam cuoi cua cua so."""
        tang = self._bo.tang_truong.chay(bang[bang["iso3"].isin(self._asean)])
        if tang.empty:
            return 0.0
        chuoi = tang.groupby("nam_ghi_nhan")["so_diem_sac_moi"].sum().cumsum()
        if chuoi.empty:
            return 0.0
        nam = range(int(chuoi.index.min()), self._nam_cuoi + 1)
        day_du = chuoi.reindex(nam).ffill().fillna(0)
        moc_dau = self._nam_cuoi - 5
        if moc_dau not in day_du.index:
            return 0.0
        cagr = self._bo.tang_truong.cagr(day_du[moc_dau], day_du[self._nam_cuoi], 5)
        return self._so(100 * cagr)

def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        LoiThieuCot: khi mot ten cot trong `theo` khong co trong df.
        LoiDuAn: khi `theo` rong.
    """
    return PhanTichTongHop(theo).chay(df)

def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich cua de tai bang cac con so.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien tu ba khoa tro len, moi khoa la mot con so hoac mot chuoi.

    Ngoai le:
        LoiThieuCot: khi df thieu cot can thiet.
        LoiCauHinh: khi cau_hinh.yaml thieu khoa phan_tich.
    """
    ch = CauHinh.tu_tep(Path(TEP_CAU_HINH))
    return CauHoiDeTai.tu_cau_hinh(ch).tra_loi(df)