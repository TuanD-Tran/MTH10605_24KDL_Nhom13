# Từ điển dữ liệu

Tài liệu mô tả cấu trúc, ý nghĩa, kiểu dữ liệu, đơn vị và miền giá trị của từng cột trong các bảng thuộc đồ án **Hạ tầng sạc xe điện và bài toán phát thải lưới điện (2015-2025)**.

## 1. Luồng dữ liệu

| Giai đoạn | Thư mục / tệp | Mô tả chi tiết | Lớp / hàm tạo | Quy mô thực tế |
| --- | --- | --- | --- | --- |
| Thô | `data/raw/`, `data/external/` | Mục 2 đến 5 | Tải bằng script, chỉ đọc | 266.689 trạm OCM, 104.169 dòng Ember, 13.832 dòng WB, 296 bản ghi bảng tra |
| Nạp | `data/interim/bang_nap.csv` | Mục 6 | `nap_du_lieu` (`BoNap`, `NapOCM`, `NapEmber`, `NapWorldBank`) | 496.130 dòng × 11 cột |
| Sạch | `data/processed/bang_sach.csv` | Mục 7 | `lam_sach` (`BoLamSach`: 5 lớp `BuocLamSach`) | 307.420 dòng × 14 cột |
| Kết quả | `ket_qua/bang/b1..b9.csv`, `ket_qua/tom_tat.json` | Mục 8 | `tong_hop` (`PhanTichTongHop`), `BoPhanTich`, `tra_loi_cau_hoi` (`CauHoiDeTai`) | 9 bảng CSV + 1 tệp JSON |

## 2. Dữ liệu thô: Open Charge Map (OCM)

- **Tệp:** `data/raw/ocm/poi.jsonl.gz` (34 MB, 266.689 dòng/trạm), kèm `data/raw/ocm/referencedata.json`.
- **Cấu trúc:** Mỗi dòng của `poi.jsonl.gz` là một đối tượng JSON đại diện cho một trạm sạc (POI), gồm hai khoá cấp ngoài: `iso2` và `poi`.
- **Nguồn:** <https://github.com/openchargemap/ocm-export> (bản dump cập nhật tới 22/04/2026, ngày tải 29/11/2026).
- **Giấy phép:** POI có `DataProviderID == 1` theo giấy phép dữ liệu OCM, nhà cung cấp khác theo trường `License` trong `referencedata.json`. Chỉ dùng cho mục đích học tập.

| Trường | Kiểu thô | Đưa vào bảng nạp | Ý nghĩa | Đơn vị / miền giá trị | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| `iso2` | Chuỗi | Có (`ma_quoc_gia`) | Mã quốc gia ISO 3166-1 alpha-2, lấy từ tên thư mục chứa trạm | 2 chữ cái in hoa (ví dụ `"AD"`, `"NA"`) | Khoá cấp dòng do script gộp thêm vào, không có trong dữ liệu gốc. Mã `"NA"` là Namibia |
| `poi.ID` | Số nguyên | Có (`poi_id`) | Mã định danh trạm sạc trong OCM | Số nguyên dương | Khoá của trạm (một trạm có thể sinh nhiều dòng theo `Connections[]`) |
| `poi.DateCreated` | Chuỗi | Có (`ngay_tao`) | Thời điểm trạm được nhập vào cơ sở dữ liệu OCM | Chuỗi thời gian ISO 8601 UTC (ví dụ `"2020-08-23T10:35:00Z"`) | Là thời điểm ghi nhận lên OCM, không phải ngày xây trạm; có thể thiếu |
| `poi.OperatorID` | Số nguyên | Có (`nha_van_hanh`) | Mã nhà vận hành mạng sạc | Số nguyên dương, tra mục `Operators` trong `referencedata.json` | Có thể thiếu; nhà vận hành không rõ có nhãn `"(Unknown Operator)"` |
| `poi.Connections[].CurrentTypeID` | Số nguyên | Có (`loai_dong_dien`) | Mã loại dòng điện của đầu nối | Tra mục `CurrentTypes` trong `referencedata.json`: `10` (AC 1 pha), `20` (AC 3 pha), `30` (DC) | Có thể thiếu; dùng cùng `PowerKW` để phân loại AC / DC |
| `poi.Connections[].PowerKW` | Số thực | Có (`cong_suat_kw`) | Công suất danh định một đầu nối | `kW`, dữ liệu thô có thể thiếu hoặc `≤ 0` (407 ô `= 0`), thường từ `3,7` đến vài trăm kW | Giá trị thiếu hoặc `≤ 0` được điền trung vị theo loại dòng điện ở bước làm sạch |
| `poi.Connections[].Quantity` | Số nguyên | Có (`so_dau_sac`) | Số lượng đầu sạc thuộc nhóm đầu nối | Đầu sạc; dữ liệu thô có thể thiếu (160.054 ô) hoặc `≤ 0` (809 ô `= 0`, 7 ô `< 0`) | Giá trị thiếu hoặc `≤ 0` được quy về `1` ở bước làm sạch |
| `poi.DataProviderID` | Số nguyên | Không | Nhà cung cấp dữ liệu của trạm | Tra `DataProviders` trong `referencedata.json` | Quyết định giấy phép sử dụng |
| `poi.UsageTypeID` | Số nguyên | Không | Hình thức sử dụng trạm (công cộng, tư nhân, hạn chế...) | Tra `UsageTypes` trong `referencedata.json` | Không dùng để lọc: mọi trạm đều được giữ |
| `poi.NumberOfPoints` | Số nguyên | Không | Tổng số điểm sạc khai báo cấp trạm | Số nguyên không âm, có thể thiếu | Không dùng để đếm; số đầu sạc lấy từ `Connections[].Quantity` |
| `poi.AddressInfo.CountryID` | Số nguyên | Không | Mã quốc gia nội bộ theo OCM (không phải ISO) | Tra `Countries` trong `referencedata.json` | Không đọc khi nạp; việc ghép quốc gia dùng `iso2` |
| `poi.Connections[].ID` | Số nguyên | Không | Mã định danh riêng của từng đầu nối trong trạm | Số nguyên dương | Không trích khi nạp; do đó các đầu nối trùng thông số trong cùng một trạm có thể tạo bản ghi trùng ở bước làm sạch |

> **Trường bị bỏ và bảo vệ dữ liệu cá nhân (PII):** Lớp `NapOCM` chỉ đọc đúng 7 trường đánh dấu "Có" ở bảng trên. Toàn bộ `AddressInfo` (gồm `AddressLine1`, `ContactTelephone1`, `ContactTelephone2`, `ContactEmail`, `AccessComments`, `RelatedURL`, toạ độ), các trường tự do (`GeneralComments`, `Connections[].Comments`) và `MediaItems` (kèm `User.Username`) bị bỏ ngay khi đọc JSON và không xuất hiện ở bất kỳ bảng trung gian hay đầu ra nào.

> **Hệ quả cho phân tích:** Vì không lọc theo `UsageTypeID`, tổng số điểm sạc và đầu sạc bao gồm cả trạm tư nhân và trạm hạn chế truy cập (như khách sạn, bãi đỗ riêng). Giới hạn này được nêu rõ trong báo cáo.

## 3. Dữ liệu thô: Ember Yearly Electricity

- **Tệp:** `data/raw/ember/release_generation_yearly_global.csv` (16 MB, 104.169 dòng dữ liệu × 24 cột, dạng dài: mỗi dòng là một tổ hợp khu vực/quốc gia, năm, nguồn điện).
- **Nguồn:** <https://ember-energy.org/data/yearly-electricity-data/> (cập nhật tới 07/2026, ngày tải 29/11/2026).
- **Giấy phép:** CC-BY-4.0.

| Vai trò | Tên cột thật | Kiểu thô | Đưa vào bảng nạp | Ý nghĩa | Đơn vị / miền giá trị & ghi chú |
| --- | --- | --- | --- | --- | --- |
| Mã quốc gia | `ISO 3 code` | Chuỗi | Có (`ma_quoc_gia`) | Mã ISO 3166-1 alpha-3 | 3 chữ cái in hoa; rỗng ở dòng khu vực |
| Năm | `Year` | Chuỗi → Số nguyên | Có (`nam`) | Năm thống kê sản lượng điện | Năm (2000-2025; kiểm tra lại trên tệp CSV gốc nếu có lịch sử từ 1985) |
| Loại đơn vị | `Area type` | Chuỗi | Dùng để lọc | Phân biệt quốc gia với khu vực tổng hợp | Chỉ giữ `"Country or economy"`, loại `"Region"` |
| Nguồn điện | `Electricity source` | Chuỗi | Dùng để lọc & đặt `chi_tieu` | Phân loại nguồn phát điện | Giữ đúng 3 giá trị: `"Renewables"`, `"Coal"`, `"Total generation"` |
| Tỷ trọng sản lượng | `Share of generation (%)` | Số thực | Có (`gia_tri`) | Tỷ trọng của từng nguồn điện trong tổng sản lượng | `%`, lý thuyết `[0, 100]` (dữ liệu gốc có thể vượt nhẹ đến `100,005%` do làm tròn) |
| Cường độ phát thải | `Emissions intensity (gCO2e/kWh)` | Số thực | Có (`gia_tri`) | Cường độ phát thải khí nhà kính trên mỗi kWh điện sản xuất | `gCO2e/kWh`, không âm (`≥ 0`), lấy tại hàng `Total generation` |
| Tên vùng / quốc gia | `Area` | Chuỗi | Không | Tên hiển thị của quốc gia hoặc khu vực | Không nằm trong `COT_BAT_BUOC` của `NapEmber` |

Quy tắc ánh xạ 3 chỉ tiêu từ Ember sang bảng nạp (`chi_tieu`):

| `chi_tieu` trong bảng nạp | Lấy từ cột | Điều kiện lọc hàng | Đơn vị |
| --- | --- | --- | --- |
| `ti_trong_tai_tao_pct` | `Share of generation (%)` | `Area type == "Country or economy"` và `Electricity source == "Renewables"` | `%` |
| `ti_trong_than_pct` | `Share of generation (%)` | `Area type == "Country or economy"` và `Electricity source == "Coal"` | `%` |
| `phat_thai_gco2_kwh` | `Emissions intensity (gCO2e/kWh)` | `Area type == "Country or economy"` và `Electricity source == "Total generation"` | `gCO2e/kWh` |

## 4. Dữ liệu thô: World Bank API

- **Tệp:** `data/raw/worldbank/dan_so_trang01.json` … `dan_so_trang07.json` và `gdp_usd_trang01.json` … `gdp_usd_trang07.json` (14 trang, tổng 3,1 MB, 13.832 bản ghi).
- **Nguồn:** `https://api.worldbank.org/v2/country/all/indicator/{SP.POP.TOTL | NY.GDP.MKTP.CD}`, giai đoạn 2000-2025 (ngày tải 29/11/2026).
- **Giấy phép:** CC-BY-4.0.
- **Cấu trúc:** mỗi tệp JSON là mảng 2 phần tử `[metadata_phan_trang, danh_sach_ban_ghi]`.

| Trường trong mỗi bản ghi | Kiểu thô | Đưa vào bảng nạp | Ý nghĩa | Đơn vị / miền giá trị | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| `country.id` | Chuỗi | Có (`ma_quoc_gia`) | Mã quốc gia ISO 3166-1 alpha-2 hoặc mã nhóm tổng hợp của World Bank | 2 ký tự (ví dụ `"VN"`, `"NA"`, `"1W"`, `"ZH"`) | **Khoá thực tế mà `NapWorldBank` đọc.** Bước `ChuanHoaDanhMuc` đổi mã quốc gia sang ISO3; mã nhóm không có trong bảng tra thành `NaN` và bị loại khi ghép |
| `date` | Chuỗi | Có (`nam`) | Năm thống kê | `"2000"` đến `"2025"` | Dạng chuỗi, ép sang `Int64` tại bước `ChuanHoaKieu` |
| `indicator.id` | Chuỗi | Có (`chi_tieu`) | Mã chỉ tiêu kinh tế - xã hội | `"SP.POP.TOTL"` (dân số), `"NY.GDP.MKTP.CD"` (GDP) | Đổi thành tên cột `dan_so`, `gdp_usd` tại bước `GhepBang` |
| `value` | Số thực hoặc `null` | Có (`gia_tri`) | Giá trị đo lường của chỉ tiêu | Dân số: `người` (`> 0`); GDP: `USD hiện hành` (`> 0`) | Có thể rỗng (`null`), giữ nguyên khi ghép |
| `countryiso3code` | Chuỗi | Không | Mã ISO 3166-1 alpha-3 hoặc mã nhóm 3 ký tự | 3 chữ cái in hoa hoặc `""` | Có trong JSON gốc nhưng `NapWorldBank` không sử dụng |
| `indicator.value` | Chuỗi | Không | Tên mô tả đầy đủ của chỉ tiêu | Ví dụ `"Population, total"` | Chỉ để đối chiếu |

## 5. Bảng tra quốc gia

- **Tệp:** `data/external/bang_tra_quoc_gia.json` (mảng 2 phần tử `[metadata, danh_sach_296_ban_ghi]`).
- **Nguồn:** <https://api.worldbank.org/v2/country> (ngày tải 29/11/2026).
- **Giấy phép:** CC-BY-4.0.

| Trường | Kiểu thô | Sử dụng trong mã | Ý nghĩa | Miền giá trị / ghi chú |
| --- | --- | --- | --- | --- |
| `id` | Chuỗi | Có (giá trị đích ISO3) | Mã ISO 3166-1 alpha-3 | 3 chữ cái in hoa; dùng để chuyển mã 2 ký tự từ OCM và World Bank sang ISO3 khớp với Ember |
| `iso2Code` | Chuỗi | Có (khoá tra ISO2) | Mã ISO 3166-1 alpha-2 | 2 ký tự; đọc từ JSON không bị chuyển `"NA"` (Namibia) thành thiếu. Khi đọc lại CSV trung gian cần tắt `keep_default_na` |
| `region.value` | Chuỗi | Có (điều kiện lọc) | Tên khu vực địa lý | Loại bỏ mọi bản ghi có `region.value == "Aggregates"` (nhóm khu vực/thu nhập tổng hợp) |
| `name` | Chuỗi | Không | Tên đầy đủ của quốc gia | Chỉ dùng để tham khảo đối chiếu |
| `incomeLevel.value` | Chuỗi | Không | Nhóm thu nhập phân loại bởi World Bank | Không nạp vào `bang_sach.csv` (biểu đồ phân tầng thu nhập tính trực tiếp theo ngưỡng `gdp_dau_nguoi_usd`) |

## 6. Bảng xếp chồng (đầu ra của `nap_du_lieu`, lưu ở `data/interim/bang_nap.csv`)

Ba nguồn được chuẩn về cùng 11 cột (`COT_XEP_CHONG`) và xếp chồng dọc thành một bảng duy nhất gồm **496.130 dòng × 11 cột** (464.670 dòng `ocm`, 17.628 dòng `ember`, 13.832 dòng `wb`). Mỗi dòng `ocm` ứng với một đầu nối trong `Connections[]`; trạm không có `Connections` (1.138 trạm) vẫn giữ 1 dòng với các cột đầu nối để trống. Dữ liệu giữ ở dạng thô, chưa ép kiểu, chưa điền thiếu.

| Cột | Kiểu ở bước nạp | Nguồn `ocm` | Nguồn `ember` | Nguồn `wb` | Đơn vị / miền giá trị |
| --- | --- | --- | --- | --- | --- |
| `nguon` | Chuỗi | `"ocm"` | `"ember"` | `"wb"` | `{ocm, ember, wb}` |
| `ma_quoc_gia` | Chuỗi | Mã ISO2 (2 ký tự) | Mã ISO3 (3 ký tự) | `country.id` (2 ký tự) | Mã quốc gia hoặc mã nhóm khu vực |
| `nam` | Chuỗi / Trống | Trống | Năm (`"2000"`-`"2025"`) | Năm (`"2000"`-`"2025"`) | Năm thống kê |
| `chi_tieu` | Chuỗi / Trống | Trống | `ti_trong_tai_tao_pct`, `ti_trong_than_pct`, `phat_thai_gco2_kwh` | `SP.POP.TOTL`, `NY.GDP.MKTP.CD` | 5 nhãn chỉ tiêu |
| `gia_tri` | Số thực / Chuỗi / Trống | Trống | Giá trị tỷ trọng hoặc phát thải | Dân số hoặc GDP (có thể `null`) | Theo từng `chi_tieu` (`%`, `gCO2e/kWh`, `người`, `USD`) |
| `poi_id` | Số nguyên / Trống | `poi.ID` | Trống | Trống | Số nguyên dương |
| `ngay_tao` | Chuỗi / Trống | `poi.DateCreated` | Trống | Trống | Chuỗi ISO 8601 UTC |
| `nha_van_hanh` | Số nguyên / Trống | `poi.OperatorID` | Trống | Trống | Mã số nguyên dương hoặc trống |
| `loai_dong_dien` | Số nguyên / Trống | `Connections[].CurrentTypeID` | Trống | Trống | `{10, 20, 30}` hoặc trống |
| `cong_suat_kw` | Số thực / Trống | `Connections[].PowerKW` | Trống | Trống | `kW`; có thể trống hoặc `≤ 0` |
| `so_dau_sac` | Số nguyên / Trống | `Connections[].Quantity` | Trống | Trống | Đầu sạc; có thể trống hoặc `≤ 0` |

## 7. Bảng sạch dạng rộng (đầu ra của `lam_sach`, lưu ở `data/processed/bang_sach.csv`)

Đầu ra sau 5 bước làm sạch của `BoLamSach` gồm **307.420 dòng × 14 cột** (`COT_KET_QUA`), phủ **116 quốc gia/vùng lãnh thổ** (trong đó có **8 nước ASEAN**: `IDN`, `KHM`, `MMR`, `MYS`, `PHL`, `SGP`, `THA`, `VNM`) trong cửa sổ **2015-2025**. Mỗi dòng biểu diễn một nhóm đầu nối sạc thuộc một trạm OCM, đã ghép trái (`left merge`) theo khoá `(iso3, nam_ghi_nhan)` với Ember và World Bank (305.925 dòng — 99,51% khớp đủ cả 3 nguồn).

| STT | Tên cột | Kiểu | Đơn vị | Miền giá trị | Số ô thiếu sau làm sạch | Ý nghĩa và quy tắc tạo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `poi_id` | `int64` | — | Số nguyên dương | 0 (0%) | Mã trạm sạc OCM; một trạm có thể xuất hiện ở nhiều dòng nếu có nhiều đầu nối |
| 2 | `iso3` | `str` | — | 3 chữ cái in hoa ISO 3166-1 alpha-3 (116 mã) | 0 (0%) | Chuyển từ `ma_quoc_gia` (ISO2) qua bảng tra; bảo toàn Namibia (`"NA"` → `"NAM"`); loại dòng không có ISO3 |
| 3 | `nam_ghi_nhan` | `int64` | năm | Số nguyên trong `[2015, 2025]` | 0 (0%) | Trích năm từ `ngay_tao` (UTC), lọc theo `[nam_dau, nam_cuoi]` trong `cau_hinh.yaml` |
| 4 | `nha_van_hanh` | `string` | — | Tên nhà vận hành chuẩn hoá hoặc trống | 55.859 (18,17%) | Tra `OperatorID` từ `referencedata.json`, gom khoảng trắng thừa; `"(Unknown Operator)"` và chuỗi rỗng quy về `NaN` (giữ trống có chủ ý) |
| 5 | `phan_loai_sac` | `str` | — | `{AC, DC_nhanh, DC_sieu_nhanh}` | 0 (0%) | Tiền tố `"AC"` → `AC`; DC hoặc thiếu loại dòng điện thì phân theo `cong_suat_kw` với 2 ngưỡng trong `cau_hinh.yaml` (`nguong_dc_nhanh_kw`, `nguong_dc_sieu_nhanh_kw`) |
| 6 | `cong_suat_kw` | `float64` | `kW` | Số thực dương (`> 0`) | 0 (0%) | Thiếu hoặc `≤ 0` được điền bằng trung vị theo `loai_dong_dien` (dự phòng: trung vị toàn OCM → `cong_suat_mac_dinh_kw`) |
| 7 | `so_dau_sac` | `Int64` | đầu sạc | Số nguyên dương (`≥ 1`) | 0 (0%) | Thiếu hoặc `≤ 0` được điền bằng `1`, làm tròn về số nguyên; dùng làm trọng số đếm đầu sạc và phát thải gia quyền |
| 8 | `phat_thai_gco2_kwh` | `float64` | `gCO2e/kWh` | Số thực không âm (`≥ 0`), có thể thiếu | 1.491 (0,49%) | Cường độ phát thải lưới điện quốc gia theo năm từ Ember; giữ trống ở các cặp nước-năm thiếu Ember |
| 9 | `ti_trong_tai_tao_pct` | `float64` | `%` | Số thực trong `[0, 100]` (tối đa thực tế `100,005%` do làm tròn nguồn), có thể thiếu | 1.491 (0,49%) | Tỷ trọng điện tái tạo từ Ember; giữ trống khi thiếu Ember |
| 10 | `ti_trong_than_pct` | `float64` | `%` | Số thực trong `[0, 100]`, có thể thiếu | 2.837 (0,92%) | Tỷ trọng điện than từ Ember; giữ trống khi không có dòng `Coal` trong Ember |
| 11 | `dan_so` | `float64` | người | Số dương (`> 0`) | 0 (0%) | Tổng dân số từ World Bank (`SP.POP.TOTL`); lưu dạng `float64` sau bước xoay bảng `pivot_table` |
| 12 | `gdp_usd` | `float64` | USD hiện hành | Số thực dương (`> 0`), có thể thiếu | 26 (<0,01%) | GDP theo giá hiện hành từ World Bank (`NY.GDP.MKTP.CD`); giữ trống ở 4 nước/vùng thiếu GDP |
| 13 | `gdp_dau_nguoi_usd` | `float64` | USD/người | Số thực dương (`> 0`), có thể thiếu | 26 (<0,01%) | Tính bằng `gdp_usd / dan_so` (chia cho `0` trả về `NaN`) |
| 14 | `la_asean` | `bool` | — | `{True, False}` | 0 (0%) | `True` nếu `iso3` nằm trong danh sách `asean` của `cau_hinh.yaml` |

## 8. Bảng kết quả và tệp tổng hợp (`ket_qua/`)

### 8.1. Nhóm bảng tổng hợp mô tả (`b1`-`b3`, đầu ra của `tong_hop` / `PhanTichTongHop`)

- `ket_qua/bang/b1_tong_hop_theo_quoc_gia.csv` (116 dòng × 6 cột): nhóm theo `iso3`.
- `ket_qua/bang/b2_tong_hop_theo_quoc_gia_nam.csv` (702 dòng × 7 cột): nhóm theo `iso3`, `nam_ghi_nhan`.
- `ket_qua/bang/b3_tong_hop_theo_nhom_sac.csv` (3 dòng × 6 cột): nhóm theo `phan_loai_sac`.

Các cột thống kê chung của `b1`-`b3` (ngoài cột khoá nhóm):

| Cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `so_diem_sac` | `int64` | trạm sạc | Số nguyên dương | Số `poi_id` duy nhất trong nhóm |
| `so_dau_sac` | `int64` | đầu sạc | Số nguyên dương | Tổng `so_dau_sac` trong nhóm |
| `cong_suat_trung_vi_kw` | `float64` | `kW` | Số thực dương | Trung vị `cong_suat_kw` của các đầu nối trong nhóm |
| `ty_le_dau_noi_dc_pct` | `float64` | `%` | `[0, 100]` | Tỷ lệ phần trăm số dòng đầu nối có `phan_loai_sac != "AC"` (không gia quyền theo `so_dau_sac`) |
| `phat_thai_trung_binh_gco2_kwh` | `float64` | `gCO2e/kWh` | `≥ 0`, có thể thiếu | Trung bình số học `phat_thai_gco2_kwh` của các dòng trong nhóm |

### 8.2. Bảng xếp hạng và chuẩn hoá quốc gia (`b4_quoc_gia_chuan_hoa.csv`, 116 dòng × 17 cột)

Đầu ra của `PhanTichQuocGia`, mỗi dòng là một quốc gia (`iso3`), tổng hợp toàn cửa sổ 2015-2025 (11 năm).

| Cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `iso3` | `str` | — | 3 chữ cái in hoa | Mã quốc gia ISO3 |
| `so_diem` | `int64` | trạm sạc | `≥ 1` | Tổng số `poi_id` duy nhất của quốc gia trong 2015-2025 |
| `so_dau_sac` | `int64` | đầu sạc | `≥ 1` | Tổng số đầu sạc ghi nhận trong 2015-2025 |
| `dau_sac_moi_nam` | `float64` | đầu sạc/năm | `> 0` | `so_dau_sac` chia số năm cửa sổ (11 năm) |
| `dan_so` | `float64` | người | `> 0`, có thể thiếu | Dân số tại năm gần nhất có dữ liệu của quốc gia |
| `gdp_usd` | `float64` | USD hiện hành | `> 0`, có thể thiếu | GDP tại năm gần nhất có dữ liệu của quốc gia |
| `gdp_dau_nguoi_usd` | `float64` | USD/người | `> 0`, có thể thiếu | `gdp_usd / dan_so` |
| `phat_thai` | `float64` | `gCO2e/kWh` | `≥ 0`, có thể thiếu | Cường độ phát thải lưới điện năm gần nhất có dữ liệu Ember |
| `la_asean` | `bool` | — | `{True, False}` | Cờ quốc gia thuộc khối ASEAN |
| `dau_sac_tren_100k_dan` | `float64` | đầu sạc / 100.000 dân | `> 0`, có thể thiếu | `so_dau_sac / dan_so * 100.000` |
| `dau_sac_tren_ty_usd` | `float64` | đầu sạc / tỷ USD | `> 0`, có thể thiếu | `so_dau_sac / (gdp_usd / 10^9)` |
| `du_dieu_kien` | `bool` | — | `{True, False}` | Đạt đồng thời ngưỡng `dan_so ≥ nguong_dan_so_toi_thieu` và `so_diem ≥ nguong_dau_sac_toi_thieu` (50 nước `True`) |
| `hang_tho` | `float64` | thứ hạng | `1` đến `50` (hoặc `NaN`) | Hạng giảm dần theo `so_dau_sac` trong nhóm `du_dieu_kien` (1 là cao nhất) |
| `hang_theo_dan_so` | `float64` | thứ hạng | `1` đến `50` (hoặc `NaN`) | Hạng giảm dần theo `dau_sac_tren_100k_dan` trong nhóm `du_dieu_kien` |
| `hang_theo_gdp` | `float64` | thứ hạng | `1` đến `50` (hoặc `NaN`) | Hạng giảm dần theo `dau_sac_tren_ty_usd` trong nhóm `du_dieu_kien` |
| `doi_hang_dan_so` | `float64` | bậc hạng | Số nguyên có dấu (hoặc `NaN`) | `hang_tho - hang_theo_dan_so` (dương = tăng hạng khi chuẩn hoá theo dân số) |
| `doi_hang_gdp` | `float64` | bậc hạng | Số nguyên có dấu (hoặc `NaN`) | `hang_tho - hang_theo_gdp` (dương = tăng hạng khi chuẩn hoá theo GDP) |

### 8.3. Bảng cơ cấu công nghệ sạc (`b5`, `b6` - đầu ra của `PhanTichCoCau`)

- `ket_qua/bang/b5_co_cau_theo_nuoc.csv` (116 dòng × 5 cột): cột nhóm là `iso3`.
- `ket_qua/bang/b6_co_cau_theo_nha_van_hanh.csv` (854 dòng × 5 cột): cột nhóm là `nha_van_hanh` (bỏ các dòng thiếu tên nhà vận hành).

| Cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `iso3` / `nha_van_hanh` | `str` | — | Mã ISO3 / Tên nhà vận hành | Đối tượng nhóm, sắp xếp giảm dần theo `so_dau_sac` |
| `so_dau_sac` | `int64` | đầu sạc | `≥ 1` | Tổng số đầu sạc của đối tượng |
| `ty_le_ac_pct` | `float64` | `%` | `[0, 100]` | Tỷ trọng đầu sạc thuộc nhóm `AC` (tính theo `so_dau_sac`) |
| `ty_le_dc_nhanh_pct` | `float64` | `%` | `[0, 100]` | Tỷ trọng đầu sạc thuộc nhóm `DC_nhanh` |
| `ty_le_dc_sieu_nhanh_pct` | `float64` | `%` | `[0, 100]` | Tỷ trọng đầu sạc thuộc nhóm `DC_sieu_nhanh` (tổng 3 cột tỷ lệ bằng `100%`) |

### 8.4. Bảng phát thải bình quân gia quyền theo năm (`b7_phat_thai_gia_quyen_theo_nam.csv`, 11 dòng × 6 cột)

Đầu ra của `PhanTichPhatThaiGiaQuyen`, tính bình quân cường độ phát thải lưới điện với trọng số là `so_dau_sac` mới ghi nhận mỗi năm.

| Cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `nam_ghi_nhan` | `int64` | năm | `2015`-`2025` | Năm ghi nhận trạm sạc |
| `so_dau_sac_moi_toan_cau` | `float64` | đầu sạc | `> 0` | Tổng số đầu sạc mới toàn cầu trong năm |
| `do_phu_toan_cau_pct` | `float64` | `%` | `[0, 100]` | Tỷ lệ đầu sạc mới toàn cầu có dữ liệu phát thải Ember |
| `phat_thai_toan_cau_gco2_kwh` | `float64` | `gCO2e/kWh` | `≥ 0`, có thể thiếu | Phát thải bình quân gia quyền toàn cầu của năm |
| `so_dau_sac_moi_asean` | `float64` | đầu sạc | `≥ 0`, có thể thiếu | Tổng số đầu sạc mới của khối ASEAN trong năm (`NaN` nếu năm đó ASEAN không có ghi nhận, ví dụ 2018) |
| `phat_thai_asean_gco2_kwh` | `float64` | `gCO2e/kWh` | `≥ 0`, có thể thiếu | Phát thải bình quân gia quyền của khối ASEAN trong năm |

### 8.5. Bảng phân rã thay đổi phát thải theo quốc gia (`b8_phan_ra_theo_nuoc.csv`, 108 dòng × 8 cột)

Đầu ra của `PhanTichPhanRa`, so sánh giai đoạn đầu (`2015-2019`) với giai đoạn cuối (`2021-2025`) trên các nước có dữ liệu phát thải.

| Cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `iso3` | `str` | — | 3 chữ cái in hoa | Mã quốc gia ISO3 |
| `ty_trong_dau` | `float64` | tỷ lệ (không thứ nguyên) | `[0, 1]` | Tỷ trọng đầu sạc mới của quốc gia trong tổng toàn cầu giai đoạn 2015-2019 (tổng cả bảng = `1`) |
| `ty_trong_cuoi` | `float64` | tỷ lệ (không thứ nguyên) | `[0, 1]` | Tỷ trọng đầu sạc mới của quốc gia trong tổng toàn cầu giai đoạn 2021-2025 (tổng cả bảng = `1`) |
| `phat_thai_dau` | `float64` | `gCO2e/kWh` | `≥ 0` | Phát thải bình quân gia quyền của quốc gia giai đoạn 2015-2019 (điền từ giai đoạn cuối nếu giai đoạn đầu không có đầu sạc) |
| `phat_thai_cuoi` | `float64` | `gCO2e/kWh` | `≥ 0` | Phát thải bình quân gia quyền của quốc gia giai đoạn 2021-2025 |
| `hieu_ung_co_cau` | `float64` | `gCO2e/kWh` | Số thực (âm hoặc dương) | $(w_{\text{cuối}} - w_{\text{đầu}}) \cdot e_{\text{đầu}}$: đóng góp do thay đổi tỷ trọng lắp đặt giữa các quốc gia |
| `hieu_ung_luoi` | `float64` | `gCO2e/kWh` | Số thực (âm hoặc dương) | $w_{\text{đầu}} \cdot (e_{\text{cuối}} - e_{\text{đầu}})$: đóng góp do lưới điện quốc gia tự sạch hoá |
| `phan_du` | `float64` | `gCO2e/kWh` | Số thực (âm hoặc dương) | $(w_{\text{cuối}} - w_{\text{đầu}}) \cdot (e_{\text{cuối}} - e_{\text{đầu}})$: thành phần tương tác giữa cơ cấu và lưới điện |

### 8.6. Bảng tăng trưởng tích luỹ theo năm (`b9_tang_truong_theo_nam.csv`, 702 dòng × 4 cột)

Đầu ra của `PhanTichTangTruong`, đếm số trạm sạc duy nhất (`poi_id`).

| Cột | Kiểu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `iso3` | `str` | — | 3 chữ cái in hoa | Mã quốc gia ISO3 |
| `nam_ghi_nhan` | `int64` | năm | `2015`-`2025` | Năm ghi nhận trạm sạc |
| `so_diem_sac_moi` | `int64` | trạm sạc | `≥ 1` | Số trạm sạc mới (`poi_id` duy nhất) được ghi nhận trong năm |
| `tich_luy_diem_sac` | `int64` | trạm sạc | `≥ 1` | Tổng cộng dồn `so_diem_sac_moi` từ đầu cửa sổ tới năm tương ứng của quốc gia |

### 8.7. Tệp tổng hợp `ket_qua/tom_tat.json`

Tệp JSON mã hoá UTF-8 có đầy đủ các khoá cấp ngoài theo yêu cầu đồ án: `nhom`, `thanh_vien`, `cau_hoi`, `nguon_du_lieu`, `so_dong_tho` (`496130`), `so_dong_sach` (`307420`), `thong_ke_lam_sach`, `ket_qua`, `hinh` (5 tệp PNG), `bang` (9 tệp CSV), `seed` (`10605`), `phien_ban_python`, `thoi_gian_chay_giay`. Trong đó khoá `ket_qua` (do `tra_loi_cau_hoi` / `CauHoiDeTai.tra_loi` sinh ra) gồm 7 nhóm chỉ số:

- **A1 (Xếp hạng & chuẩn hoá):** `so_nuoc_du_dieu_kien` (nước), các chuỗi `top5_*` (mã ISO3 phân cách dấu phẩy), `so_nuoc_roi_top5_khi_chia_*` (nước), `nuoc_len_hang_nhieu_nhat_khi_chia_dan_so` (mã ISO3), `so_bac_len_hang_nhieu_nhat_khi_chia_dan_so` (bậc).
- **ASEAN:** `so_diem_sac_asean` (trạm), `so_dau_sac_asean` (đầu sạc), `so_nuoc_asean_co_du_lieu` (nước), `nuoc_dan_dau_asean_tren_100k_dan` (ISO3), `dau_sac_tren_100k_dan_*_asean` (đầu sạc/100k dân), `cagr_diem_sac_5_nam_asean_pct` (`%/năm`).
- **A2 (Cơ cấu AC/DC):** `top_nuoc_ty_le_*_pct` (`%`), `nha_van_hanh_lon_dc_*` (tên nhà vận hành và `%`), `nha_van_hanh_lon_chenh_lech_ty_le_dc_diem_phan_tram` (điểm phần trăm).
- **B1 (Nhóm lưới điện):** `nhom_luoi_cua_top_tang_nhanh` (chuỗi đếm 3 nhóm `sach`/`trung_binh`/`nhieu_than`), `nhom_luoi_cua_nuoc_tang_nhanh_nhat`, `trung_vi_tren_100k_luoi_*` (đầu sạc/100k dân).
- **B2 (Tương quan):** `so_nuoc_so_sanh_toan_cau` (nước), 3 hệ số Spearman và 1 tương quan hạng riêng phần kiểm soát GDP/người (không thứ nguyên, miền `[-1, 1]`).
- **C1 (Phát thải gia quyền):** `phat_thai_gia_quyen_*` (`gCO2e/kWh`), `he_so_xu_huong_gia_quyen_toan_cau_gco2_kwh_moi_nam` (`gCO2e/kWh/năm`), `huong_dich_chuyen_gia_quyen_toan_cau` (`"giam"` hoặc `"tang"`).
- **C2 (Phân rã phát thải):** `phan_ra_giai_doan_dau` (`"2015-2019"`), `phan_ra_giai_doan_cuoi` (`"2021-2025"`), `phan_ra_thay_doi_gco2_kwh`, `phan_ra_hieu_ung_co_cau_nuoc_gco2_kwh`, `phan_ra_hieu_ung_luoi_tu_sach_gco2_kwh`, `phan_ra_phan_du_gco2_kwh` (đều đơn vị `gCO2e/kWh`).

## 9. Quy tắc xử lý khuyết tật và ánh xạ `thong_ke_lam_sach`

Thứ tự thực thi cố định trong `BoLamSach`:

| Thứ tự | Lớp xử lý | Khuyết tật xử lý | Cách xử lý | Khoá trong `thong_ke_lam_sach` | Kết quả thực tế |
| --- | --- | --- | --- | --- | --- |
| 1 | `ChuanHoaKieu` | Sai kiểu dữ liệu | Ép `nam`, `gia_tri`, `poi_id`, `cong_suat_kw`, `so_dau_sac` sang số và `ngay_tao` sang `datetime` UTC (`errors="coerce"`) | `kieu_sai` | `0` ô |
| 2 | `ChuanHoaDanhMuc` | Danh mục chưa chuẩn | Đổi mã 2 ký tự (OCM và WB `country.id`) sang ISO3; đổi `OperatorID`, `CurrentTypeID` sang tên chuẩn; quy `"(Unknown Operator)"` về `NaN` | `danh_muc_chuan_hoa` | `1.258.805` ô |
| 3 | `LoaiTrungLap` | Bản ghi trùng lặp | `drop_duplicates(ignore_index=True)` trên toàn bộ 11 cột bảng nạp | `ban_ghi_trung` | `131.545` dòng (131.442 OCM + 103 WB) |
| 4 | `XuLyThieu` | Giá trị thiếu hoặc `≤ 0` (OCM) | Điền `cong_suat_kw` bằng trung vị theo `loai_dong_dien`; điền `so_dau_sac` bằng `1`; giữ trống có chủ ý cho `nha_van_hanh`, Ember, GDP | `gia_tri_thieu` | `80.936` ô |
| 5 | `GhepBang` | Ngoài cửa sổ năm / thiếu khoá / hợp nhất 3 nguồn | Lọc OCM giai đoạn 2015-2025 có đủ `poi_id` và `iso3`; xoay bảng Ember & WB theo `(iso3, nam_ghi_nhan)` rồi `left merge`; tạo `phan_loai_sac`, `gdp_dau_nguoi_usd`, `la_asean` | Ghi nhận trong nhật ký (`dong_bi_loai`) | Loại 25.808 dòng OCM; còn `307.420` dòng sạch |