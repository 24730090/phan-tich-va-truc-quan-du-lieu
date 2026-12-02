# Số liệu chính từ phân tích thăm dò (EDA)

Sinh tự động từ `notebooks/03_eda.ipynb` (đọc `data/processed/clean.csv`), không sửa tay. Dữ liệu: 28.265 chỗ ở. Số kiểu Việt Nam: dấu chấm ngăn nghìn, dấu phẩy thập phân. Giá là giá đăng một đêm, đơn vị baht (THB).

## 1. Phân phối giá (hình `eda_01_phan_phoi_gia.png`)

- Trung vị 1.600 THB, trung bình 2.370 THB, Q1–Q3 1.043–2.552 THB, nhỏ nhất 88, lớn nhất 37.150 THB.
- Độ lệch (skewness) của giá 5,21, của ln(giá) 0,63; độ nhọn 39,08 → 0,94.
- Trung bình > trung vị: phân phối lệch phải, nên mô hình dự đoán `log_price`.

## 2. Giá theo loại phòng (hình `eda_02_gia_theo_loai_phong.png`)

| Loại phòng | Số chỗ ở | Tỉ lệ | Giá trung vị (THB) |
|---|---|---|---|
| Phòng khách sạn | 271 | 1% | 1.920 |
| Nguyên căn | 18.883 | 66,8% | 1.754 |
| Phòng riêng | 8.595 | 30,4% | 1.340 |
| Phòng ở chung | 516 | 1,8% | 406 |

- Kruskal–Wallis trên ln(giá): H = 2.046,2, p < 0,001, ε² = 0,072; ANOVA một chiều: F = 885,3, p < 0,001.

## 3. Giá theo quận (hình `eda_03_gia_theo_quan.png`, `eda_04_ban_do_gia.png`)

- 50 quận; 15 quận nhiều chỗ ở nhất chiếm 78,9% số chỗ ở.
- Trong 34 quận có từ 100 chỗ ở: đắt nhất Parthum Wan (2.579 THB, 664 chỗ), Vadhana (2.236 THB, 4.092 chỗ), Samphanthawong (2.200 THB, 319 chỗ); rẻ nhất Bang Sue (988 THB, 421 chỗ), Thon buri (905 THB, 508 chỗ), Bang Phlat (772 THB, 459 chỗ).
- Kruskal–Wallis theo quận: H = 4.471,1, p < 0,001, ε² = 0,157; ANOVA: F = 83,6, p < 0,001.
- Khoảng cách tới tâm quận Parthum Wan (toạ độ trung vị các chỗ ở trong quận): Spearman ρ = -0,334. Giá trung vị theo khoảng cách: 0–2 km 2.185 THB (3.813 chỗ); 2–5 km 1.800 THB (10.952 chỗ); 5–10 km 1.300 THB (9.571 chỗ); 10–20 km 1.112 THB (3.398 chỗ); > 20 km 1.207 THB (531 chỗ).

## 4. Tương quan với ln(giá) (hình `eda_05_tuong_quan_spearman.png`, `eda_06_tuong_quan_nhom_bien.png`)

| Biến | Spearman ρ | Pearson r | Mức (bảng Bài 5) |
|---|---|---|---|
| `accommodates` | 0,534 | 0,554 | vừa |
| `bedrooms` | 0,496 | 0,455 | yếu |
| `beds` | 0,418 | 0,337 | yếu |
| `bathrooms` | 0,396 | 0,387 | yếu |
| `has_bathtub` | 0,299 | 0,292 | không |
| `long_stay` | -0,235 | -0,203 | không |
| `minimum_nights` | -0,218 | -0,163 | không |
| `n_amenities` | 0,215 | 0,209 | không |

- Trong 52 biến số của `clean.csv`, 4 biến có |ρ| ≥ 0,3 (`accommodates`, `bedrooms`, `beds`, `bathrooms`); 18 biến có |ρ| ≥ 0,1; còn lại dưới 0,3 là mức «không tương quan» theo bảng Bài 5.
- Biến dẫn xuất khoảng cách tới tâm: ρ = -0,334, đứng thứ 5 nếu xếp chung.
- Nhóm kích thước: ρ giữa các biến trong nhóm từ 0,57 tới 0,75.
- Nhóm số ngày trống: ρ giữa các biến trong nhóm từ 0,61 tới 0,97.
- Nhóm đánh giá: ρ giữa các biến trong nhóm từ 0,7 tới 0,9.
- Nhóm chủ nhà: ρ giữa các biến trong nhóm từ 0,72 tới 0,96.

## 5. Sức chứa (hình `eda_07_gia_theo_suc_chua.png`)

- Giá trung vị theo số khách: 1: 576 THB; 2: 1.323 THB; 3: 1.700 THB; 4: 2.339 THB; 5: 2.860 THB; 6: 3.600 THB; 7–8: 4.185 THB; 9–10: 6.034 THB; 11–16: 7.292 THB.
- Chỗ ở 4 khách có giá trung vị gấp 1,77 lần chỗ ở 2 khách; Spearman ρ(accommodates, ln giá) = 0,534.

## 6. Thuê dài ngày và đánh giá (hình `eda_08_long_stay_danh_gia.png`)

- Thuê dài ngày (≥ 28 đêm, 5.173 chỗ): trung vị 1.146 THB so với 1.740 THB (-34,1%); Mann–Whitney p < 0,001, rank-biserial r = -0,351.
- Chưa có đánh giá (8.805 chỗ): trung vị 1.603 THB; đã có: 1.600 THB (-0,2%); Mann–Whitney p = 0,542, rank-biserial r = -0,005 (Welch t-test trên ln giá p = 0,016: trung bình khác rất ít, trung vị không khác).
- Tỉ lệ thuê dài ngày: Nguyên căn 23,8%; Phòng khách sạn 0,7%; Phòng riêng 7,8%; Phòng ở chung 0,6%. Chỉ xét nguyên căn: trung vị 1.162 THB (dài ngày) so với 1.963 THB (ngắn ngày).

## 7. Tiện nghi (hình `eda_09_tien_nghi.png`)

| Tiện nghi | % chỗ ở có | Chênh trung vị (mọi chỗ ở) | Chênh trung vị (chỉ nguyên căn) |
|---|---|---|---|
| Bồn tắm | 12,3% | 88,6% | 85% |
| Bồn nước nóng | 10,2% | 51,1% | 38,5% |
| Bếp | 74% | 39,4% | 39,6% |
| Hồ bơi | 56,7% | 18% | -16,7% |
| Đỗ xe miễn phí | 58% | 11,4% | 6,9% |
| Chỗ làm việc | 66,2% | 10,5% | 4,7% |
| Ban công | 31,3% | 10,5% | 3,5% |
| Có view đẹp | 12% | 10,4% | 3,8% |
| Phòng gym | 54,7% | 10% | -21,5% |
| Tự nhận phòng | 47,4% | 9,1% | 15,8% |
| Máy giặt | 76,8% | 9,1% | -3,8% |
| Cho ở dài hạn | 46,3% | 7,5% | 5,2% |
| Thang máy | 44,6% | 6,1% | -9,6% |

- Spearman ρ(n_amenities, ln giá) = 0,215.

## 8. Loại chỗ ở (hình `eda_10_loai_cho_o.png`)

- Đắt nhất: Entire home (4.286 THB); rẻ nhất: Shared room in hostel (390 THB).
- Kruskal–Wallis: H = 4.142, p < 0,001, ε² = 0,146.

## 9. Biến quan trọng (bảng `reports/bien_quan_trong.csv`)

- `neighbourhood_cleansed` (ε² Kruskal–Wallis = 0,157): Giá khác nhau rõ giữa các mức: H = 4.471, ANOVA F = 83,6, p < 0,001.
- `property_type` (ε² Kruskal–Wallis = 0,146): Giá khác nhau rõ giữa các mức: H = 4.142, ANOVA F = 345,5, p < 0,001.
- `room_type` (ε² Kruskal–Wallis = 0,072): Giá khác nhau rõ giữa các mức: H = 2.046, ANOVA F = 885,3, p < 0,001.
- `accommodates` (Spearman ρ = 0,534): Tương quan cao nhất (mức vừa theo Bài 5); giá trung vị tăng đều theo số khách.
- `bedrooms` (Spearman ρ = 0,496): Mức yếu, sát ngưỡng vừa; ρ với accommodates = 0,67 (dưới 0,8) nên vẫn thêm thông tin.
- `beds` (Spearman ρ = 0,418): Mức yếu; ρ với accommodates = 0,75, nhóm kích thước chưa tới mức trùng mạnh (0,8); mô hình tuyến tính nên dùng Ridge.
- `bathrooms` (Spearman ρ = 0,396): Mức yếu; nhiều phòng tắm gắn với chỗ ở lớn, cao cấp.
- `n_amenities` (Spearman ρ = 0,215): Chỗ ở nhiều tiện nghi đắt hơn.
- `minimum_nights` (Spearman ρ = -0,218): Số đêm tối thiểu cao thì giá một đêm thấp; ρ với long_stay = 0,71.
- `bath_shared` (Spearman ρ = -0,195): Phòng tắm dùng chung kéo giá xuống.
- `availability_365` (Spearman ρ = -0,135): Đại diện nhóm số ngày trống (nhóm có cặp tương quan ≥ 0,8), |ρ| cao nhất nhóm.
- `calculated_host_listings_count_entire_homes` (Spearman ρ = 0,133): Đại diện nhóm số chỗ ở của chủ nhà (nhóm có cặp ≥ 0,8).
- `review_scores_location` (Spearman ρ = 0,109): Điểm đánh giá duy nhất có |ρ| ≥ 0,1.
- `long_stay` (rank-biserial r = -0,351): Thuê dài ngày rẻ hơn rõ, kể cả khi chỉ xét nguyên căn (chênh trung vị -34,1%; chỉ nguyên căn -40,8%).
- `has_bathtub` (rank-biserial r = 0,526): Chênh giá lớn nhất trong 13 tiện nghi, giữ nguyên khi chỉ xét nguyên căn (chênh trung vị 88,6%; chỉ nguyên căn 85%).
- `has_hot_tub` (rank-biserial r = 0,367): Ít chỗ ở có nhưng đắt hơn rõ, kể cả trong nhóm nguyên căn (chênh trung vị 51,1%; chỉ nguyên căn 38,5%).
- `has_kitchen` (rank-biserial r = 0,268): Đắt hơn rõ, kể cả trong nhóm nguyên căn (chênh trung vị 39,4%; chỉ nguyên căn 39,6%).
