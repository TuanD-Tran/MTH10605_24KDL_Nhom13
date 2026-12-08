"""Đọc và kiểm tra tệp cau_hinh.yaml."""

from pathlib import Path

import yaml

from src.ha_tang_sac_ev.lop_co_so import LoiCauHinh


class CauHinh:
    """
    Lưu trữ nội dung cấu hình từ tệp cau_hinh.yaml và cung cấp các thuộc tính đường dẫn đã kiểm tra.

    Thuộc tính lớp:
        KHOA_BAT_BUOC: Bộ các khóa cấp cao bắt buộc phải có trong tệp cấu hình.
    """

    KHOA_BAT_BUOC = ("seed", "duong_dan", "nguon", "phan_tich")

    def __init__(self, du_lieu: dict) -> None:
        """
        Khởi tạo đối tượng cấu hình từ từ điển dữ liệu đã nạp.

        Tham số:
            du_lieu (dict): Từ điển chứa toàn bộ các thiết lập cấu hình của dự án.

        Trả về:
            None: Phương thức khởi tạo không trả về giá trị.
        """
        self._du_lieu = du_lieu

    @classmethod
    def tu_tep(cls, tep: Path) -> "CauHinh":
        """
        Đọc tệp cau_hinh.yaml và kiểm tra tính hợp lệ của các khóa bắt buộc.

        Tham số:
            tep (Path): Đường dẫn đến tệp cau_hinh.yaml cần đọc.

        Trả về:
            CauHinh: Đối tượng của lớp CauHinh chứa dữ liệu đã được xác thực.

        Ngoại lệ:
            LoiCauHinh: Tệp không đọc được, sai cú pháp YAML,
                        không phải ánh xạ khóa-giá trị hoặc thiếu khóa bắt buộc.
        """
        try:
            with open(tep, encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except (OSError, yaml.YAMLError) as loi:
            raise LoiCauHinh(f"Khong doc duoc tep cau hinh {tep}: {loi}") from loi
        if not isinstance(du_lieu, dict):
            raise LoiCauHinh(f"Tep {tep} khong phai bang khoa-gia tri")
        for khoa in cls.KHOA_BAT_BUOC:
            if khoa not in du_lieu:
                raise LoiCauHinh(f"Tep {tep} thieu khoa: {khoa}")
        return cls(du_lieu)

    @property
    def seed(self) -> int:
        """
        Trả về giá trị hạt giống ngẫu nhiên dùng cho tính tái lập.

        Trả về:
            int: Số nguyên hạt giống ngẫu nhiên.
        """
        return int(self._du_lieu["seed"])

    @property
    def thu_muc_tho(self) -> Path:
        """
        Trả về đường dẫn thư mục chứa dữ liệu thô ban đầu (raw).

        Trả về:
            Path: Đường dẫn tới thư mục dữ liệu thô.
        """
        return Path(self._du_lieu["duong_dan"]["raw"])

    @property
    def thu_muc_ngoai(self) -> Path:
        """
        Trả về đường dẫn thư mục chứa dữ liệu tham chiếu bên ngoài (external).

        Trả về:
            Path: Đường dẫn tới thư mục dữ liệu ngoài.
        """
        return Path(self._du_lieu["duong_dan"]["external"])

    @property
    def thu_muc_tam(self) -> Path:
        """
        Trả về đường dẫn thư mục lưu trữ dữ liệu trung gian (interim).

        Trả về:
            Path: Đường dẫn tới thư mục dữ liệu trung gian.
        """
        return Path(self._du_lieu["duong_dan"]["interim"])

    @property
    def thu_muc_da_xu_ly(self) -> Path:
        """
        Trả về đường dẫn thư mục chứa dữ liệu sạch đã qua xử lý (processed).

        Trả về:
            Path: Đường dẫn tới thư mục dữ liệu đã xử lý.
        """
        return Path(self._du_lieu["duong_dan"]["processed"])

    @property
    def thu_muc_ket_qua(self) -> Path:
        """
        Trả về đường dẫn thư mục xuất các bảng biểu và kết quả phân tích.

        Trả về:
            Path: Đường dẫn tới thư mục kết quả.
        """
        return Path(self._du_lieu["duong_dan"]["ket_qua"])

    @property
    def nguon(self) -> dict:
        """
        Trả về từ điển cấu hình chi tiết cho từng nguồn dữ liệu đầu vào.

        Trả về:
            dict: Từ điển chứa tên tệp và thông số của các nguồn dữ liệu.
        """
        return self._du_lieu["nguon"]

    @property
    def phan_tich(self) -> dict:
        """
        Trả về từ điển chứa các tham số phục vụ bước phân tích và thống kê.

        Trả về:
            dict: Từ điển chứa các tham số phân tích.
        """
        return self._du_lieu["phan_tich"]
