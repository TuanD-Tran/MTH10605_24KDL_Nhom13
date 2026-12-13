"""Lop co so: Exception cua du an, lop truu tuong NguonDuLieu va lop KhoKetQua."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

COT_XEP_CHONG: list[str] = [
    "nguon",
    "ma_quoc_gia",
    "nam",
    "chi_tieu",
    "gia_tri",
    "poi_id",
    "ngay_tao",
    "nha_van_hanh",
    "loai_dong_dien",
    "cong_suat_kw",
    "so_dau_sac",
]


class LoiDuAn(Exception):
    """Ngoai le goc cua du an."""


class LoiCauHinh(LoiDuAn):
    """Tep cau hinh thieu khoa hoac sai kieu."""


class LoiNapDuLieu(LoiDuAn):
    """Ten nguon khong doc duoc."""


class LoiThieuCot(LoiNapDuLieu):
    """Tep nguon thieu cot bat buoc."""

    def __init__(self, tep: str, cot: str) -> None:
        """Khoi tao ngoai le thong bao tep nguon thieu cot bat buoc.

        Tham so:
            tep: Ten hoac duong dan cua tep nguon bi loi.
            cot: Ten cua cot bat buoc dang thieu trong tep nguon.
        """
        super().__init__(f"Tep {tep} thieu cot bat buoc: {cot}")
        self.tep = tep
        self.cot = cot


class LoiKhoaKhongKhop(LoiDuAn):
    """Khoa ghep (ma_quoc_gia, nam) khong khop giua cac nguon du lieu."""


class NguonDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho mot nguon du lieu tho."""

    TEN_NGUON: str = ""

    def __init__(self, thu_muc_tho: Path) -> None:
        """Khoi tao doi tuong voi duong dan den thu muc chua du lieu tho.

        Tham so:
            thu_muc_tho: Duong dan toi thu muc luu tru cac tep du lieu tho.
        """
        self._thu_muc_tho = Path(thu_muc_tho)

    @property
    def thu_muc_tho(self) -> Path:
        """Tra ve duong dan thu muc du lieu tho.

        Tra ve:
            Doi tuong Path tro toi thu muc du lieu tho.
        """
        return self._thu_muc_tho

    @property
    def ten_nguon(self) -> str:
        """Tra ve nhan dinh danh cua nguon du lieu de ghi vao cot 'nguon'.

        Tra ve:
            Chuoi ten nhan cua nguon du lieu.
        """
        return self.TEN_NGUON

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc nguon du lieu va tra ve bang theo chuan COT_XEP_CHONG.

        Tra ve:
            DataFrame co dung cac cot trong COT_XEP_CHONG.

        Ngoai le:
            LoiNapDuLieu: Khi tep nguon khong doc duoc.
            LoiThieuCot: Khi tep nguon thieu cot bat buoc.
        """

    @staticmethod
    def chuan_cot(bang: pd.DataFrame) -> pd.DataFrame:
        """Sap xep bang ve dung cac cot trong COT_XEP_CHONG.

        Tham so:
            bang: Bang cua mot nguon, da co cot nguon.

        Tra ve:
            Bang moi, cot thieu thi de trong.
        """
        return bang.reindex(columns=COT_XEP_CHONG)

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien chinh thuc cua doi tuong nguon du lieu.

        Tra ve:
            Chuoi mo ta ten lop kem duong dan thu muc tho hien tai.
        """
        return f"{type(self).__name__}(thu_muc_tho={str(self._thu_muc_tho)!r})"


class KhoKetQua:
    """Quan ly viec luu tru cac bang du lieu trung gian ra thu muc interim."""

    def __init__(self, thu_muc_tam: Path) -> None:
        """Khoi tao doi tuong quan ly kho ket qua voi duong dan thu muc tam.

        Tham so:
            thu_muc_tam: Duong dan den thu muc luu tru cac tep trung gian.
        """
        self._thu_muc_tam = Path(thu_muc_tam)

    def ghi_bang_nap(self, bang: pd.DataFrame, ten_tep: str = "bang_nap.csv") -> Path:
        """Ghi bang du lieu da xep chong ra tep CSV trong thu muc tam.

        Tham so:
            bang: Bang du lieu da qua buoc nap va xep chong can luu tru.
            ten_tep: Ten tep CSV dau ra, mac dinh la 'bang_nap.csv'.

        Tra ve:
            Duong dan day du toi tep CSV vua duoc tao.
        """
        self._thu_muc_tam.mkdir(parents=True, exist_ok=True)
        duong_dan = self._thu_muc_tam / ten_tep
        bang.to_csv(duong_dan, index=False, encoding="utf-8")
        return duong_dan

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien chinh thuc cua doi tuong kho ket qua.

        Tra ve:
            Chuoi mo ta ten lop kem duong dan thu muc tam hien tai.
        """
        return f"{type(self).__name__}(thu_muc_tam={str(self._thu_muc_tam)!r})"
