# Ha Tang Sac Xe Dien Va Bai Toan Phat Thai Luoi Dien (2015-2025)

Đồ án cuối kỳ môn Python cho Khoa học dữ liệu (MTH10605), 24KDL, HCMUS - Nhóm 13.

| Thành viên | MSSV |
| --- | --- |
| Trần Đình Tuấn | 24280113 | 
| Phạm Minh Duy | 24280011 | 
| Lê Phạm Thế Phú | 24280098 | 
| Trần Phan Nhật Trường | 24280112 | 

## Cau hoi phan tich

Trong giai đoạn 2015-2025, hạ tầng trạm sạc xe điện (EV) toàn cầu đang mở rộng nhanh nhất tại các quốc gia có lưới điện sạch hay lưới điện phụ thuộc vào nhiên liệu hóa thạch? Khi loại bỏ yếu tố quy mô dân số và kinh tế, khu vực ASEAN đang nằm ở vị trí nào trên bản đồ chuyển dịch xanh này?

Dự án ghép dữ liệu trạm sạc toàn cầu với dữ liệu lưới điện, dân số và kinh tế để trả lời sáu câu hỏi phân tích chi tiết của câu hỏi phân tích trong giai đoạn 2015-2025:

| Mã | Câu hỏi | Hình |
| --- | --- | --- |
| A1 | Nước nào dẫn đầu về tốc độ tăng số trạm và đầu sạc? Xếp hạng đổi thế nào khi chia cho dân số và GDP? | `h1_xep_hang` |
| A2 | Đầu sạc tăng ở các nước dẫn đầu chủ yếu là AC hay DC nhanh, siêu nhanh? Các nhà vận hành lớn khác nhau ra sao? | `h2_co_cau_ac_dc` |
| B1 | Các nước tăng nhanh nhất thuộc nhóm lưới sạch hay lưới nhiều than? | `h3_phat_thai_mat_do` |
| B2 | Mật độ đầu sạc tương quan thế nào với cường độ phát thải lưới điện? Thu nhập có phải biến gây nhiễu không? | `h3_phat_thai_mat_do` |
| C1 | Phát thải lưới điện bình quân gia quyền của một đầu sạc mới là bao nhiêu gCO2e/kWh? | `h4_phat_thai_gia_quyen` |
| C2 | Chỉ số đó giảm hay tăng theo thời gian, do cơ cấu nước hay do lưới tự sạch lên? | `h5_phan_ra` |

## Nguon Du Lieu

| Nguồn | Nội dung | Ghi chú |
| --- | --- | --- |
| [Open Charge Map (OCM) - Bản dump](https://github.com/openchargemap/ocm-export) | Điểm sạc, đầu sạc, công suất kW, loại dòng điện, nhà vận hành | Năm lấy từ `DateCreated` |
| [Ember](https://ember-energy.org/data/yearly-electricity-data/) | Cường độ phát thải lưới điện (gCO2e/kWh), tỷ trọng tái tạo, tỷ trọng than | Theo nước và năm |
| [World Bank](https://api.worldbank.org/v2/country/all/indicator) | Dân số `SP.POP.TOTL`, GDP `NY.GDP.MKTP.CD`, nhóm thu nhập `incomeLevel` | Danh sách nước kèm mã ISO2, ISO3 |

Dữ liệu thô nặng và tải lại được nên không nằm trong repo. Cách chuẩn bị:

```
data/raw/
  ocm/            # dữ liệu điểm sạc OCM và referencedata.json
  ember/          # tệp CSV của Ember
  worldbank/      # chỉ tiêu dân số, GDP của World Bank
```

Đường dẫn cụ thể được khai báo trong `cau_hinh.yaml` (khối `duong_dan` và `nguon`).

## Cach chay

Yêu cầu Python 3.12 trở lên (nhóm chạy trên 3.14).

Cài đặt:
 
```bash
git clone https://github.com/TuanD-Tran/MTH10605_24KDL_Nhom13.git
cd MTH10605_24KDL_Nhom13
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Cách chạy:

```bash
python chay.py                          # chạy tất cả các giai đoạn
python chay.py --giai-doan nap          # nạp ba nguồn, ghi bảng xếp chồng
python chay.py --giai-doan lam-sach     # làm sạch, ghi bảng sạch
python chay.py --giai-doan phan-tich    # ghi các bảng b1-b8
python chay.py --giai-doan bieu-do      # vẽ 5 hình

# Nếu có chuẩn bị tệp cấu hình cá nhân theo đúng cấu trúc trong cau_hinh.yaml
python chay.py --cau-hinh <duong_dan_yaml> 
```

Mỗi giai đoạn in `[xong] <tên giai đoạn>` và ghi nhật ký vào `ket_qua/nhat_ky.log`. Các giai đoạn đọc kết quả của giai đoạn trước từ `data/interim/` và `data/processed/`, nên phải chạy theo thứ tự lần đầu.

Kiểm thử:

```bash
python -m pytest -q
flake8 --max-line-length 100 src tests chay.py
```

## Cau truc thu muc

```
MTH10605_24KDL_Nhom13/
├── README.md
├── requirements.txt              
├── pyproject.toml                 
├── .gitignore
├── cau_hinh.yaml                 
├── chay.py                       # điểm vào duy nhất của chương trình
├── data/                       
│   ├── raw/
│   │   ├── ocm/                  # dữ liệu đầu sạc các nước và referencedata.json
│   │   ├── ember/                # dữ liệu lưới điện các nước
│   │   └── worldbank/            # dữ liệu dân số, kinh tế các nước
│   ├── external/
│   │   └── bang_tra_quoc_gia.json    # ISO2 -> ISO3, vùng, nhóm thu nhập
│   ├── interim/
│   │   └── bang_nap.csv          # kết quả giai đoạn nạp
│   └── processed/
│       └── bang_sach.csv         # kết quả giai đoạn làm sạch
├── src/
│   └── ha_tang_sac_ev/
│       ├── __init__.py           # 6 hàm công khai của gói (__all__)
│       ├── lop_co_so.py          # lỗi dự án, NguonDuLieu, KhoKetQua
│       ├── cau_hinh.py           # CauHinh
│       ├── nap.py                # NapOCM, NapEmber, NapWorldBank
│       ├── lam_sach.py           # các bước làm sạch, BoLamSach, lam_sach, thong_ke_lam_sach
│       ├── phan_tich.py          # các lớp phân tích, tong_hop, tra_loi_cau_hoi
│       └── bieu_do.py            # các lớp biểu đồ, ve_bieu_do
├── tests/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   ├── test_bieu_do.py
│   └── du_lieu_mau/
│       ├── ocm/  ember/  worldbank/      # dữ liệu thô mẫu cho test_nap.py
│       └── bang_rong_mau.csv
│   
├── ket_qua/
│   ├── hinh/                     # h1_xep_hang.png … h5_phan_ra.png
│   ├── bang/                     # b1 … b9 (.csv)
│   ├── tom_tat.json
│   └── nhat_ky.log               
└── docs/
    ├── tu_dien_du_lieu.md        
    ├── BAO_CAO.pdf
    └── SLIDE.pdf
```

Sáu hàm công khai: `nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`.

Quy trình: Nạp (xếp chồng ba nguồn) → làm sạch (chuẩn hóa kiểu, đổi ID thành tên, bỏ trùng, xử lý thiếu, ghép bảng rộng) → phân tích → vẽ biểu đồ. Hàm `nap_du_lieu` và `lam_sach` không ghi tệp, chỉ `ve_bieu_do` và `chay.py` ghi tệp.

## Danh sach lop
 
**`lop_co_so.py`**
- `LoiDuAn` và các lớp con `LoiCauHinh`, `LoiNapDuLieu`, `LoiThieuCot`, `LoiKhoaKhongKhop`: Lỗi riêng của dự án, `chay.py` bắt và in thông báo ngắn.
- `NguonDuLieu` (lớp trừu tượng): Giao diện chung của một nguồn nạp.
- `KhoKetQua`: Ghi bảng nạp ra `data/interim/`.
 
**`cau_hinh.py`**
- `CauHinh`: Đọc và kiểm tra `cau_hinh.yaml`, cấp đường dẫn, thông tin đề tài và tham số phân tích.
 
**`nap.py`**
- `NapOCM`, `NapEmber`, `NapWorldBank`: Mỗi lớp đọc một nguồn và đưa về cùng dạng bảng xếp chồng 11 cột.
- `BoNap`: Gom ba nguồn, do `nap_du_lieu` gọi.
 
**`lam_sach.py`**
- `BuocLamSach` (lớp trừu tượng): `xu_ly`, `dem_loi`, `kiem_tra_cot`.
- `ChuanHoaKieu`, `ChuanHoaDanhMuc`, `LoaiTrung`, `XuLyThieu`, `GhepBang`: Năm bước làm sạch cơ bản theo thứ tự chạy.
- `BoLamSach`: Chạy chuỗi bước và đếm lỗi từng bước.
 
**`phan_tich_co_cau.py`, `phan_tich_phat_thai.py`, `phan_tich.py`**
- `BuocPhanTich` (lớp trừu tượng) và `PhanTichTangTruong`, `PhanTichTongHop`.
- `PhanTichQuocGia`: Một dòng mỗi nước, chuẩn hóa theo dân số và GDP, xếp hạng (A1).
- `PhanTichCoCau`: Tỷ trọng AC, DC nhanh, DC siêu nhanh theo nước hoặc nhà vận hành (A2).
- `PhanTichTuongQuan`: Spearman và tương quan riêng phần kiểm soát GDP bình quân đầu người (B2).
- `PhanTichPhatThaiGiaQuyen`: Phát thải gia quyền của đầu sạc mới theo năm (C1).
- `PhanTichPhanRa`: Phân rã thay đổi thành hiệu ứng cơ cấu nước, hiệu ứng lưới tự sạch và phần dư (C2).
- `BoPhanTich`: Gom các bước trên, dùng chung cho trả lời câu hỏi và vẽ hình.
- `CauHoiDeTai`: Trả lời A1-C2 bằng các con số cho `tra_loi_cau_hoi`.
 
**`bieu_do.py`**
- `BieuDo` (lớp trừu tượng) và `BieuDoPhanTich`.
- `BieuDoXepHang` (h1), `BieuDoCoCau` (h2), `BieuDoPhatThaiMatDo` (h3), `BieuDoPhatThaiGiaQuyen` (h4), `BieuDoPhanRa` (h5).
- `BoBieuDo`: Vẽ và lưu cả năm hình.
 
**Sáu hàm công khai** (`__all__`): `nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`.

## Quyet dinh lam sach du lieu
 
Các bước chạy theo thứ tự, `nap_du_lieu` và `lam_sach` không ghi tệp và không sửa bảng đầu vào.
 
1. **Chuẩn hóa kiểu (`ChuanHoaKieu`):** Ép các cột về đúng kiểu, giá trị không đổi được thành số hoặc ngày được đặt thành thiếu và đếm vào `kieu_sai`.
2. **Chuẩn hóa danh mục (`ChuanHoaDanhMuc`):** Đổi ID loại dòng điện và ID nhà vận hành của OCM sang tên bằng `referencedata.json`. Đổi mã quốc gia ISO2 sang ISO3 bằng `bang_tra_quoc_gia.json`. Mã `NA` của Namibia được giữ nguyên, không bị hiểu là giá trị thiếu (đọc CSV với `keep_default_na=False, na_values=[""]`). Mã không tra được bị loại ở bước ghép.
3. **Loại trùng (`LoaiTrung`):** Bỏ các dòng giống hệt nhau ở mọi cột.
4. **Xử lý thiếu (`XuLyThieu`):** Chỉ áp cho dòng OCM, ở các cột công suất và số đầu sạc, khi cả bảng không có giá trị nào thì dùng `cong_suat_mac_dinh_kw` (22 kW) trong YAML. Dòng thiếu không bị xóa im lặng: Số ô được điền đếm vào `gia_tri_thieu`.
5. **Ghép bảng (`GhepBang`).**
   - Chỉ giữ dòng OCM có `poi_id` và mã nước hợp lệ, với năm của `DateCreated` nằm trong 2015-2025.
   - Phân loại mỗi đầu sạc: AC nếu tên loại dòng điện bắt đầu bằng tiền tố `tien_to_ac` ("AC") và công suất dưới 50 kW, DC nhanh từ 50 kW, DC siêu nhanh từ 150 kW.
   - Ghép Ember (phát thải, tỷ trọng tái tạo, than) và World Bank (dân số, GDP) theo `(iso3, nam)`. Tính GDP bình quân đầu người, gắn nhóm thu nhập và cờ ASEAN.
 
`thong_ke_lam_sach(truoc, sau)` trả đúng bốn khóa. Số liệu lần chạy dữ liệu thật gần nhất:
 
| Khóa | Ý nghĩa | Giá trị |
| --- | --- | --- |
| `gia_tri_thieu` | Ô thiếu đã điền | 80.936 |
| `ban_ghi_trung` | Dòng trùng đã bỏ | 131.545 |
| `kieu_sai` | Giá trị sai kiểu | 0 |
| `danh_muc_chuan_hoa` | Giá trị danh mục đã chuẩn hóa | 1.258.805 |
 
Bảng nạp có 496.130 dòng, bảng sạch 307.420 dòng.

## Ket qua chinh

- **A1. Xếp hạng hạ tầng sạc (50 quốc gia đủ điều kiện):**
  - **Top 5 số điểm sạc mới thô:** `USA`, `GBR`, `DEU`, `ESP`, `CAN`
  - **Top 5 đầu sạc mới thô:** `USA`, `ESP`, `DEU`, `CAN`, `GBR`
  - **Top 5 đầu sạc mới trên 100k dân:** `NOR`, `IRL`, `ESP`, `CAN`, `SWE` *(3 nước rời top 5 khi chia dân số, `SVN` tăng nhiều nhất: +22 bậc)*
  - **Top 5 đầu sạc mới trên tỷ USD GDP:** `ESP`, `PRT`, `CAN`, `SWE`, `NOR` *(3 nước rời top 5 khi chia GDP)*
  - **ASEAN (8 nước có dữ liệu):** `1.363` điểm sạc (`3.231` đầu sạc), dẫn đầu là `MYS` (`3.44` đầu sạc trên 100k dân, thấp nhất `0.01`), tăng trưởng kép (CAGR) 5 năm đạt **`102.53%`**.

- **A2. Cơ cấu AC/DC & Nhà vận hành:**
  - **Tỷ lệ loại sạc ở nhóm nước dẫn đầu:** AC `73.96%` | DC nhanh `13.7%` | DC siêu nhanh `12.34%`
  - **Nhà vận hành lớn có tỷ lệ DC cao nhất:** `Tesla (including non-tesla)` (**`99.3%`**)
  - **Nhà vận hành lớn có tỷ lệ DC thấp nhất:** `Blink Charging` (**`5.7%`**)
  - **Chênh lệch tỷ lệ DC:** **`93.6`** điểm phần trăm

- **B1, B2. Mối liên hệ giữa lưới điện và mật độ sạc:**
  - **Phân bổ nhóm lưới của top 10 nước tăng nhanh:** Sạch `3` | Trung bình `7` | Nhiều than `0` *(nước tăng nhanh nhất thuộc nhóm lưới **sạch**)*
  - **Trung vị đầu sạc trên 100k dân theo nhóm lưới:**
    - Lưới sạch: **`38.69`**
    - Lưới trung bình: **`45.57`**
    - Lưới nhiều than: **`2.98`**
  - **Tương quan (trên 50 quốc gia):**
    - Spearman (mật độ vs phát thải): **`-0.64`**
    - Spearman (GDP/người vs phát thải): **`-0.535`**
    - Spearman (GDP/người vs mật độ): **`0.798`**
    - Tương quan riêng phần (mật độ vs phát thải, kiểm soát GDP): **`-0.419`**

- **C1, C2. Phát thải gia quyền và phân rã thay đổi:**
  - **Phát thải gia quyền trung bình:** Toàn cầu **`318.8`** gCO₂/kWh | ASEAN **`638.7`** gCO₂/kWh
  - **Xu hướng toàn cầu:** Giảm từ **`449.4`** gCO₂/kWh (năm đầu) xuống **`327.3`** gCO₂/kWh (năm cuối) — tốc độ **`-15.13`** gCO₂/kWh/năm (hướng dịch chuyển: **giảm**)
  - **Phân rã thay đổi (`2015-2019` → `2021-2025`):**
    - Tổng thay đổi: **`-86.1`** gCO₂/kWh
    - Hiệu ứng cơ cấu nước: **`-23.1`** gCO₂/kWh
    - Hiệu ứng lưới tự sạch: **`-74.9`** gCO₂/kWh
    - Phần dư: **`12.0`** gCO₂/kWh

- **Lưu ý khi đọc kết quả**
  - Chỉ nước đủ điều kiện (dân số ≥ `nguong_dan_so_toi_thieu`, số điểm sạc ≥ `nguong_dau_sac_toi_thieu`) vào bảng xếp hạng và tương quan.
  - Tương quan không phải quan hệ nhân quả. Nếu hệ số riêng phần khác nhiều so với hệ số thô thì thu nhập là biến gây nhiễu.
  - ASEAN chỉ có khoảng 8 nước có dữ liệu Ember, nên không suy ra thống kê cho từng nước.
  - Hình h3 không vẽ nước có mật độ bằng 0 vì trục log, số nước đó ghi ngay trên hình. Hình h4 có trục tung bắt đầu từ 0.
  - CAGR số điểm sạc của ASEAN cao vì mức nền thấp và vì `DateCreated` là ngày nhập bản ghi.

## Moi truong
 
- Python 3.14.4. Các thư viện chính: pandas 3.1.2, numpy 2.5.5, matplotlib 3.11.2, PyYAML 6.0.4, pytest 9.2.0, phiên bản chính xác ghim bằng `==` trong `requirements.txt`.
- Hệ điều hành đã chạy thử: Linux (Tuấn), macOS (Duy) hoặc Windows (Phú và Trường) với hạt giống ngẫu nhiên `seed: 10605` trong `cau_hinh.yaml`.
- Chạy offline, toàn bộ pipeline dưới 5 phút (cụ thể là 10.5 giây). 
- Bộ kiểm thử gồm 24 test, chạy bằng `pytest -q`: Đạt hết 24 tests, trong đó có 3 warning không đáng kể là sử dụng những kỹ thuật đã cũ so với phiên bản pandas hiện tại và cảnh báo cho phần vẽ biểu đồ.
- Kiểm tra phong cách: PEP8, dòng tối đa 100 ký tự, có docstring (Tham so / Tra ve / Ngoai le) và type hint.
 