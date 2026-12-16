"""Cac lop ve bieu do, moi lop mot hinh."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import LoiThieuCot
from .phan_tich import COT_RONG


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
        hinh.suptitle("Top nước theo đầu sạc ghi nhận (cam: ASEAN)")
        hinh.tight_layout()
        return hinh
