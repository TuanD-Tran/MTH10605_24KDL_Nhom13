"""Lớp cơ sở: Exception của dự án, lớp trừu tượng NguonDuLieu va lớp KhoKetQua."""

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
