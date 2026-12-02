# Kết quả mô hình

Sinh tự động từ `notebooks/05_danh_gia.ipynb` (đọc kết quả `notebooks/04_mo_hinh.ipynb`), không sửa tay. Tập huấn luyện 22.612 dòng, tập kiểm tra 5.653 dòng (chia ngẫu nhiên 80/20, `random_state=42`); biến mục tiêu `log_price`; kiểm chéo `KFold` 5 lần trên tập huấn luyện.

## Bảng chỉ số

| Mô hình | R² kiểm chéo (TB ± ĐLC) | RMSE kiểm chéo (log) | MAE kiểm chéo (log) | R² huấn luyện | R² kiểm tra | RMSE kiểm tra (log) | MAE kiểm tra (log) | MAE kiểm tra (THB) | RMSE kiểm tra (THB) | MdAPE kiểm tra | Tham số tốt nhất | Thời gian học (giây) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cơ sở (trung bình) | 0,000 ± 0,000 | 0,740 | 0,567 | 0,000 | 0,000 | 0,730 | 0,564 | 1.312 | 2.769 | 45,2% | — | 0,1 |
| Hồi quy tuyến tính đa biến | 0,604 ± 0,017 | 0,465 | 0,337 | 0,610 | 0,610 | 0,456 | 0,330 | 858 | 2.014 | 25,1% | — | 0,2 |
| Hồi quy đa thức + Ridge | 0,636 ± 0,017 | 0,446 | 0,321 | 0,645 | 0,647 | 0,434 | 0,314 | 792 | 1.849 | 23,5% | alpha=1; degree=2 | 0,1 |
| Rừng ngẫu nhiên | 0,774 ± 0,008 | 0,352 | 0,233 | 0,970 | 0,792 | 0,333 | 0,223 | 594 | 1.621 | 14,8% | max_features=0,333; min_samples_leaf=1 | 33,2 |

## Con số chính

- Mô hình tốt nhất theo R² kiểm chéo: **Rừng ngẫu nhiên**, R² kiểm chéo 0,774 ± 0,008, R² tập kiểm tra **0,792** (R² trên tập huấn luyện 0,970).
- Sai số trên tập kiểm tra: MAE **594 THB** một đêm, RMSE 1.621 THB, MdAPE **14,8%** (một chỗ ở điển hình bị đoán lệch khoảng chừng ấy phần trăm).
- So với mô hình cơ sở (đoán trung bình): R² kiểm tra 0,000, MAE 1.312 THB, MdAPE 45,2%; mô hình tốt nhất giảm MAE 55%.
- So với hồi quy tuyến tính đa biến: R² kiểm tra 0,610, MAE 858 THB, MdAPE 25,1%.
- Hồi quy đa thức + Ridge (alpha=1; degree=2): R² kiểm tra 0,647.

## Biến quan trọng nhất (permutation importance trên tập kiểm tra)

| Hạng | Biến | Cột | R² giảm khi xáo trộn |
|---|---|---|---|
| 1 | Sức chứa (số khách) | `accommodates` | 0,188 ± 0,002 |
| 2 | Số phòng ngủ | `bedrooms` | 0,145 ± 0,003 |
| 3 | Có hồ bơi | `has_pool` | 0,100 ± 0,002 |
| 4 | Số đêm tối thiểu | `minimum_nights` | 0,096 ± 0,002 |
| 5 | Vĩ độ | `latitude` | 0,085 ± 0,001 |
| 6 | Kinh độ | `longitude` | 0,066 ± 0,001 |
| 7 | Số phòng tắm | `bathrooms` | 0,037 ± 0,001 |
| 8 | Loại phòng | `room_type` | 0,033 ± 0,000 |
| 9 | Có bồn tắm | `has_bathtub` | 0,030 ± 0,001 |
| 10 | Số chỗ ở của chủ nhà | `host_listings_count` | 0,027 ± 0,001 |

## Kiểm chéo theo chủ nhà (GroupKFold 5 lần theo `host_id`)

- Hồi quy tuyến tính đa biến: R² 0,578 ± 0,021 (KFold ngẫu nhiên: 0,604).
- Rừng ngẫu nhiên: R² 0,653 ± 0,043 (KFold ngẫu nhiên: 0,774).

## Rò rỉ khi điền khuyết trước khi chia tập

- Hồi quy tuyến tính đa biến: R² kiểm chéo khi dùng dữ liệu điền sẵn trên toàn bộ 0,6042, khi điền trong pipeline 0,6040, chênh +0,0001.
- Rừng ngẫu nhiên: R² kiểm chéo khi dùng dữ liệu điền sẵn trên toàn bộ 0,7735, khi điền trong pipeline 0,7738, chênh -0,0002.

## Sai số theo nhóm (tập kiểm tra, mô hình tốt nhất)

| Nhóm | Mức | Số chỗ ở | MAE (THB) | MdAPE | Sai lệch trung vị có dấu |
|---|---|---|---|---|---|
| Loại phòng | Entire home/apt | 3.815 | 608 | 13,0% | 1,6% |
| Loại phòng | Hotel room | 55 | 1.063 | 35,9% | 6,8% |
| Loại phòng | Private room | 1.692 | 566 | 19,4% | 5,1% |
| Loại phòng | Shared room | 91 | 276 | 15,0% | 4,2% |
| Khoảng giá (THB) | < 800 | 759 | 260 | 25,3% | 25,1% |
| Khoảng giá (THB) | 800–1.500 | 1.824 | 229 | 12,8% | 8,9% |
| Khoảng giá (THB) | 1.500–3.000 | 1.987 | 352 | 11,5% | -2,6% |
| Khoảng giá (THB) | 3.000–6.000 | 754 | 920 | 18,2% | -11,2% |
| Khoảng giá (THB) | ≥ 6.000 | 329 | 4.103 | 31,7% | -31,0% |

## Hình

- `reports/figures/model_du_doan_thuc_te.png`
- `reports/figures/model_duong_hoc.png`
- `reports/figures/model_loi_theo_nhom.png`
- `reports/figures/model_phan_du.png`
- `reports/figures/model_so_sanh.png`
- `reports/figures/model_tam_quan_trong.png`
