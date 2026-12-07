"""Lớp cơ sở: Exception của dự án, lớp trừu tượng NguonDuLieu va lớp KhoKetQua."""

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
    """Exception gốc của dự án."""


class LoiCauHinh(LoiDuAn):
    """Tệp cấu hình thiếu khóa hoặc sai kiểu."""


class LoiNapDuLieu(LoiDuAn):
    """Không đọc được tệp nguồn."""


class LoiThieuCot(LoiNapDuLieu):
    """Tệp nguồn thiếu cột bắt buộc."""

    def __init__(self, tep: str, cot: str) -> None:
        super().__init__(f"Tep {tep} thieu cot bat buoc: {cot}")
        self.tep = tep
        self.cot = cot


class LoiKhoaKhongKhop(LoiDuAn):
    """Khóa ghép (iso3, nam) không khớp giữa các nguồn."""


class NguonDuLieu(ABC):
    """Lớp trừu tượng cho một nguồn dữ liệu thô."""

    TEN_NGUON: str = ""

    def __init__(self, thu_muc_tho: Path) -> None:
        self._thu_muc_tho = Path(thu_muc_tho)

    @property
    def ten_nguon(self) -> str:
        """Trả về nhãn nguồn ghi vào cột 'nguon'."""
        return self.TEN_NGUON

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc nguồn và trả về bảng theo COT_XEP_CHONG."""

    @staticmethod
    def chuan_cot(bang: pd.DataFrame) -> pd.DataFrame:
        """Sắp bảng về đúng các cột trong COT_XEP_CHONG."""
        return bang.reindex(columns=COT_XEP_CHONG)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(thu_muc_tho={str(self._thu_muc_tho)!r})"
