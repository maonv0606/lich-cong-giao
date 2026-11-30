# Lịch Phụng Vụ Công Giáo - Web App Tự Động Thêm Vào Lịch (iOS & Android)

Hệ thống Web App giúp người dùng thông thường **chỉ cần vào trang Web trên điện thoại và bấm 1 Chạm** là toàn bộ ngày lễ Công giáo sẽ được tự động thêm vào ứng dụng Lịch của **iPhone (Apple Calendar)** hoặc **Android (Google Calendar)** kèm chuông báo nhắc lễ.

---

## 🌟 Trải Nghiệm Của Người Dùng (1 Chạm - Cực Kỳ Dễ Dàng)

Khi người dùng mở trang Web trên điện thoại:

1. **Người dùng iPhone / iPad (iOS)**:
   - Chỉ cần bấm vào nút đen: **"Thêm vào Lịch iPhone / iPad (Apple)"**.
   - Trình duyệt Safari sẽ tự động kích hoạt hộp thoại hệ thống: **"Đăng ký lịch 'Lịch Phụng Vụ Công Giáo'?"**
   - Người dùng bấm nút **"Đăng ký" (Subscribe)** -> **XONG!**
   - Không cần cài app, không cần cấu hình tài khoản, không cần copy link.

2. **Người dùng Android / Máy tính (Google Calendar)**:
   - Bấm vào nút xanh: **"Thêm vào Google Calendar"**.
   - Màn hình Google Calendar mở ra với thông báo: **"Thêm lịch này vào tài khoản của bạn?"**
   - Người dùng bấm **"Thêm" (Add)** -> **XONG!** Lịch tự động đồng bộ về app Google Calendar trên điện thoại.

---

## 🔔 Khi Apple Calendar không hiện thông báo

Link `.ics`/`webcal://` cung cấp sự kiện và thời điểm nhắc; người dùng vẫn cần cho phép thông báo trên thiết bị:

1. Mở **Lịch → Danh sách lịch → ⓘ cạnh Lịch Phụng Vụ Công Giáo → bật Cảnh báo sự kiện (Event Alerts)**. Xem [hướng dẫn Apple về cảnh báo lịch đăng ký](https://support.apple.com/guide/iphone/iph3d1110d4/ios).
2. Vào **Cài đặt → Thông báo → Lịch**, bật **Cho phép thông báo** và chọn âm thanh, biểu ngữ. Kiểm tra mục **Tùy chỉnh thông báo → Sự kiện sắp tới**. Xem [hướng dẫn thông báo Lịch của Apple](https://support.apple.com/guide/iphone/iphdafdf98a1/ios).
3. Kiểm tra chế độ Tập trung nếu thông báo vẫn bị ẩn hoặc im lặng.

Feed hiện chỉ đưa **Lễ Trọng và Lễ Buộc** vào điện thoại; các ngày khác chỉ hiển thị trên web. Mỗi sự kiện trong feed có hai `VALARM`: **20:00 hôm trước** (`-PT4H`) và **07:00 ngày lễ** (`PT7H`), tính từ 00:00 của sự kiện cả ngày theo múi giờ thiết bị. Trên thiết bị dùng múi giờ Việt Nam, đây là giờ Việt Nam. Cách tính dựa trên [RFC 5545, mục 3.8.6.3](https://datatracker.ietf.org/doc/html/rfc5545#section-3.8.6.3).

Sau khi cập nhật mã nguồn, khởi động lại máy chủ để tạo lại `/calendar.ics`. Apple Calendar có thể cần thời gian tải lại lịch đăng ký; cập nhật feed không đồng nghĩa có thông báo ngay. Nếu lịch vẫn dùng dữ liệu cũ, hủy đăng ký **riêng bộ lịch này** rồi thêm lại và bật Cảnh báo sự kiện. Bản sửa chuyển sang UID cố định theo ngày; thêm lại lịch cũng giúp loại bỏ sự kiện cũ nếu xuất hiện trùng trong lần chuyển đổi này. Cần thử trên iPhone với một sự kiện có thời điểm nhắc còn ở tương lai để xác nhận thông báo thực tế.

---

## 🚀 Cách Chạy Web Server

### Khởi chạy nhanh bằng Python:
```bash
python3 app.py
```
Máy chủ sẽ chạy tại: **`http://localhost:8080`** (hoặc địa chỉ IP mạng nội bộ của bạn, ví dụ `http://192.168.1.x:8080`).

---

## 📱 Các Tính Năng Trên Giao Diện Web

1. **Bộ nút 1 Chạm thông minh**:
   - Tự động nhận diện domain/host để tạo link chuẩn `webcal://` cho Apple và link render cho Google Calendar.
   - Nút tải file `.ics` trực tiếp nếu người dùng muốn lưu file về máy.
2. **Xem trước danh sách ngày lễ (Preview)**:
   - Hiển thị danh sách các ngày lễ theo thẻ trực quan.
   - Phân loại rõ màu sắc: Đỏ (Lễ Trọng / Lễ Buộc), Xanh dương (Lễ Kính), Xanh lá (Lễ Nhớ).
   - Bộ lọc theo từng tháng (Tất cả, T10, T11, T12).
   - Hiển thị đầy đủ bài đọc Lời Chúa (Cựu Ước, Đáp Ca, Thư Tông Đồ, Tin Mừng) và màu áo phụng vụ.
3. **Khu vực Quản trị (Admin) ngay trên Web**:
   - Ở cuối trang có mục: *⚙️ Quản trị viên: Cập nhật / Thêm danh sách ngày lễ mới*.
   - Bạn chỉ cần dán dữ liệu ngày lễ các tháng tiếp theo (hoặc năm 2027) vào ô văn bản và bấm **"Lưu & Cập Nhật Lịch"**.
   - Toàn bộ người dùng đã đăng ký lịch sẽ tự động nhận được dữ liệu mới mà không cần thao tác lại!

---

## 🌐 Cách Đưa Web Lên Mạng Để Người Khác Truy Cập

Để gửi link cho bạn bè, người thân hoặc cộng đoàn giáo xứ sử dụng:

### Cách 1: Dùng Cloudflare Tunnel hoặc Ngrok (Miễn phí, chạy ngay trên máy bạn)
```bash
# Cài đặt và mở cổng 8080 ra Internet:
ngrok http 8080
# Bạn sẽ có link dạng: https://xxxx.ngrok-free.app để gửi cho mọi người
```

### Cách 2: Triển khai lên các dịch vụ đám mây miễn phí (Render / Railway / Fly.io / VPS)
- Dự án đã có sẵn [`Dockerfile`](file:///Users/vsf-user-l/SOURCE_CODE/PYTHON/calendar_ios/Dockerfile) và [`requirements.txt`](file:///Users/vsf-user-l/SOURCE_CODE/PYTHON/calendar_ios/requirements.txt).
- Bạn chỉ cần đẩy mã nguồn lên GitHub rồi kết nối với [Render.com](https://render.com) (chọn Web Service, miễn phí 100%).
