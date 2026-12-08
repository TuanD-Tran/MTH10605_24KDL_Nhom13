"""Lớp cơ sở: Exception của dự án, lớp trừu tượng NguonDuLieu và lớp KhoKetQua."""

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
    """Tệp nguồn không đọc được."""


class LoiThieuCot(LoiNapDuLieu):
    """Tệp nguồn thiếu cột bắt buộc."""

    def __init__(self, tep: str, cot: str) -> None:
        """
        Khởi tạo ngoại lệ thông báo tệp nguồn thiếu cột bắt buộc.

        Tham số:
            tep (str): Tên hoặc đường dẫn của tệp nguồn bị lỗi.
            cot (str): Tên của cột bắt buộc đang thiếu trong tệp.

        Trả về:
            None: Phương thức khởi tạo không trả về giá trị.
        """
        super().__init__(f"Tep {tep} thieu cot bat buoc: {cot}")
        self.tep = tep
        self.cot = cot


class LoiKhoaKhongKhop(LoiDuAn):
    """Khóa ghép (iso3, nam) không khớp giữa các nguồn."""


class NguonDuLieu(ABC):
    """
    Lớp trừu tượng cho một nguồn dữ liệu thô.

    Thuộc tính lớp:
        TEN_NGUON: Nhãn ghi vào cột nguồn, lớp con phải gán.
    """

    TEN_NGUON: str = ""

    def __init__(self, thu_muc_tho: Path) -> None:
        """
        Khởi tạo đối tượng với đường dẫn đến thư mục chứa dữ liệu thô.

        Tham số:
            thu_muc_tho (Path): Đường dẫn tới thư mục lưu trữ các tệp dữ liệu thô.

        Trả về:
            None: Phương thức khởi tạo không trả về giá trị.
        """
        self._thu_muc_tho = Path(thu_muc_tho)

    @property
    def ten_nguon(self) -> str:
        """
        Trả về nhãn định danh của nguồn dữ liệu để ghi vào cột 'nguon'.

        Trả về:
            str: Tên nhãn của nguồn dữ liệu.
        """
        return self.TEN_NGUON

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc nguồn dữ liệu và trả về bảng theo COT_XEP_CHONG.

        Trả về:
            DataFrame có đúng các cột trong COT_XEP_CHONG.

        Ngoại lệ:
            LoiNapDuLieu: Tệp không đọc được.
            LoiThieuCot: Tệp thiếu cột bắt buộc.
        """

    @staticmethod
    def chuan_cot(bang: pd.DataFrame) -> pd.DataFrame:
        """
        Sắp xếp và chuẩn hóa cấu trúc bảng dữ liệu theo đúng danh sách cột trong COT_XEP_CHONG.

        Tham số:
            bang (DataFrame): Bảng dữ liệu đầu vào cần chuẩn hóa cột.

        Trả về:
            DataFrame: Bảng dữ liệu mới có thứ tự và tập hợp cột khớp với COT_XEP_CHONG.
        """
        return bang.reindex(columns=COT_XEP_CHONG)

    def __repr__(self) -> str:
        """
        Trả về chuỗi biểu diễn chính thức của đối tượng phục vụ việc gỡ lỗi và hiển thị.

        Trả về:
            str: Chuỗi mô tả tên lớp kèm giá trị đường dẫn thư mục thô hiện tại.
        """
        return f"{type(self).__name__}(thu_muc_tho={str(self._thu_muc_tho)!r})"


class KhoKetQua:
    """Quản lý việc lưu trữ các bảng dữ liệu trung gian ra thư mục interim."""

    def __init__(self, thu_muc_tam: Path) -> None:
        """
        Khởi tạo đối tượng quản lý kho kết quả với đường dẫn thư mục tạm.

        Tham số:
            thu_muc_tam (Path): Đường dẫn đến thư mục lưu trữ các tệp trung gian.

        Trả về:
            None: Phương thức khởi tạo không trả về giá trị.
        """
        self._thu_muc_tam = Path(thu_muc_tam)

    def ghi_bang_nap(self, bang: pd.DataFrame) -> Path:
        """
        Ghi bảng dữ liệu đã xếp chồng ra tệp bang_nap.csv trong thư mục tạm.

        Tham số:
            bang (DataFrame): Bảng dữ liệu đã qua bước nạp và xếp chồng cần lưu trữ.

        Trả về:
            Path: Đường dẫn đầy đủ tới tệp bang_nap.csv vừa được tạo.
        """
        self._thu_muc_tam.mkdir(parents=True, exist_ok=True)
        duong_dan = self._thu_muc_tam / "bang_nap.csv"
        bang.to_csv(duong_dan, index=False, encoding="utf-8")
        return duong_dan
