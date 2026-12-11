"""Ba lớp nạp dữ liệu thô: NapOCM, NapEmber, NapWorldBank."""

import gzip
import json
import logging
from pathlib import Path

import pandas as pd

from src.ha_tang_sac_ev.lop_co_so import LoiNapDuLieu, LoiThieuCot, NguonDuLieu

NHAT_KY = logging.getLogger(__name__)


class NapOCM(NguonDuLieu):
    """Đọc mỗi dòng của poi.jsonl.gz và trả về bảng xếp chồng."""

    TEN_NGUON = "ocm"
    TEP = Path("ocm") / "poi.jsonl.gz"
    DIEM_MOI_KHOI = 20000

    def doc(self) -> pd.DataFrame:
        """Đọc toàn bộ điểm sạc, một dòng mỗi đầu nối.

        Trả về:
            DataFrame theo COT_XEP_CHONG, cột nguồn là ocm.

        Ngọai lệ:
            LoiThieuCot: Một dòng thiếu khóa iso2 hoặc poi.
            LoiNapDuLieu: Tệp không mở được hoặc một dòng JSON hỏng.
        """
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
        return self.chuan_cot(bang)

    @staticmethod
    def _doc_dong(dong: str, so_dong: int) -> dict:
        """Giải mã một dòng JSON, báo số dòng khi hỏng.

        Tham số:
            dong: Chuỗi JSON thô của một dòng trong tệp.
            so_dong: Số thứ tự của dòng đang đọc (bắt đầu từ 1).

        Trả về:
            Đối tượng dict chứa dữ liệu đã giải mã từ dòng JSON.

        Ngoại lệ:
            LoiNapDuLieu: Khi dòng không đúng định dạng JSON.
        """
        try:
            return json.loads(dong)
        except json.JSONDecodeError as loi:
            raise LoiNapDuLieu(f"{NapOCM.TEP} dong {so_dong}: JSON hong") from loi

    @staticmethod
    def tach_dau_noi(ban_ghi: dict) -> list[dict]:
        """Chuyển một điểm sạc thành các dòng.

        Tham số:
            ban_ghi: Một dòng đã giải mã, có khóa iso2 và poi.

        Trả về:
            Danh sách dòng, mỗi dòng là một dict.

        Ngoại lệ:
            LoiThieuCot: Thiếu khóa iso2 hoặc poi.
        """
        for khoa in ("iso2", "poi"):
            if khoa not in ban_ghi:
                raise LoiThieuCot(str(NapOCM.TEP), khoa)
        poi = ban_ghi["poi"]
        return [
            {
                "ma_quoc_gia": ban_ghi["iso2"],
                "poi_id": poi.get("ID"),
                "ngay_tao": poi.get("DateCreated"),
            }
        ]
