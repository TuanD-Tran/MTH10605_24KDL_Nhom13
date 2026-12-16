"""Diem vao dong lenh cua du an."""

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path

import src.ha_tang_sac_ev.lam_sach as mod_lam_sach
import numpy as np
import pandas as pd

import src.ha_tang_sac_ev.bieu_do as mod_bieu_do
import src.ha_tang_sac_ev.phan_tich as mod_phan_tich
from src.ha_tang_sac_ev.phan_tich import BoPhanTich
from src.ha_tang_sac_ev import (
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
    tong_hop,
    tra_loi_cau_hoi,
    ve_bieu_do,
)
from src.ha_tang_sac_ev.cau_hinh import CauHinh
from src.ha_tang_sac_ev.lop_co_so import KhoKetQua, LoiDuAn, LoiNapDuLieu

logger = logging.getLogger(__name__)
GIAI_DOAN = ["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"]
BANG_TONG_HOP = {
    "b1_tong_hop_theo_quoc_gia.csv": ["iso3"],
    "b2_tong_hop_theo_quoc_gia_nam.csv": ["iso3", "nam_ghi_nhan"],
    "b3_tong_hop_theo_nhom_sac.csv": ["phan_loai_sac"],
}


def doc_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Doc tham so dong lenh.

    Tham so:
        argv: Danh sach tham so, None thi lay tu sys.argv.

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
        force=True,
    )


def dat_hat_giong(seed: int) -> None:
    """Co dinh hat giong ngau nhien cho Python va NumPy de bao dam tinh tai lap.

    Tham so:
        seed: So nguyen hat giong lay tu cau_hinh.yaml.
    """
    random.seed(seed)
    np.random.seed(seed)


def dong_bo_tep_cau_hinh(tep_cau_hinh: str) -> None:
    """Dong bo duong dan tep cau hinh cho cac mo-dun goi qua giao dien cong khai.

    Tham so:
        tep_cau_hinh: Duong dan toi tep cau hinh YAML dang su dung.
    """
    mod_lam_sach.TEP_CAU_HINH = tep_cau_hinh
    mod_phan_tich.TEP_CAU_HINH = tep_cau_hinh
    mod_bieu_do.TEP_CAU_HINH = tep_cau_hinh


def doc_csv(tep: Path, giai_doan_truoc: str) -> pd.DataFrame:
    """Doc mot tep csv trung gian, giu nguyen ma quoc gia NA cua Namibia.

    Tham so:
        tep: Duong dan tep csv.
        giai_doan_truoc: Ten giai doan phai chay de co tep nay, dung trong thong bao loi.

    Tra ve:
        DataFrame doc tu tep.

    Ngoai le:
        LoiNapDuLieu: Khi tep chua ton tai.
    """
    if not tep.exists():
        raise LoiNapDuLieu(
            f"{tep}: chua co, hay chay --giai-doan {giai_doan_truoc} truoc"
        )
    return pd.read_csv(tep, keep_default_na=False, na_values=[""], low_memory=False)


def chay_nap_du_lieu(cau_hinh: CauHinh) -> None:
    """Thuc thi giai doan nap du lieu va luu ket qua ra tep CSV trung gian.

    Tham so:
        cau_hinh: Doi tuong CauHinh chua thong tin duong dan thu muc du lieu.
    """
    logger.info("Bat dau giai doan nap tu %s", cau_hinh.thu_muc_tho.as_posix())
    bang = nap_du_lieu(cau_hinh.thu_muc_tho)
    KhoKetQua(cau_hinh.thu_muc_tam).ghi_bang_nap(bang)
    logger.info("Nap: vao 3 nguon, ra %d dong, bi loai 0 dong", len(bang))
    print("[xong] nap")


def chay_lam_sach(cau_hinh: CauHinh) -> None:
    """Doc bang_nap.csv, lam sach, ghi bang_sach.csv va ghi thong ke vao nhat ky.

    Tham so:
        cau_hinh: Cau hinh quy trinh.

    Ngoai le:
        LoiNapDuLieu: Khi chua co bang_nap.csv.
        LoiThieuCot: Khi bang nap thieu cot bat buoc.
    """
    logger.info("Bat dau giai doan lam-sach")
    duong = cau_hinh.duong_dan
    truoc = doc_csv(duong["bang_nap"], "nap")
    sau = lam_sach(truoc)
    duong["bang_sach"].parent.mkdir(parents=True, exist_ok=True)
    sau.to_csv(duong["bang_sach"], index=False, encoding="utf-8")
    thong_ke = thong_ke_lam_sach(truoc, sau)
    logger.info(
        "Lam sach: vao %d dong, ra %d dong, bi loai %d dong "
        "(ly do: gop bang Ember/WB theo khoa quoc gia-nam, trung lap=%d, "
        "ngoai cua so nam hoac thieu dinh danh)",
        len(truoc),
        len(sau),
        len(truoc) - len(sau),
        thong_ke["ban_ghi_trung"],
    )
    logger.info("Thong ke lam sach: %s", thong_ke)
    print("[xong] lam-sach")


def chay_phan_tich(cau_hinh: CauHinh) -> None:
    """Doc bang_sach.csv, ghi cac bang tong hop va bang de tai (b1 den b9) vao ket_qua/bang/.

    Tham so:
        cau_hinh: Cau hinh quy trinh.

    Ngoai le:
        LoiNapDuLieu: Khi chua co bang_sach.csv.
    """
    logger.info("Bat dau giai doan phan-tich")
    bang = doc_csv(cau_hinh.duong_dan["bang_sach"], "lam-sach")
    thu_muc = cau_hinh.thu_muc_ket_qua / "bang"
    thu_muc.mkdir(parents=True, exist_ok=True)
    for ten_tep, theo in BANG_TONG_HOP.items():
        tong_hop(bang, theo).to_csv(thu_muc / ten_tep, index=False, encoding="utf-8")
    bang_de_tai = BoPhanTich.mac_dinh(cau_hinh).bang_ket_qua(bang)
    for ten, ket_qua in bang_de_tai.items():
        ket_qua.to_csv(thu_muc / f"{ten}.csv", index=False, encoding="utf-8")
    logger.info(
        "Phan tich: vao %d dong, ra %d bang trong %s, bi loai 0 dong",
        len(bang),
        len(BANG_TONG_HOP) + len(bang_de_tai),
        thu_muc.as_posix(),
    )
    print("[xong] phan-tich")


def chay_bieu_do(cau_hinh: CauHinh) -> None:
    """Doc bang_sach.csv, ve bieu do vao ket_qua/hinh/.

    Tham so:
        cau_hinh: Cau hinh quy trinh.

    Ngoai le:
        LoiNapDuLieu: Khi chua co bang_sach.csv.
    """
    logger.info("Bat dau giai doan bieu-do")
    bang = doc_csv(cau_hinh.duong_dan["bang_sach"], "lam-sach")
    cac_tep = ve_bieu_do(bang, cau_hinh.thu_muc_ket_qua / "hinh")
    logger.info(
        "Bieu do: vao %d dong, ra %d hinh, bi loai 0 dong", len(bang), len(cac_tep)
    )
    print("[xong] bieu-do")


def ghi_tom_tat(cau_hinh: CauHinh, thoi_gian_giay: float) -> Path:
    """Ghi ket_qua/tom_tat.json tu bang_nap.csv, bang_sach.csv va cac tep da ve.

    Tham so:
        cau_hinh: Cau hinh quy trinh.
        thoi_gian_giay: Thoi gian chay cua lan chay nay, tinh bang giay.

    Tra ve:
        Duong dan tep tom_tat.json.

    Ngoai le:
        LoiNapDuLieu: Khi chua co bang_nap.csv hoac bang_sach.csv.
    """
    duong = cau_hinh.duong_dan
    truoc = doc_csv(duong["bang_nap"], "nap")
    sau = doc_csv(duong["bang_sach"], "lam-sach")
    ket_qua = cau_hinh.thu_muc_ket_qua
    tom_tat = {
        **{khoa: cau_hinh.de_tai[khoa] for khoa in ("nhom", "thanh_vien", "cau_hoi")},
        "nguon_du_lieu": [
            {
                "ten": ten,
                "loai": "thu muc",
                "duong_dan": (cau_hinh.thu_muc_tho / thu_muc).as_posix(),
            }
            for ten, thu_muc in cau_hinh.nguon.items()
        ],
        "so_dong_tho": len(truoc),
        "so_dong_sach": len(sau),
        "thong_ke_lam_sach": thong_ke_lam_sach(truoc, sau),
        "ket_qua": tra_loi_cau_hoi(sau),
        "hinh": sorted(p.as_posix() for p in (ket_qua / "hinh").glob("*.png")),
        "bang": sorted(p.as_posix() for p in (ket_qua / "bang").glob("*.csv")),
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(thoi_gian_giay, 1),
    }
    tep = ket_qua / "tom_tat.json"
    tep.write_text(json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Tom tat: ghi %s", tep.as_posix())
    return tep


def main(argv: list[str] | None = None) -> int:
    """Dieu phoi thuc thi giai doan duoc chon tu dong lenh.

    Tham so:
        argv: Danh sach tham so dong lenh, mac dinh None de lay tu sys.argv.

    Tra ve:
        Ma thoat chuong trinh (0 neu thanh cong, 1 neu gap loi du an).
    """
    tham_so = doc_tham_so(argv)
    bat_dau = time.perf_counter()
    giai_doan = tham_so.giai_doan
    try:
        cau_hinh = CauHinh.tu_tep(Path(tham_so.cau_hinh))
        dat_hat_giong(cau_hinh.seed)
        dong_bo_tep_cau_hinh(tham_so.cau_hinh)
        cau_hinh_nhat_ky(cau_hinh.thu_muc_ket_qua)
        if giai_doan in ("nap", "tat-ca"):
            chay_nap_du_lieu(cau_hinh)
        if giai_doan in ("lam-sach", "tat-ca"):
            chay_lam_sach(cau_hinh)
        if giai_doan in ("phan-tich", "tat-ca"):
            chay_phan_tich(cau_hinh)
        if giai_doan in ("bieu-do", "tat-ca"):
            chay_bieu_do(cau_hinh)
        if giai_doan in ("phan-tich", "bieu-do", "tat-ca"):
            ghi_tom_tat(cau_hinh, time.perf_counter() - bat_dau)
    except LoiDuAn as loi:
        logger.error("%s", loi)
        print(f"Loi: {loi}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
