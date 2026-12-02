# Dữ liệu

Bộ dữ liệu: **Inside Airbnb – Bangkok, danh sách chỗ ở chi tiết (listings), ảnh chụp 22/09/2026**. Nhóm chốt ngày 02/12/2026.

| Mục | Giá trị |
|---|---|
| Tên bộ dữ liệu | Inside Airbnb, Bangkok (Central Thailand, Thailand), `listings.csv.gz` (detailed listings) |
| Trang gốc (link) | https://insideairbnb.com/get-the-data/ |
| Link tải file | https://data.insideairbnb.com/thailand/central-thailand/bangkok/2026-09-22/data/listings.csv.gz |
| Ngày tải | 02/12/2026 (tải thẳng, không cần đăng nhập) |
| Ngày Inside Airbnb thu thập | 23–26/09/2026 (cột `last_scraped`), bản phát hành ngày 22/09/2026 |
| Giấy phép | Creative Commons Attribution 4.0 International (CC BY 4.0), ghi trên trang gốc; dùng lại phải ghi nguồn Inside Airbnb |
| File trong `raw/` | `bangkok_listings_2026-09-22.csv.gz` (18,7 MB nén, 89,5 MB khi giải nén), SHA-256 `87520f84e8ca495f6d48ae144685838c62d17e618e346e9c5e103120232a1f31` |
| Số dòng × số cột | 30.922 × 90 (pandas đọc ra 62 cột số, 28 cột chữ) |
| Biến mục tiêu | `price`: giá thuê một đêm, đơn vị baht (THB), lưu dạng chữ `"$1,601.33"`; bài toán hồi quy |

## Ghi chú khi nạp và làm sạch

Số dưới đây đo bằng pandas trên file trong `raw/` ngày 02/12/2026; notebook 01 phải chạy ra lại đúng các số này.

- Đọc thẳng file nén: `pd.read_csv("data/raw/bangkok_listings_2026-09-22.csv.gz", low_memory=False)`. Không giải nén vào repo (file giải nén vượt 50 MB).
- `price` thiếu ở 2.259 dòng (7,3%), còn 28.663 dòng có giá; trung vị 1.601 THB, nhỏ nhất 88, lớn nhất 1.140.000 THB, nên cần xử lý ngoại lệ và nên lấy log khi làm mô hình.
- 15 cột rỗng hoàn toàn trong bản này: `neighborhood_overview`, `host_since`, `host_response_time`, `host_response_rate`, `host_acceptance_rate`, `host_thumbnail_url`, `host_neighbourhood`, `host_total_listings_count`, `host_verifications`, `neighbourhood`, `neighbourhood_group_cleansed`, `bathrooms`, `calendar_updated`, `license`, `instant_bookable`.
- `review_scores_rating` và `reviews_per_month` thiếu ở 9.972 dòng (32,2%), là các chỗ ở chưa có đánh giá.
- Số phòng tắm chỉ có ở dạng chữ trong `bathrooms_text` (vd `"1.5 baths"`); `amenities` là danh sách dạng JSON.
- 50 quận (`neighbourhood_cleansed`), 81 loại chỗ ở (`property_type`), 4 loại phòng (`room_type`); có `latitude`, `longitude` để vẽ bản đồ.
- `price` là giá đăng tại thời điểm thu thập, không phải giá giao dịch thật.

## Trích dẫn

Inside Airbnb, Bangkok – Detailed listings data, 22/09/2026. Link: https://insideairbnb.com/get-the-data/ (truy cập 02/12/2026).

## Dữ liệu đã làm sạch (`processed/`)

Ba file dưới sinh từ `notebooks/02_lam_sach.ipynb`, không sửa tay. Sinh lại bằng cách chạy lại notebook từ đầu (`jupyter nbconvert --to notebook --execute --inplace notebooks/02_lam_sach.ipynb`); notebook đọc file trong `raw/`, kiểm SHA-256 rồi ghi đè ba file này.

| File | Kích thước | Nội dung |
|---|---|---|
| `processed/clean.csv` | 28.265 dòng × 59 cột, 8,0 MB | dữ liệu sạch, 3 biến phân loại giữ dạng chữ, ô khuyết đã điền bằng trung vị toàn bộ dữ liệu; dùng cho EDA (notebook 03) |
| `processed/clean_encoded.csv` | 28.265 dòng × 128 cột, 10,8 MB | cùng dữ liệu, 3 biến phân loại mã hoá one-hot; notebook 04 chỉ đọc để đo ảnh hưởng của việc điền khuyết trước khi chia tập |
| `processed/model_input.csv` | 28.265 dòng × 59 cột, 7,8 MB | đầu vào của mô hình (notebook 04, 05, demo): cùng dòng, cùng thứ tự, cùng cột với `clean.csv`, nhưng 62.251 ô được điền ở bước 7b, 7c (điểm đánh giá, `beds`, `bedrooms`, `bathrooms`, `bath_shared`) để trống và 76 ô bị chặn ở bước 8b giữ giá trị gốc; điền khuyết và chặn trên làm lại trong pipeline, học trên tập huấn luyện |

Ba file đều dưới 50 MB nên commit thẳng. Biến mục tiêu là `log_price` (= ln `price`); `id`, `host_id`, `price` không dùng làm biến đầu vào. Từng bước làm sạch, lý do và số dòng, số cột trước–sau ở `reports/nhat_ky_lam_sach.md`.
