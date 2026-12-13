"""Doc va kiem tra tep cau_hinh.yaml."""

from pathlib import Path

import yaml

from .lop_co_so import LoiCauHinh


class CauHinh:
    """Luu tru noi dung cau_hinh.yaml va tra ve duong dan da kiem tra.

    Thuoc tinh lop:
        KHOA_BAT_BUOC: Bo cac khoa phai co trong tep cau hinh.
    """

    KHOA_BAT_BUOC = ("seed", "duong_dan", "nguon", "phan_tich")

    def __init__(self, du_lieu: dict) -> None:
        """Khoi tao doi tuong cau hinh tu tu dien du lieu da nap.

        Tham so:
            du_lieu: Tu dien chua toan bo cac thiet lap cau hinh cua du an.
        """
        self._du_lieu = du_lieu

    @classmethod
    def tu_tep(cls, tep: Path) -> "CauHinh":
        """Doc tep yaml va kiem tra cac khoa bat buoc.

        Tham so:
            tep: Duong dan toi cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh.

        Ngoai le:
            LoiCauHinh: Khong doc duoc tep hoac thieu khoa.
        """
        try:
            with open(tep, encoding="utf-8") as file:
                du_lieu = yaml.safe_load(file)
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
        """Tra ve gia tri hat giong ngau nhien dung cho tinh tai lap.

        Tra ve:
            So nguyen hat giong ngau nhien.
        """
        return int(self._du_lieu["seed"])

    @property
    def thu_muc_tho(self) -> Path:
        """Tra ve duong dan thu muc chua du lieu tho ban dau.

        Tra ve:
            Duong dan toi thu muc du lieu tho.
        """
        return Path(self._du_lieu["duong_dan"]["raw"])

    @property
    def thu_muc_ngoai(self) -> Path:
        """Tra ve duong dan thu muc chua du lieu tham chieu ben ngoai.

        Tra ve:
            Duong dan toi thu muc du lieu ngoai.
        """
        return Path(self._du_lieu["duong_dan"]["external"])

    @property
    def thu_muc_tam(self) -> Path:
        """Tra ve duong dan thu muc chua du lieu trung gian.

        Tra ve:
            Duong dan toi thu muc du lieu trung gian.
        """
        return Path(self._du_lieu["duong_dan"]["interim"])

    @property
    def thu_muc_da_xu_ly(self) -> Path:
        """Tra ve duong dan thu muc chua du lieu sach da qua xu ly.

        Tra ve:
            Duong dan toi thu muc du lieu da xu ly.
        """
        return Path(self._du_lieu["duong_dan"]["processed"])

    @property
    def thu_muc_ket_qua(self) -> Path:
        """Tra ve duong dan thu muc xuat cac bang bieu va ket qua phan tich.

        Tra ve:
            Duong dan toi thu muc ket qua.
        """
        return Path(self._du_lieu["duong_dan"]["ket_qua"])

    @property
    def nguon(self) -> dict:
        """Tra ve tu dien cau hinh chi tiet cho tung nguon du lieu dau vao.

        Tra ve:
            Tu dien chua ten tep va thong so cua cac nguon du lieu.
        """
        return self._du_lieu["nguon"]

    @property
    def phan_tich(self) -> dict:
        """Tra ve tu dien chua cac tham so phuc vu buoc phan tich va thong ke.

        Tra ve:
           Tu dien chua cac tham so phan tich.
        """
        return self._du_lieu["phan_tich"]
