"""Đọc và kiểm tra tệp cau_hinh.yaml."""

from pathlib import Path

import yaml

from src.ha_tang_sac_ev.lop_co_so import LoiCauHinh


class CauHinh:
    """Giữ nội dung cau_hinh.yaml và trả về đường dẫn đã kiểm tra."""

    KHOA_BAT_BUOC = ("seed", "duong_dan", "nguon", "phan_tich")

    def __init__(self, du_lieu: dict) -> None:
        self._du_lieu = du_lieu

    @classmethod
    def tu_tep(cls, tep: Path) -> "CauHinh":
        """Đọc tệp yaml và kiểm tra các khóa bắt buộc."""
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
        return int(self._du_lieu["seed"])

    @property
    def thu_muc_tho(self) -> Path:
        return Path(self._du_lieu["duong_dan"]["raw"])

    @property
    def thu_muc_ngoai(self) -> Path:
        return Path(self._du_lieu["duong_dan"]["external"])

    @property
    def thu_muc_tam(self) -> Path:
        return Path(self._du_lieu["duong_dan"]["interim"])

    @property
    def thu_muc_da_xu_ly(self) -> Path:
        return Path(self._du_lieu["duong_dan"]["processed"])

    @property
    def thu_muc_ket_qua(self) -> Path:
        return Path(self._du_lieu["duong_dan"]["ket_qua"])

    @property
    def nguon(self) -> dict:
        return self._du_lieu["nguon"]

    @property
    def phan_tich(self) -> dict:
        return self._du_lieu["phan_tich"]
