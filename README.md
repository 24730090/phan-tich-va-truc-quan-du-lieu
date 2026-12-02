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
  processed/    dữ liệu đã làm sạch (clean.csv, clean_encoded.csv), sinh từ notebook 02
  README.md     nguồn, link, ngày tải, giấy phép của bộ dữ liệu
notebooks/
  01_nap_va_mo_ta.ipynb   nạp dữ liệu, số dòng, cột, kiểu, giá trị khuyết
  02_lam_sach.ipynb       làm sạch, mã hoá, xuất data/processed/clean*.csv và reports/nhat_ky_lam_sach.*
  03_eda.ipynb            phân phối, tương quan, so sánh theo nhóm
  04_mo_hinh.ipynb        chia train/test, baseline và các mô hình, kiểm chéo
  05_danh_gia.ipynb       so sánh chỉ số, tầm quan trọng biến, phân tích lỗi
reports/
  figures/      hình xuất từ notebook (PNG) dùng cho báo cáo và slide
  metrics.csv   bảng chỉ số các mô hình
demo/           notebook demo: nạp mô hình đã lưu, dự đoán vài dòng mới
```

Notebook chạy theo thứ tự 01 → 05; mỗi notebook đọc đầu ra của notebook trước, không sửa tay file trong `data/processed/` hay `reports/`.

## Cài đặt

Cần Python 3.10 trở lên.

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
