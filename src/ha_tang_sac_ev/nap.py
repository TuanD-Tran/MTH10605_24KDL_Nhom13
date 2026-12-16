"""Ba lop nap du lieu tho: NapOCM, NapEmber, NapWorldBank."""

import gzip
import json
import logging
import time
from collections.abc import Iterator
from pathlib import Path

import pandas as pd

from .lop_co_so import LoiNapDuLieu, LoiThieuCot, NguonDuLieu

NHAT_KY = logging.getLogger(__name__)


class NapOCM(NguonDuLieu):
    """Doc moi dong cua poi.jsonl.gz va tra ve bang xep chong."""

    TEN_NGUON = "ocm"
    TEP = Path("ocm") / "poi.jsonl.gz"
    DIEM_MOI_KHOI = 20000

    def doc(self) -> pd.DataFrame:
        """Doc toan bo diem sac, mot dong moi dau noi.

        Tra ve:
            DataFrame theo COT_XEP_CHONG, cot nguon la ocm.

        Ngoai le:
            LoiThieuCot: Mot dong thieu khoa iso2 hoac poi.
            LoiNapDuLieu: Tep khong mo duoc hoac mot dong JSON hong.
        """
        bat_dau = time.perf_counter()
        duong_dan = self._thu_muc_tho / self.TEP
        cac_khoi: list[pd.DataFrame] = []
        hien_tai: list[dict] = []

        try:
            with gzip.open(duong_dan, "rt", encoding="utf-8") as tep:
                for so_dong, dong in enumerate(tep, start=1):
                    hien_tai.extend(self.tach_dau_noi(self._doc_dong(dong, so_dong)))
                    if so_dong % self.DIEM_MOI_KHOI == 0:
                        cac_khoi.append(pd.DataFrame(hien_tai))
                        hien_tai = []
        except (OSError, EOFError) as loi:
            raise LoiNapDuLieu(f"Khong doc duoc tep {duong_dan}: {loi}") from loi

        if hien_tai:
            cac_khoi.append(pd.DataFrame(hien_tai))
        bang = pd.concat(cac_khoi, ignore_index=True) if cac_khoi else pd.DataFrame()
        bang["nguon"] = self.ten_nguon
        NHAT_KY.info(
            "NapOCM: %d dong trong %.1f giay", len(bang), time.perf_counter() - bat_dau
        )
        return self.chuan_cot(bang)

    @staticmethod
    def _doc_dong(dong: str, so_dong: int) -> dict:
        """Giai ma mot dong JSON, bao so dong khi hong.

        Tham so:
            dong: Chuoi JSON tho cua mot dong trong tep.
            so_dong: So thu tu cua dong dang doc (bat dau tu 1).

        Tra ve:
            Doi tuong dict chua du lieu da giai ma tu dong JSON.

        Ngoai le:
            LoiNapDuLieu: Khi dong khong dung dinh dang JSON.
        """
        try:
            return json.loads(dong)
        except json.JSONDecodeError as loi:
            raise LoiNapDuLieu(f"{NapOCM.TEP} dong {so_dong}: JSON hong") from loi

    @staticmethod
    def tach_dau_noi(ban_ghi: dict) -> list[dict]:
        """Chuyen mot diem sac thanh cac dong.

        Tham so:
            ban_ghi: Mot dong da giai ma, co khoa iso2 va poi.

        Tra ve:
            Danh sach dong, moi dong la mot dict.

        Ngoai le:
            LoiThieuCot: Thieu khoa iso2 hoac poi.
        """
        for khoa in ("iso2", "poi"):
            if khoa not in ban_ghi:
                raise LoiThieuCot(str(NapOCM.TEP), khoa)

        poi = ban_ghi["poi"]
        thong_tin_chung = {
            "ma_quoc_gia": ban_ghi["iso2"],
            "poi_id": poi.get("ID"),
            "ngay_tao": poi.get("DateCreated"),
            "nha_van_hanh": poi.get("OperatorID"),
        }
        dau_noi = poi.get("Connections") or [{}]
        return [
            {
                **thong_tin_chung,
                "loai_dong_dien": c.get("CurrentTypeID"),
                "cong_suat_kw": c.get("PowerKW"),
                "so_dau_sac": c.get("Quantity"),
            }
            for c in dau_noi
        ]