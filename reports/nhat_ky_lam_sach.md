# Nhật ký làm sạch dữ liệu

Sinh tự động từ `notebooks/02_lam_sach.ipynb`, không sửa tay. Dữ liệu gốc 30.922 dòng × 90 cột → dữ liệu sạch 28.265 dòng × 59 cột (`data/processed/clean.csv`), bản mã hoá 28.265 × 128 (`data/processed/clean_encoded.csv`).

| Bước | Việc làm | Lý do | Trước (dòng × cột) | Sau (dòng × cột) | Chi tiết |
|---|---|---|---|---|---|
| 1 | Bỏ 15 cột rỗng hoàn toàn | Không có giá trị nào trong bản 09/2026, không mang thông tin | 30.922 × 90 | 30.922 × 75 | neighborhood_overview, host_since, host_response_time, host_response_rate, host_acceptance_rate, host_thumbnail_url, host_neighbourhood, host_total_listings_count, host_verifications, neighbourhood, neighbourhood_group_cleansed, bathrooms, calendar_updated, license, instant_bookable |
| 2 | Bỏ 4 cột lộ nhãn | Tính trực tiếp từ giá: trùng giá; tổng báo giá = giá × số đêm; báo giá JSON chứa giá; doanh thu ≈ giá × đêm có khách | 30.922 × 75 | 30.922 × 71 | price_quote_price_per_night, price_quote_total_price, price_quote_raw, estimated_revenue_l365d |
| 3a | Đổi price từ chữ sang số thực | Lưu dạng chữ '$1,601.33'; bỏ '$' và ',' để tính toán được, không chuỗi nào đổi hỏng | 30.922 × 71 | 30.922 × 71 |  |
| 3b | Bỏ dòng thiếu price | Biến mục tiêu không được điền đoán | 30.922 × 71 | 28.663 × 71 | 2.259 dòng (7,3%) |
| 4 | Bỏ cột nhóm 'Đường dẫn' (5 cột) | Chỉ để mở trang web, không mang đặc điểm chỗ ở | 28.663 × 71 | 28.663 × 66 | listing_url, picture_url, host_url, host_profile_url, host_picture_url |
| 4 | Bỏ cột nhóm 'Định danh phụ' (2 cột) | scrape_id một giá trị cho cả bộ; host_profile_id trùng vai host_id | 28.663 × 66 | 28.663 × 64 | scrape_id, host_profile_id |
| 4 | Bỏ cột nhóm 'Văn bản tự do' (5 cột) | Văn bản tự do, đề tài không làm xử lý ngôn ngữ; tên chủ nhà là dữ liệu cá nhân | 28.663 × 64 | 28.663 × 59 | name, description, host_name, host_about, host_location |
| 4 | Bỏ cột nhóm 'Ngày' (6 cột) | Ngày thu thập (4 ngày liền nhau), ngày đánh giá (thông tin đã có ở số đánh giá), ngày của kỳ báo giá | 28.663 × 59 | 28.663 × 53 | last_scraped, calendar_last_scraped, first_review, last_review, price_quote_checkin_date, price_quote_checkout_date |
| 4 | Bỏ cột nhóm 'Hằng hoặc gần hằng' (2 cột) | has_availability chỉ có 't' hoặc trống; source chỉ có 'previous scrape' hoặc trống | 28.663 × 53 | 28.663 × 51 | has_availability, source |
| 4 | Bỏ cột nhóm 'Trùng thông tin đêm ở' (7 cột) | Biến thể của minimum_nights theo lịch (tương quan gần 1); maximum_nights dùng mã 2.147.483.647 cho 'không giới hạn' | 28.663 × 51 | 28.663 × 44 | minimum_minimum_nights, maximum_minimum_nights, minimum_maximum_nights, maximum_maximum_nights, minimum_nights_avg_ntm, maximum_nights_avg_ntm, maximum_nights |
| 5a | Đổi 3 cờ t/f sang 0/1 | Mô hình cần số; giữ nguyên ý nghĩa có/không | 28.663 × 44 | 28.663 × 44 | host_is_superhost, host_has_profile_pic, host_identity_verified |
| 5b | Tách bathrooms_text thành bathrooms (số) và bath_shared (0/1) | Số phòng tắm chỉ có dạng chữ, lẫn thông tin dùng chung | 28.663 × 44 | 28.663 × 45 | 112 dòng khuyết giữ lại cho bước 7 |
| 5c | Đổi amenities (JSON) thành n_amenities và 13 cờ tiện nghi | Danh sách JSON không đưa thẳng vào mô hình được; giữ số tiện nghi và tiện nghi gắn với giá | 28.663 × 45 | 28.663 × 58 | has_pool, has_gym, has_kitchen, has_washer, has_workspace, has_elevator, has_free_parking, has_self_checkin, has_long_term, has_balcony, has_bathtub, has_hot_tub, has_view |
| 5d | Gộp năm + tháng lẻ thành host_user_years, host_years | Một số thực dễ dùng hơn hai cột năm, tháng tách rời | 28.663 × 58 | 28.663 × 56 |  |
| 6 | Bỏ dòng trùng mọi cột trừ id (giữ dòng đầu) | Một chủ nhà đăng nhiều phòng giống hệt nhau; tránh cùng mẫu nằm ở cả tập huấn luyện và kiểm tra | 28.663 × 56 | 28.365 × 56 | 298 dòng, 132 nhóm; không có dòng trùng hoàn toàn hay trùng id |
| 7a | Bỏ dòng thiếu minimum_nights | Chỉ 2 dòng, khuyết cùng lúc mọi thông tin đêm ở | 28.365 × 56 | 28.363 × 56 | 2 dòng |
| 7b | Thêm cờ has_reviews; reviews_per_month = 0; điền điểm đánh giá bằng trung vị | Khuyết vì chỗ ở chưa có đánh giá, không phải lỗi thu thập | 28.363 × 56 | 28.363 × 57 | 8.854 dòng chưa có đánh giá, 61.982 ô điểm được điền |
| 7c | Điền beds, bedrooms (trung vị theo accommodates), bathrooms (trung vị theo room_type) | Chủ nhà không khai; số khách và loại phòng quyết định các số này | 28.363 × 57 | 28.363 × 57 | beds: 375 ô, bedrooms: 16 ô, bathrooms: 112 ô |
| 8a | Bỏ ngoại lệ giá theo Tukey hệ số 3 trên log(price) | Giá phi lý (vd phòng riêng 300.000 THB/đêm); hệ số 1,5 sẽ cắt cả chỗ ở rẻ và cao cấp có thật | 28.363 × 57 | 28.265 × 57 | giữ 70 – 38.173 THB; cắt 0 dòng thấp, 98 dòng cao |
| 8b | Chặn trên bedrooms, beds, bathrooms ở phân vị 99,9 | Vài dòng khai cả toà nhà (tới 50 phòng) dù sức chứa ≤ 16; giữ dòng vì giá hợp lệ | 28.265 × 57 | 28.265 × 57 | bedrooms ≤ 15 (27 dòng); beds ≤ 20 (24 dòng); bathrooms ≤ 10 (25 dòng) |
| 8c | Thêm cờ long_stay (minimum_nights ≥ 28) | Chỗ ở thuê theo tháng có giá một đêm đã trừ giảm giá dài ngày | 28.265 × 57 | 28.265 × 58 | 5.173 dòng có long_stay = 1 |
| 9a | Gom loại chỗ ở dưới 100 dòng vào 'Other' | Nhiều loại chỉ vài dòng, mô hình không học được | 28.265 × 58 | 28.265 × 58 | property_type 77 → 18 mức; 1.094 dòng vào 'Other' |
| 9b | Thêm log_price = ln(price) | price lệch phải mạnh; log gần cân đối, hợp hồi quy | 28.265 × 58 | 28.265 × 59 |  |
| 9c | Mã hoá one-hot 3 biến phân loại (file clean_encoded.csv) | Mô hình scikit-learn cần biến số | 28.265 × 59 | 28.265 × 128 | 50 quận + 18 loại chỗ ở + 4 loại phòng = 72 cột 0/1 |
| 10 | Ghi thêm model_input.csv cho mô hình | Điền khuyết, chặn trên làm lại trong pipeline của notebook 04, học trên tập huấn luyện; tránh dùng thống kê của tập kiểm tra | 28.265 × 59 | 28.265 × 59 | cùng dòng, cột với clean.csv; 62.251 ô đã điền ở 7b, 7c để trống; 76 ô bị chặn ở 8b giữ giá trị gốc |

## Cột của `clean.csv`

| Nhóm | Cột |
|---|---|
| Định danh (không dùng làm biến đầu vào) | id, host_id |
| Mục tiêu | price, log_price |
| Phân loại | neighbourhood_cleansed, property_type, room_type |
| Số và cờ 0/1 | host_is_superhost, host_listings_count, host_has_profile_pic, host_identity_verified, latitude, longitude, accommodates, bedrooms, beds, minimum_nights, availability_30, availability_60, availability_90, availability_365, number_of_reviews, number_of_reviews_ltm, number_of_reviews_l30d, availability_eoy, number_of_reviews_ly, estimated_occupancy_l365d, review_scores_rating, review_scores_accuracy, review_scores_cleanliness, review_scores_checkin, review_scores_communication, review_scores_location, review_scores_value, calculated_host_listings_count, calculated_host_listings_count_entire_homes, calculated_host_listings_count_private_rooms, calculated_host_listings_count_shared_rooms, reviews_per_month, bathrooms, bath_shared, n_amenities, has_pool, has_gym, has_kitchen, has_washer, has_workspace, has_elevator, has_free_parking, has_self_checkin, has_long_term, has_balcony, has_bathtub, has_hot_tub, has_view, host_user_years, host_years, has_reviews, long_stay |
