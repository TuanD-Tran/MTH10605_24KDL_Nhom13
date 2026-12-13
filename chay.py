"""Diem vao dong lenh cua du an."""

import argparse
import logging
import sys
from pathlib import Path

from src.ha_tang_sac_ev import nap_du_lieu
from src.ha_tang_sac_ev.cau_hinh import CauHinh
from src.ha_tang_sac_ev.lop_co_so import KhoKetQua, LoiDuAn

logger = logging.getLogger(__name__)
GIAI_DOAN = ["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"]


def doc_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Doc tham so dong lenh.

    Tham so:
        Danh sach tham so, None thi lay tu sys.argv.

    Tra ve:
        Namespace co giai_doan va cau_hinh.
    """
    bo_doc = argparse.ArgumentParser(
        description="Ha tang sac xe dien va phat thai luoi dien. Goc nhin ASEAN"
    )
    bo_doc.add_argument("--giai-doan", choices=GIAI_DOAN, default="tat-ca")
    bo_doc.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return bo_doc.parse_args(argv)


def cau_hinh_nhat_ky(thu_muc_ket_qua: Path) -> None:
    """Thiet lap he thong ghi nhat ky hoat dong ra tep ket_qua/nhat_ky.log.

    Tham so:
        thu_muc_ket_qua: Duong dan thu muc luu tru tep nhat ky.
    """
    thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=thu_muc_ket_qua / "nhat_ky.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        encoding="utf-8",
    )


def chay_nap_du_lieu(cau_hinh: CauHinh) -> None:
    """Thuc thi giai doan nap du lieu va luu ket qua ra tep CSV trung gian.

    Tham so:
        cau_hinh: Doi tuong CauHinh chua thong tin duong dan thu muc du lieu.
    """
    bang = nap_du_lieu(cau_hinh.thu_muc_tho)
    KhoKetQua(cau_hinh.thu_muc_interim).ghi_bang_nap(bang)
    logger.info("Nap: %d dong", len(bang))
    print("[Xong] Nap")


def main(argv: list[str] | None = None) -> int:
    """Dieu phoi thuc thi giai doan duoc chon tu dong lenh.

    Tham so:
        argv: Danh sach tham so dong lenh, mac dinh None de lay tu sys.argv.

    Tra ve:
        Ma thoat chuong trinh (0 neu thanh cong, 1 neu gap loi du an).
    """
    tham_so = doc_tham_so(argv)
    try:
        cau_hinh = CauHinh.tu_tep(Path(tham_so.cau_hinh))
        cau_hinh_nhat_ky(cau_hinh.thu_muc_ket_qua)
        if tham_so.giai_doan in ("nap", "tat-ca"):
            chay_nap_du_lieu(cau_hinh)
    except LoiDuAn as loi:
        logger.error("%s", loi)
        print(f"Loi: {loi}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

# git commit -m "Them chay.py khung argparse voi nam giai doan va logging"
