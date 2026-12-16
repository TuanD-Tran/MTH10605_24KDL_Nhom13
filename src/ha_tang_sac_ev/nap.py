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


class NapEmber(NguonDuLieu):
    """Doc cac tep csv Ember va luu tru ba chi tieu cua do an."""

    TEN_NGUON = "ember"
    THU_MUC = "ember"
    COT_BAT_BUOC = (
        "ISO 3 code",
        "Year",
        "Area type",
        "Electricity source",
        "Share of generation (%)",
        "Emissions intensity (gCO2e/kWh)",
    )
    NGUON_TAI_TAO = "Renewables"
    NGUON_THAN = "Coal"
    NGUON_TONG = "Total generation"
    CHI_TIEU = (
        (NGUON_TAI_TAO, "Share of generation (%)", "ti_trong_tai_tao_pct"),
        (NGUON_THAN, "Share of generation (%)", "ti_trong_than_pct"),
        (NGUON_TONG, "Emissions intensity (gCO2e/kWh)", "phat_thai_gco2_kwh"),
    )
    LOAI_QUOC_GIA = "Country or economy"

    def doc(self) -> pd.DataFrame:
        """Doc moi tep csv trong ember/, giu ba chi tieu va xep chong.

        Tra ve:
            DataFrame theo COT_XEP_CHONG, cot nguon la ember.

        Ngoai le:
            LoiThieuCot: Tep thieu mot cot trong COT_BAT_BUOC.
            LoiNapDuLieu: Khong co tep csv hoac khong doc duoc tep.
        """
        thu_muc = self._thu_muc_tho / self.THU_MUC
        cac_tep = sorted(thu_muc.glob("*.csv"))
        if not cac_tep:
            raise LoiNapDuLieu(f"Khong co tep csv trong {thu_muc}")
        bang = pd.concat([self._doc_tep(tep) for tep in cac_tep], ignore_index=True)
        bang["nguon"] = self.ten_nguon
        return self.chuan_cot(bang)

    def _doc_tep(self, tep: Path) -> pd.DataFrame:
        """Doc mot tep csv, kiem tra cot bat buoc va trich xuat cac chi tieu.

        Tham so:
            tep: Duong dan den tep csv can doc.

        Tra ve:
            DataFrame gom cac cot ma_quoc_gia, nam, chi_tieu, gia_tri
            da duoc loc theo LOAI_QUOC_GIA va CHI_TIEU.

        Ngoai le:
            LoiNapDuLieu: khong doc duoc tep do loi he thong, ma hoa hoac dinh dang.
            LoiThieuCot: tep thieu mot cot trong COT_BAT_BUOC.
        """
        try:
            bang = pd.read_csv(
                tep, dtype=str, keep_default_na=False, na_values=[""], encoding="utf-8"
            )
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as loi:
            raise LoiNapDuLieu(f"Khong doc duoc tep {tep.name}: {loi}") from loi

        for cot in self.COT_BAT_BUOC:
            if cot not in bang.columns:
                raise LoiThieuCot(tep.name, cot)

        bang = bang[bang["Area type"] == self.LOAI_QUOC_GIA]
        cac_khoi = []
        for nguon, cot_gia_tri, chi_tieu in self.CHI_TIEU:
            khoi = bang[bang["Electricity source"] == nguon]
            cac_khoi.append(
                pd.DataFrame(
                    {
                        "ma_quoc_gia": khoi["ISO 3 code"],
                        "nam": khoi["Year"],
                        "chi_tieu": chi_tieu,
                        "gia_tri": khoi[cot_gia_tri],
                    }
                )
            )
        return pd.concat(cac_khoi, ignore_index=True)


class NapWorldBank(NguonDuLieu):
    """Doc cac trang JSON phan trang cua World Bank API."""

    TEN_NGUON = "wb"
    THU_MUC = "worldbank"
    MAU_TEP = "*_trang*.json"

    def doc(self) -> pd.DataFrame:
        """Doc moi trang JSON trong worldbank/ va xep chong.

        Tra ve:
            DataFrame theo COT_XEP_CHONG, cot nguon la wb.

        Ngoai le:
            LoiThieuCot: Mot ban ghi thieu khoa bat buoc.
            LoiNapDuLieu: Khong co tep, tep hong hoac tep khong co ban ghi.
        """
        thu_muc = self._thu_muc_tho / self.THU_MUC
        cac_tep = sorted(thu_muc.glob(self.MAU_TEP))

        if not cac_tep:
            raise LoiNapDuLieu(f"Khong co trang json trong {thu_muc}")

        cac_dong: list[dict] = []
        for tep in cac_tep:
            cac_dong.extend(self._doc_trang(tep))
        bang = pd.DataFrame(cac_dong)
        bang["nguon"] = self.ten_nguon
        return self.chuan_cot(bang)

    @staticmethod
    def _doc_trang(tep: Path) -> list[dict]:
        """Doc mot trang JSON World Bank va tra ve danh sach ban ghi chuan hoa.

        Tham so:
            tep: Duong dan den tep JSON mot trang cua World Bank.

        Tra ve:
            Danh sach tu dien gom ma_quoc_gia, nam, chi_tieu, gia_tri.

        Ngoai le:
            LoiNapDuLieu: Khi tep khong mo duoc, JSON hong hoac sai cau truc.
            LoiThieuCot: Khi ban ghi thieu khoa country, date, indicator hoac value.
        """
        try:
            with open(tep, encoding="utf-8") as f:
                noi_dung = json.load(f)
        except (OSError, json.JSONDecodeError) as loi:
            raise LoiNapDuLieu(f"Khong doc duoc tep {tep.name}: {loi}") from loi
        if (
            not isinstance(noi_dung, list)
            or len(noi_dung) < 2
            or not isinstance(noi_dung[1], list)
        ):
            raise LoiNapDuLieu(f"Tep {tep.name} khong co danh sach ban ghi")
        cac_dong = []
        for ban_ghi in noi_dung[1]:
            try:
                cac_dong.append(
                    {
                        "ma_quoc_gia": ban_ghi["country"]["id"],
                        "nam": ban_ghi["date"],
                        "chi_tieu": ban_ghi["indicator"]["id"],
                        "gia_tri": ban_ghi["value"],
                    }
                )
            except KeyError as loi:
                raise LoiThieuCot(tep.name, str(loi.args[0])) from loi
        return cac_dong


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
        NHAT_KY.info("Bat dau nap %d nguon du lieu", len(self))
        cac_bang = [nguon.doc() for nguon in self]
        return pd.concat(cac_bang, ignore_index=True)
