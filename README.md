# 📦 Hệ Thống Quản Lý Kho Hàng Hóa

Ứng dụng quản lý kho hàng hóa được xây dựng bằng Streamlit, hỗ trợ quản lý nhập kho, xuất kho và theo dõi tồn kho.

## ✨ Tính năng

- **Quản lý sản phẩm**: Thêm, xem danh sách sản phẩm
- **Nhập kho**: Tạo phiếu nhập kho với thông tin nhà cung cấp
- **Xuất kho**: Tạo phiếu xuất kho với kiểm tra tồn kho tự động
- **Theo dõi tồn kho**: Xem tồn kho hiện tại của tất cả sản phẩm
- **Lịch sử giao dịch**: Xem lịch sử nhập/xuất kho
- **Báo cáo**: Báo cáo tổng hợp và biểu đồ thống kê

## 🚀 Cài đặt

### Yêu cầu hệ thống
- Python 3.7 trở lên
- pip (Python package manager)

### Các bước cài đặt

1. **Cài đặt các thư viện cần thiết:**
```bash
pip install -r requirements.txt
```

2. **Chạy ứng dụng:**
```bash
streamlit run app.py
```

3. **Mở trình duyệt:**
Ứng dụng sẽ tự động mở tại địa chỉ: `http://localhost:8501`

## 📖 Hướng dẫn sử dụng

### 1. Thêm sản phẩm
- Vào menu **"➕ Thêm sản phẩm"**
- Điền thông tin: Mã sản phẩm, Tên sản phẩm, Đơn vị tính
- Nhấn **"➕ Thêm sản phẩm"**

### 2. Nhập kho
- Vào menu **"📥 Nhập kho"**
- Chọn sản phẩm cần nhập
- Điền số lượng, đơn giá, nhà cung cấp
- Nhấn **"📥 Lưu phiếu nhập"**

### 3. Xuất kho
- Vào menu **"📤 Xuất kho"**
- Chọn sản phẩm cần xuất
- Hệ thống sẽ hiển thị tồn kho hiện tại
- Điền số lượng (không được vượt quá tồn kho), đơn giá, khách hàng
- Nhấn **"📤 Lưu phiếu xuất"**

### 4. Xem tồn kho
- Vào menu **"📊 Tồn kho"**
- Xem danh sách tồn kho của tất cả sản phẩm
- Sử dụng tìm kiếm và lọc để tìm sản phẩm cụ thể
- Xem biểu đồ tồn kho

### 5. Lịch sử giao dịch
- **"📈 Lịch sử nhập"**: Xem tất cả phiếu nhập kho
- **"📉 Lịch sử xuất"**: Xem tất cả phiếu xuất kho
- Có thể lọc theo sản phẩm cụ thể

### 6. Báo cáo
- Vào menu **"📑 Báo cáo"**
- Xem tổng quan thống kê
- Xem biểu đồ so sánh nhập/xuất
- Xem top sản phẩm nhập/xuất nhiều nhất

## 📁 Cấu trúc dự án

```
03. App3/
├── app.py              # File chính chứa giao diện Streamlit
├── database.py         # Module quản lý database SQLite
├── requirements.txt    # Danh sách thư viện cần thiết
├── README.md          # File hướng dẫn này
└── inventory.db       # Database SQLite (tự động tạo khi chạy lần đầu)
```

## 🗄️ Cấu trúc Database

### Bảng `products`
- `id`: ID tự động
- `code`: Mã sản phẩm (duy nhất)
- `name`: Tên sản phẩm
- `unit`: Đơn vị tính
- `created_at`: Ngày tạo

### Bảng `imports`
- `id`: ID tự động
- `product_id`: ID sản phẩm (khóa ngoại)
- `quantity`: Số lượng nhập
- `price`: Đơn giá
- `supplier`: Nhà cung cấp
- `note`: Ghi chú
- `created_at`: Ngày nhập

### Bảng `exports`
- `id`: ID tự động
- `product_id`: ID sản phẩm (khóa ngoại)
- `quantity`: Số lượng xuất
- `price`: Đơn giá
- `customer`: Khách hàng
- `note`: Ghi chú
- `created_at`: Ngày xuất

## 🔧 Công nghệ sử dụng

- **Streamlit**: Framework xây dựng giao diện web
- **SQLite**: Database lưu trữ dữ liệu
- **Pandas**: Xử lý dữ liệu
- **Plotly**: Vẽ biểu đồ tương tác

## 📝 Lưu ý

- Database sẽ được tạo tự động khi chạy ứng dụng lần đầu
- Tồn kho được tính tự động: Tồn kho = Tổng nhập - Tổng xuất
- Hệ thống sẽ kiểm tra tồn kho trước khi cho phép xuất kho
- Không thể xóa sản phẩm đã có lịch sử nhập/xuất

## 🐛 Xử lý lỗi

Nếu gặp lỗi khi cài đặt hoặc chạy ứng dụng:

1. Kiểm tra Python version: `python --version` (cần >= 3.7)
2. Cài đặt lại thư viện: `pip install --upgrade -r requirements.txt`
3. Xóa file `inventory.db` và chạy lại để tạo database mới

## 📧 Liên hệ

Nếu có thắc mắc hoặc góp ý, vui lòng liên hệ qua GitHub Issues.

---

**Chúc bạn sử dụng ứng dụng hiệu quả!** 🎉
