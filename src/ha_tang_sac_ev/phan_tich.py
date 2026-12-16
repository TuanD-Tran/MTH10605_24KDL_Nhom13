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
