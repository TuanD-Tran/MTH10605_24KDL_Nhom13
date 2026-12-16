"""Goi phan tich ha tang sac xe dien va phat thai luoi dien."""

from pathlib import Path

import pandas as pd

from .bieu_do import ve_bieu_do
from .lam_sach import lam_sach, thong_ke_lam_sach
from .nap import BoNap
from .phan_tich import tong_hop, tra_loi_cau_hoi

__all__ = [
    "lam_sach",
    "nap_du_lieu",
    "thong_ke_lam_sach",
    "tong_hop",
    "tra_loi_cau_hoi",
    "ve_bieu_do",
]


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc ba nguon tho va xep chong thanh mot bang.

    Tham so:
        duong_dan: Thu muc chua ocm/, ember/ va worldbank/.

    Tra ve:
        DataFrame xep chong, cot nguon nhan ocm, ember hoac wb.

    Ngoai le:
        LoiThieuCot: Tep nguon thieu cot bat buoc.
        LoiNapDuLieu: Khong doc duoc tep nguon.
    """
    return BoNap.mac_dinh(Path(duong_dan)).doc_tat_ca()
