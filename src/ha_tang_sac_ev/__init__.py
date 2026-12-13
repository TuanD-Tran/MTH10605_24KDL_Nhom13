"""Goi phan tich ha tang sac xe dien va phat thai luoi dien."""

from pathlib import Path

import pandas as pd

from .bo_nap import BoNap

__all__ = ["nap_du_lieu"]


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
