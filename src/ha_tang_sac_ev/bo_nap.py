"""Gom cac nguon tho thanh mot bang xep chong."""

from collections.abc import Iterator
from pathlib import Path

import pandas as pd

from src.ha_tang_sac_ev.lop_co_so import NguonDuLieu
from src.ha_tang_sac_ev.nap import NapEmber, NapOCM, NapWorldBank


class BoNap:
    """Luu tru danh sach nguon va doc tat ca mot luot."""

    def __init__(self, cac_nguon: list[NguonDuLieu]) -> None:
        """Khoi tao doi tuong BoNap voi danh sach cac nguon du lieu.

        Tham so:
            cac_nguon: Danh sach cac doi tuong NguonDuLieu can quan ly.
        """
        self._cac_nguon = list(cac_nguon)

    @classmethod
    def mac_dinh(cls, thu_muc_tho: Path) -> "BoNap":
        """Tao bo nap voi ba nguon cua du an.

        Tham so:
            thu_muc_tho: thu muc chua ocm/, ember/, worldbank/.

        Tra ve:
            Doi tuong BoNap.
        """
        goc = Path(thu_muc_tho)
        return cls([NapOCM(goc), NapEmber(goc), NapWorldBank(goc)])

    def __len__(self) -> int:
        """Tra ve so luong nguon du lieu hien co trong bo nap.

        Tra ve:
            So luong nguon.
        """
        return len(self._cac_nguon)

    def __iter__(self) -> Iterator[NguonDuLieu]:
        """Tra ve iterator de duyet qua tung nguon du lieu.

        Tra ve:
            Iterator chua cac doi tuong NguonDuLieu.
        """
        return iter(self._cac_nguon)

    def doc_tat_ca(self) -> pd.DataFrame:
        """Doc tung nguon va xep chong thanh mot bang.

        Tra ve:
            DataFrame theo COT_XEP_CHONG.

        Ngoai le:
            LoiNapDuLieu: Mot nguon khong doc duoc.
        """
        cac_bang = [nguon.doc() for nguon in self._cac_nguon]
        return pd.concat(cac_bang, ignore_index=True)
