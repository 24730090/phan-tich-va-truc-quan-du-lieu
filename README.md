# Đồ án môn Phân tích và trực quan dữ liệu (IE313)

Đồ án môn **Phân tích và trực quan dữ liệu (IE313)**, lớp IE313.G12.CN2.CNTT, CITD – Trường ĐH Công nghệ Thông tin, ĐHQG-HCM. Giảng viên: thầy Phạm Thế Sơn.

Đề tài: **Phân tích dự đoán giá thuê chỗ ở Airbnb tại Bangkok bằng hồi quy và rừng ngẫu nhiên**. Bộ dữ liệu: Inside Airbnb, Bangkok, ảnh chụp 22/09/2026 (CC BY 4.0), chi tiết ở [data/README.md](data/README.md).

## Nhóm

| Thành viên | MSSV | Phụ trách chính |
|---|---|---|
| Nguyễn Ngọc Danh | 24730090 | Làm sạch, mô hình, đánh giá, demo |
| Lê Minh Tiến | 24730145 | Chọn và mô tả bộ dữ liệu, phân tích thăm dò (EDA) |

## Cấu trúc thư mục

```
data/
  raw/          file gốc tải về, không sửa tay
  processed/    sinh từ notebook 02: clean.csv, clean_encoded.csv (EDA), model_input.csv (mô hình)
  README.md     nguồn, link, ngày tải, giấy phép của bộ dữ liệu
src/
  modeling.py   danh sách biến, nạp và chia dữ liệu, lớp điền khuyết/chặn trên tự viết, dựng Pipeline các mô hình
notebooks/
  01_nap_va_mo_ta.ipynb   nạp dữ liệu, số dòng, cột, kiểu, giá trị khuyết
  02_lam_sach.ipynb       làm sạch, mã hoá, xuất data/processed/*.csv và reports/nhat_ky_lam_sach.*
  03_eda.ipynb            phân tích thăm dò: phân phối, tương quan, so sánh theo nhóm
  04_mo_hinh.ipynb        chia train/test, mô hình cơ sở, hồi quy tuyến tính, đa thức + Ridge, rừng ngẫu nhiên,
                          kiểm chéo, GridSearchCV, GroupKFold theo chủ nhà, lưu mô hình
  05_danh_gia.ipynb       hình so sánh, dự đoán–thực tế, phần dư, tầm quan trọng biến, đường học, lỗi theo nhóm
reports/
  figures/      hình xuất từ notebook (PNG) dùng cho báo cáo và slide (model_*.png từ notebook 05)
  metrics.csv   bảng chỉ số các mô hình (notebook 04)
  ket_qua_mo_hinh.md   số liệu chính của phần mô hình cho báo cáo (notebook 05)
models/         mô hình đã lưu (best.joblib, linear.joblib), không đưa lên git, sinh lại bằng notebook 04
demo/
  demo.ipynb    demo khi báo cáo: nạp models/best.joblib, dự đoán giá cho chỗ ở nhập tay và vài dòng tập kiểm tra
```

Notebook chạy theo thứ tự 01 → 05; mỗi notebook đọc đầu ra của notebook trước, không sửa tay file trong `data/processed/` hay `reports/`. Mọi bước tiền xử lý học từ dữ liệu (điền khuyết, chặn trên, chuẩn hoá, one-hot) nằm trong `Pipeline` của `src/modeling.py`, nên kiểm chéo và tập kiểm tra không dùng thống kê của phần dữ liệu đang chấm.

## Chạy lại từ đầu

Chạy từ thư mục gốc của repo (đã cài môi trường ở mục dưới):

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/02_lam_sach.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/04_mo_hinh.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/05_danh_gia.ipynb
jupyter nbconvert --to notebook --execute --inplace demo/demo.ipynb
```

Thời gian đo trên máy 8 nhân (notebook 04, 05 chạy song song 4 tiến trình): notebook 02 khoảng 6 giây; notebook 04 khoảng 7–8 phút (đo 7,1 và 7,6 phút ở hai lần chạy, phần lớn là GridSearchCV của rừng ngẫu nhiên); notebook 05 khoảng 4–5 phút (đo 3,8 và 4,8 phút, phần lớn là permutation importance và đường học); demo khoảng 6 giây kể cả khởi động kernel. Notebook 05 và demo cần `models/best.joblib` do notebook 04 sinh ra (147 MB, nén joblib mức 3).

## Cài đặt

Cần Python 3.11 trở lên (nhóm chạy trên Python 3.13); `requirements.txt` ghim đúng phiên bản đã chạy.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook                 # hoặc mở thư mục bằng PyCharm
```

## Quy ước làm việc

- Mỗi người commit bằng tài khoản GitHub của mình, commit nhỏ, message tiếng Việt ngắn gọn.
- File gốc trong `data/raw/` giữ nguyên như lúc tải; mọi bước biến đổi nằm trong notebook.
- Mọi con số trong báo cáo, slide lấy từ `reports/metrics.csv` và hình trong `reports/figures/` của lần chạy thật.
