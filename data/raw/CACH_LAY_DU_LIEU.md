# Hướng dẫn cách lấy dữ liệu

Tuy dữ liệu không có nguồn nào hơn 200MB, nhưng nhóm quyết định bổ sung thêm cách lấy dữ liệu vì dữ liệu phải qua nhiều thaon tác mới có thể trích xuất được như hiện tại 

## 1. Open Charge Map (OCM)
- Nguồn: https://github.com/openchargemap/ocm-export (bản dump, cập nhật tới 22/04/2026)
- Ngày tải: 2026-11-29
- Giấy phép: POI có Data Provider ID 1 theo giấy phép dữ liệu OCM. Nhà cung cấp khác theo trường License trong referencedata.json. Chỉ dùng cho học tập.
- Cách lấy:
  1. `git clone --depth 1 https://github.com/openchargemap/ocm-export.git` (đặt ngoài repo)
  2. `python gop_ocm.py` -> Tạo data/raw/ocm/poi.jsonl.gz và chép referencedata.json
- Ghi chú: Mỗi dòng của poi.jsonl.gz là một trạm nguyên bản trong khoá `poi`, thêm khoá `iso2` lấy từ tên thư mục quốc gia.
- Số dòng: 266.689 | Kích thước: 34MB | SHA-256: 6f0c483959db4d0596402846d86282258c5855e356787348ef34de8c949640e8

## 2. Ember Yearly Electricity Data
- Nguồn: https://ember-energy.org/data/yearly-electricity-data/ (cập nhật tới 07/2026)
- Ngày tải: 2026-11-29 | Giấy phép: CC-BY-4.0
- Cách lấy: Tải "Yearly electricity data - Global (CSV)" bằng trình duyệt, đặt vào data/raw/ember/, giữ nguyên tên tệp.
- Số dòng: 104.170 (bao gồm dòng tiêu đề) | Kích thước: 16MB | SHA-256: 43db1b75e3ae16eff5fc62a4bfa1f10876efa24af953e0069a939441ea95c616

## 3. World Bank API và bảng tra quốc gia
- Nguồn: https://api.worldbank.org/v2/country/all/indicator/{SP.POP.TOTL | NY.GDP.MKTP.CD}, giai đoạn 2000-2025. Bảng tra: https://api.worldbank.org/v2/country
- Ngày tải: 2026-11-29 | Giấy phép: CC BY 4.0
- Cách lấy:
  1. `python tai_world_bank.py` (phân trang, mỗi trang lưu một tệp JSON trong `data/raw/world_bank/`, chạy lại sẽ đọc từ bộ đệm).
  2. `python tai_bang_tra_quoc_gia.py` -> Lưu bảng tra vào `data/external/bang_tra_quoc_gia.json`.
- Số dòng: 13.832 | Số trang: 14 | Kích thước: 3.1MB