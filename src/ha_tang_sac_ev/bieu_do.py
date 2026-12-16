"""Cac lop ve bieu do, moi lop mot hinh."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from .cau_hinh import CauHinh
from .lam_sach import TEP_CAU_HINH
from .lop_co_so import LoiThieuCot
from .phan_tich import COT_RONG, NHOM_SAC, BoPhanTich, PhanTichCoCau


class BieuDo(ABC):
    """Lop truu tuong cho mot bieu do luu thanh tep png."""

    DPI = 150
    COT_CAN_THIET: tuple[str, ...] = COT_RONG

    def __init__(self, ten_tep: str) -> None:
        """Khoi tao bieu do voi ten tep dau ra.

        Tham so:
            ten_tep: Ten tep png dau ra, khong bao gom phan mo rong .png.
        """
        self._ten_tep = ten_tep

    @property
    def ten_tep(self) -> str:
        """Ten tep png dau ra.

        Tra ve:
            Chuoi ten tep png, khong bao gom phan mo rong .png.
        """
        return self._ten_tep

    @abstractmethod
    def ve(self, bang: pd.DataFrame) -> Figure:
        """Ve bieu do tu bang rong.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Doi tuong Figure, chua luu.
        """

    def luu_hinh(self, bang: pd.DataFrame, thu_muc_ra: Path) -> Path:
        """Ve va luu bieu do thanh png 150 dpi trong thu_muc_ra.

        Tham so:
            bang: Bang rong tu lam_sach.
            thu_muc_ra: Thu muc ghi tep, duoc tao neu chua co.

        Tra ve:
            Duong dan tep png da ghi.

        Ngoai le:
            LoiThieuCot: Bang thieu mot cot trong COT_CAN_THIET.
        """
        for cot in self.COT_CAN_THIET:
            if cot not in bang.columns:
                raise LoiThieuCot("bang sach", cot)

        hinh = self.ve(bang)
        thu_muc_ra = Path(thu_muc_ra)
        thu_muc_ra.mkdir(parents=True, exist_ok=True)
        duong_dan = thu_muc_ra / f"{self._ten_tep}.png"
        hinh.savefig(duong_dan, dpi=self.DPI, bbox_inches="tight")
        return duong_dan


MAU_NHOM_SAC = {"AC": "#4C78A8", "DC_nhanh": "#F58518", "DC_sieu_nhanh": "#B8312F"}
NHAN_NHOM_SAC = {"AC": "AC", "DC_nhanh": "DC nhanh", "DC_sieu_nhanh": "DC siêu nhanh"}
NHOM_THU_NHAP = (
    ("Low income", "Thu nhập thấp", "#B8312F"),
    ("Lower middle income", "Trung bình thấp", "#F58518"),
    ("Upper middle income", "Trung bình cao", "#54A24B"),
    ("High income", "Thu nhập cao", "#4C78A8"),
)


class BieuDoPhanTich(BieuDo):
    """Bieu do dung ket qua cua BoPhanTich."""

    def __init__(self, ten_tep: str, bo: BoPhanTich) -> None:
        """Khoi tao voi ten tep va bo phan tich.

        Tham so:
            ten_tep: Ten tep png dau ra, khong gom .png.
            bo: Doi tuong BoPhanTich dung de tinh so lieu.
        """
        super().__init__(ten_tep)
        self._bo = bo

    @staticmethod
    def _trong(truc, chu: str = "Không đủ dữ liệu") -> None:
        """Ghi chu thich len truc khi khong co du lieu de ve."""
        truc.text(0.5, 0.5, chu, ha="center", va="center", transform=truc.transAxes)
        truc.set_axis_off()


class BieuDoXepHang(BieuDoPhanTich):
    """Top nuoc theo so dau sac moi tho va theo dau sac tren 100 nghin dan."""

    def __init__(self, bo: BoPhanTich) -> None:
        """Khoi tao voi ten tep h1_xep_hang.

        Tham so:
            bo: Doi tuong BoPhanTich.
        """
        super().__init__("h1_xep_hang", bo)

    def ve(self, bang: pd.DataFrame) -> Figure:
        """Ve hai bang cot ngang, moi bang mot don vi, truc bat dau tu 0.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Figure gom hai truc.
        """
        tq = self._bo.quoc_gia.chay(bang)
        dk = tq[tq["du_dieu_kien"].astype(bool)]
        hinh = Figure(figsize=(11, 5))
        trai, phai = hinh.subplots(1, 2)
        cac_phan = (
            (trai, "so_dau_sac", "Đầu sạc (số lượng)", "Số đầu sạc ghi nhận"),
            (
                phai,
                "dau_sac_tren_100k_dan",
                "Đầu sạc trên 100 nghìn dân",
                "Đầu sạc / 100 nghìn dân",
            ),
        )
        for truc, cot, tieu_de, nhan_x in cac_phan:
            top = dk.nlargest(self._bo.top_n, cot).sort_values(cot)
            if top.empty:
                self._trong(truc)
                continue
            mau = ["#F58518" if a else "#4C78A8" for a in top["la_asean"]]
            truc.barh(list(top["iso3"]), list(top[cot]), color=mau)
            truc.set_xlim(left=0)
            truc.set_title(tieu_de)
            truc.set_xlabel(nhan_x)
        hinh.suptitle("Top 10 quốc gia theo đầu sạc ghi nhận (cam: ASEAN)")
        hinh.tight_layout()
        return hinh


class BieuDoCoCau(BieuDoPhanTich):
    """Co cau AC, DC nhanh, DC sieu nhanh theo nuoc dan dau va nha van hanh lon."""

    def __init__(self, bo: BoPhanTich) -> None:
        """Khoi tao voi ten tep h2_co_cau_ac_dc.

        Tham so:
            bo: Doi tuong BoPhanTich.
        """
        super().__init__("h2_co_cau_ac_dc", bo)

    def ve(self, bang: pd.DataFrame) -> Figure:
        """Ve cot xep chong 100% cho nuoc dan dau va nha van hanh lon, khong dung banh.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Figure gom hai truc.
        """
        tq = self._bo.quoc_gia.chay(bang)
        top_nuoc = tq[tq["du_dieu_kien"].astype(bool)].nlargest(
            self._bo.top_n, "so_dau_sac"
        )
        nuoc = self._bo.co_cau_nuoc.chay(bang)
        nuoc = nuoc[nuoc["iso3"].isin(top_nuoc["iso3"])]
        nvh = self._bo.co_cau_nha_van_hanh.chay(bang).head(self._bo.top_n)

        hinh = Figure(figsize=(11.5, 5.2))
        cac_truc = hinh.subplots(1, 2)
        cac_phan = (
            (nuoc, "iso3", "Nước dẫn đầu"),
            (nvh, "nha_van_hanh", "Nhà vận hành lớn"),
        )

        tay_cam, nhan_legend = [], []
        for truc, (du_lieu, cot, tieu_de) in zip(cac_truc, cac_phan):
            du_lieu = du_lieu.dropna(subset=list(PhanTichCoCau.COT_TY_LE))
            if du_lieu.empty:
                self._trong(truc)
                continue

            du_lieu = du_lieu.iloc[::-1]
            nhan = [str(x) for x in du_lieu[cot]]
            trai = pd.Series(0.0, index=du_lieu.index)

            for nhom, cot_ty_le in zip(NHOM_SAC, PhanTichCoCau.COT_TY_LE):
                gia_tri = list(du_lieu[cot_ty_le])
                thanh = truc.barh(
                    nhan,
                    gia_tri,
                    left=list(trai),
                    color=MAU_NHOM_SAC[nhom],
                    edgecolor="white",
                    linewidth=0.6,
                    label=NHAN_NHOM_SAC[nhom],
                )
                nhan_phan_tram = [f"{v:.0f}%" if v >= 8 else "" for v in gia_tri]
                truc.bar_label(
                    thanh,
                    labels=nhan_phan_tram,
                    label_type="center",
                    color="white",
                    fontsize=8,
                    fontweight="bold",
                )
                trai = trai + du_lieu[cot_ty_le]

            if not tay_cam:
                tay_cam, nhan_legend = truc.get_legend_handles_labels()

            truc.set_xlim(0, 100)
            truc.set_xlabel("Tỷ trọng đầu sạc (%)")
            truc.set_title(tieu_de, pad=10)
            truc.spines["top"].set_visible(False)
            truc.spines["right"].set_visible(False)

        hinh.suptitle(
            "Cơ cấu đầu sạc theo công suất (tính theo số đầu sạc)",
            fontsize=13,
            y=0.97,
        )
        if tay_cam:
            hinh.legend(
                tay_cam,
                nhan_legend,
                loc="upper center",
                bbox_to_anchor=(0.5, 0.91),
                ncol=len(NHOM_SAC),
                frameon=False,
                fontsize=9,
            )
        hinh.tight_layout(rect=[0, 0, 1, 0.85])
        return hinh


class BieuDoPhatThaiMatDo(BieuDoPhanTich):
    """Phan tan cuong do phat thai va mat do dau sac, to mau theo nhom thu nhap."""

    MOC_THU_NHAP = (1145.0, 4515.0, 14005.0)

    def __init__(self, bo: BoPhanTich) -> None:
        """Khoi tao voi ten tep h3_phat_thai_mat_do.

        Tham so:
            bo: Doi tuong BoPhanTich.
        """
        super().__init__("h3_phat_thai_mat_do", bo)

    @classmethod
    def _phan_nhom_thu_nhap(cls, gdp_dau_nguoi: pd.Series) -> pd.Series:
        """Chia nhom thu nhap theo nguong GDP dau nguoi (USD)."""
        thap, tb_thap, tb_cao = cls.MOC_THU_NHAP
        nhan = [nhom for nhom, _, _ in NHOM_THU_NHAP]
        return pd.cut(
            gdp_dau_nguoi,
            bins=[-float("inf"), thap, tb_thap, tb_cao, float("inf")],
            labels=nhan,
        ).astype("string")

    def ve(self, bang: pd.DataFrame) -> Figure:
        """Ve moi nuoc mot diem; truc tung log; ASEAN la hinh thoi co vien den.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Figure gom mot truc; nuoc co mat do bang 0 khong ve duoc tren truc log
            va duoc ghi so luong trong chu thich truc x.
        """
        tq = self._bo.quoc_gia.chay(bang)
        tq = tq[tq["du_dieu_kien"].astype(bool)].dropna(
            subset=["dau_sac_tren_100k_dan", "phat_thai"]
        )
        so_khong = int((tq["dau_sac_tren_100k_dan"] <= 0).sum())
        tq = tq[tq["dau_sac_tren_100k_dan"] > 0].copy()
        hinh = Figure(figsize=(8, 5.5))
        truc = hinh.subplots()
        if tq.empty:
            self._trong(truc)
            return hinh
        tq["nhom_thu_nhap"] = self._phan_nhom_thu_nhap(tq["gdp_dau_nguoi_usd"])
        for nhom, nhan, mau in NHOM_THU_NHAP:
            phan = tq[(tq["nhom_thu_nhap"] == nhom) & ~tq["la_asean"].astype(bool)]
            truc.scatter(
                phan["phat_thai"],
                phan["dau_sac_tren_100k_dan"],
                color=mau,
                s=36,
                alpha=0.8,
                label=nhan,
            )
        asean = tq[tq["la_asean"].astype(bool)]
        mau_nhom = {nhom: mau for nhom, _, mau in NHOM_THU_NHAP}
        truc.scatter(
            asean["phat_thai"],
            asean["dau_sac_tren_100k_dan"],
            marker="D",
            s=70,
            c=[mau_nhom.get(str(n), "#888888") for n in asean["nhom_thu_nhap"]],
            edgecolors="black",
            linewidths=1.2,
            label="ASEAN (viền đen)",
        )
        for _, dong in asean.iterrows():
            truc.annotate(
                str(dong["iso3"]),
                (dong["phat_thai"], dong["dau_sac_tren_100k_dan"]),
                fontsize=7,
                xytext=(4, 4),
                textcoords="offset points",
            )
        truc.set_yscale("log")
        truc.set_xlabel("Cường độ phát thải lưới điện (gCO₂e/kWh)")
        truc.set_ylabel("Đầu sạc / 100 nghìn dân (thang log)")
        truc.set_title(
            "Mối tương quan giữa cường độ phát thải lưới điện và mật độ đầu sạc xe điện"
        )
        if so_khong:
            truc.text(
                0.01,
                0.01,
                f"Không vẽ {so_khong} nước có mật độ bằng 0",
                transform=truc.transAxes,
                fontsize=7,
            )
        truc.grid(True, linestyle="--", linewidth=0.7, alpha=0.35, color="gray")
        truc.legend(fontsize=8, title="Nhóm thu nhập")
        return hinh


class BieuDoPhatThaiGiaQuyen(BieuDoPhanTich):
    """Phat thai binh quan gia quyen cua dau sac moi theo nam."""

    def __init__(self, bo: BoPhanTich) -> None:
        """Khoi tao voi ten tep h4_phat_thai_gia_quyen.

        Tham so:
            bo: Doi tuong BoPhanTich.
        """
        super().__init__("h4_phat_thai_gia_quyen", bo)

    def ve(self, bang: pd.DataFrame) -> Figure:
        """Ve hai duong toan cau va ASEAN, truc tung bat dau tu 0.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Figure gom mot truc.
        """
        theo_nam = self._bo.gia_quyen.chay(bang)
        hinh = Figure(figsize=(8, 4.5))
        truc = hinh.subplots()
        if theo_nam.empty:
            self._trong(truc)
            return hinh
        cac_duong = (
            ("phat_thai_toan_cau_gco2_kwh", "Toàn cầu"),
            ("phat_thai_asean_gco2_kwh", "ASEAN"),
        )
        for cot, nhan in cac_duong:
            truc.plot(theo_nam["nam_ghi_nhan"], theo_nam[cot], marker="o", label=nhan)
        truc.set_ylim(bottom=0)
        truc.set_xlabel("Năm ghi nhận")
        truc.set_ylabel("gCO₂e/kWh")
        truc.set_title("Phát thải lưới điện bình quân gia quyền của đầu sạc mới")
        truc.grid(axis="y", linestyle="--", linewidth=0.7, alpha=0.35)
        truc.legend()
        return hinh


class BieuDoPhanRa(BieuDoPhanTich):
    """Phan ra thay doi phat thai gia quyen: hieu ung co cau, hieu ung luoi, phan du."""

    def __init__(self, bo: BoPhanTich) -> None:
        """Khoi tao voi ten tep h5_phan_ra.

        Tham so:
            bo: Doi tuong BoPhanTich.
        """
        super().__init__("h5_phan_ra", bo)

    def ve(self, bang: pd.DataFrame) -> Figure:
        """Ve ba cot co dau quanh 0 va ghi gia tri len moi cot.

        Tham so:
            bang: Bang rong tu lam_sach.

        Tra ve:
            Figure gom mot truc.
        """
        tong = self._bo.phan_ra.tong(bang)
        hinh = Figure(figsize=(7, 4.5))
        truc = hinh.subplots()
        if not tong:
            self._trong(truc)
            return hinh
        (a0, a1), (b0, b1) = self._bo.phan_ra.giai_doan
        gia_tri = [tong["co_cau"], tong["luoi"], tong["phan_du"]]
        mau = ["#B8312F" if v > 0 else "#4C78A8" for v in gia_tri]
        cot = truc.bar(
            ["Hiệu ứng cơ cấu nước", "Hiệu ứng lưới tự sạch", "Phần dư"],
            gia_tri,
            color=mau,
        )
        truc.bar_label(cot, fmt="%+.1f", padding=3)
        truc.set_ylim(bottom=min(gia_tri) * 1.1, top=max(gia_tri) * 2)
        truc.axhline(0, color="black", linewidth=0.8)
        truc.set_ylabel("gCO₂e/kWh (dương: tăng phát thải)")
        truc.set_title(
            f"Phân rã ΔE = {tong['thay_doi']:+.1f} gCO₂e/kWh, {a0}-{a1} → {b0}-{b1}"
        )
        truc.grid(axis="y", linestyle="--", linewidth=0.7, alpha=0.35)
        return hinh


class BoBieuDo:
    """Danh sach cac bieu do cua du an, ve va luu tat ca mot luot."""

    def __init__(self, cac_bieu_do: list[BieuDo]) -> None:
        """Khoi tao voi danh sach bieu do.

        Tham so:
            cac_bieu_do: Cac doi tuong BieuDo, ve theo thu tu.
        """
        self._cac_bieu_do = list(cac_bieu_do)

    @classmethod
    def mac_dinh(cls, ch: CauHinh) -> "BoBieuDo":
        """Tao bo nam bieu do cua du an.

        Tham so:
            ch: Cau hinh da doc tu cau_hinh.yaml.

        Tra ve:
            Doi tuong BoBieuDo gom nam bieu do h1 den h5.

        Ngoai le:
            LoiCauHinh: Thieu khoa trong nhanh phan_tich.
        """
        bo = BoPhanTich.mac_dinh(ch)
        return cls(
            [
                BieuDoXepHang(bo),
                BieuDoCoCau(bo),
                BieuDoPhatThaiMatDo(bo),
                BieuDoPhatThaiGiaQuyen(bo),
                BieuDoPhanRa(bo),
            ]
        )

    def __len__(self) -> int:
        """So bieu do trong bo.

        Tra ve:
            So bieu do.
        """
        return len(self._cac_bieu_do)

    def ve_tat_ca(self, bang: pd.DataFrame, thu_muc_ra: Path) -> list[Path]:
        """Ve va luu tung bieu do; bang rong thi khong ghi gi.

        Tham so:
            bang: Bang rong tu lam_sach.
            thu_muc_ra: Thu muc ghi cac tep png.

        Tra ve:
            Danh sach duong dan png da ghi, rong neu bang rong.

        Ngoai le:
            LoiThieuCot: Bang thieu cot ma mot bieu do can.
        """
        if bang.empty:
            return []
        return [bd.luu_hinh(bang, Path(thu_muc_ra)) for bd in self._cac_bieu_do]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve nam bieu do cua du an va luu thanh png.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc ghi tep, duoc tao neu chua co.

    Tra ve:
        Danh sach duong dan cac tep png da ghi, rong neu df rong.

    Ngoai le:
        LoiThieuCot: khi df thieu cot ma mot bieu do can.
        LoiCauHinh: khi cau_hinh.yaml thieu khoa can thiet.
    """
    for cot in COT_RONG:
        if cot not in df.columns:
            raise LoiThieuCot("bang sach", cot)
    if df.empty:
        return []
    ch = CauHinh.tu_tep(Path(TEP_CAU_HINH))
    return BoBieuDo.mac_dinh(ch).ve_tat_ca(df, Path(thu_muc_ra))
