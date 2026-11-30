# Lịch Phụng Vụ Công Giáo - Web App Tự Động Thêm Vào Lịch (iOS & Android)

Hệ thống Web App giúp người dùng **vào trang Web trên điện thoại và đăng ký lịch** trên **iPhone (Apple Calendar)** hoặc **Android (Google Calendar)** kèm thời điểm nhắc lễ.

## Dữ liệu lịch năm 2027

Feed `/calendar.ics` hiện chỉ có **25 sự kiện năm 2027**: **24 ngày được đánh dấu T (Lễ trọng)** trong [lịch Việt Nam của GCatholic](https://gcatholic.org/calendar/2027/VN-D-vi), cộng **Chúa Nhật Phục Sinh 28/03/2027**. Sáu ngày Bát Nhật Phục Sinh từ 29/03 đến 03/04 nằm trong 24 ngày có ký hiệu T. Toàn bộ sự kiện năm 2026 đã được bỏ khỏi dữ liệu.

Theo đúng bản lịch nguồn, Truyền Tin ở **05/04**, Thăng Thiên ở **06/05** (thứ Năm), Đức Mẹ Mân Côi ở **03/10**, và các Thánh Tử Đạo Việt Nam ở **14/11**.

Dữ liệu đầu vào nằm trong `raw_calendar_data.txt`. Chạy `python3 generate_calendar.py` để tạo `catholic_calendar.ics`; máy chủ cũng tạo lại file khi khởi động. Đường dẫn đăng ký `/calendar.ics` giữ nguyên khi thay năm hoặc cập nhật dữ liệu. Mỗi sự kiện có hai nhắc lễ: **20:00 hôm trước** và **07:00 ngày lễ**, theo múi giờ thiết bị.

**Lịch xem trên web được lưu riêng** trong `web_calendar_2027.json`: đủ **365 ngày**, gồm **499 mục cử hành**, với Lễ Trọng, Lễ Kính, Lễ Nhớ, các lễ nhớ tùy ý, Chúa Nhật và ngày thường theo GCatholic. Mỗi ngày hiển thị các cử hành liên quan, bậc lễ, mùa phụng vụ, màu áo và liên kết đến ngày tương ứng trên lịch nguồn. Trang nguồn này không cung cấp bài đọc nên chưa bổ sung bài đọc cho năm 2027.

Chạy `python3 web_calendar.py` để tải lại dữ liệu GCatholic, sau đó khởi động lại ứng dụng. Lệnh này chỉ cập nhật JSON cho web, **không sửa dữ liệu hoặc file `.ics`**. Dữ liệu được lưu trong dự án nên web không phụ thuộc vào việc tải GCatholic mỗi khi người dùng truy cập.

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

Feed hiện đưa **Lễ Trọng và Chúa Nhật Phục Sinh** năm 2027 vào điện thoại. Mỗi sự kiện trong feed có hai `VALARM`: **20:00 hôm trước** (`-PT4H`) và **07:00 ngày lễ** (`PT7H`), tính từ 00:00 của sự kiện cả ngày theo múi giờ thiết bị. Trên thiết bị dùng múi giờ Việt Nam, đây là giờ Việt Nam. Cách tính dựa trên [RFC 5545, mục 3.8.6.3](https://datatracker.ietf.org/doc/html/rfc5545#section-3.8.6.3).

Sau khi cập nhật mã nguồn, khởi động lại máy chủ để tạo lại `/calendar.ics`. Apple Calendar có thể cần thời gian tải lại lịch đăng ký; cập nhật feed không đồng nghĩa có thông báo ngay. Nếu lịch vẫn dùng dữ liệu cũ, hủy đăng ký **riêng bộ lịch này** rồi thêm lại và bật Cảnh báo sự kiện. Bản sửa chuyển sang UID cố định theo ngày; thêm lại lịch cũng giúp loại bỏ sự kiện cũ nếu xuất hiện trùng trong lần chuyển đổi này. Cần thử trên iPhone với một sự kiện có thời điểm nhắc còn ở tương lai để xác nhận thông báo thực tế.

### Link thử trên cùng server

Sau khi deploy, mở **`https://lich-cong-giao-bn2u.onrender.com/calendar-test?v=2`** trên iPhone. Kiểm tra tiêu đề **Thử thông báo — Bản 2** rồi bấm **Đăng ký lịch thử trên iPhone**. Trang tạo link riêng dạng `webcal://lich-cong-giao-bn2u.onrender.com/calendar-test.ics?start=...&v=2`, chứa **hai sự kiện cả ngày đều chưa bắt đầu**, với ba lần nhắc tính từ lúc mở trang:

- **A — Đối chứng một cảnh báo:** sau 5 phút.
- **B — Một sự kiện hai cảnh báo:** sau 7 và 10 phút.

Các sự kiện nằm ở ngày sau ngày có cảnh báo cuối cùng, nên mọi cảnh báo đều nhắc trước khi sự kiện bắt đầu, kể cả khi thử sát nửa đêm. Giờ nhắc cụ thể hiển thị trên trang và trong ghi chú. Đây là phép thử đối chứng, chưa xác nhận nguyên nhân khiến iPhone không báo ở phiên bản trước.

- Bật ngày giờ tự động, dùng múi giờ Việt Nam và bật Cảnh báo sự kiện cho riêng lịch thử. Không đổi ngày giờ máy để thử.
- Mỗi link có giờ nhắc và UID cố định; tải lại cùng link `.ics` không dời giờ báo hoặc tạo lượt thử mới. Mở lại `/calendar-test` khi muốn tạo một lượt khác.
- Bản thử V2 là feed iCalendar thuần, không có `METHOD:PUBLISH`, giống lịch thử ban đầu đã nhận được thông báo. Phép thử này chưa kiểm chứng cảnh báo sau khi sự kiện bắt đầu (07:00) của lịch chính. Nếu cả A và B đều báo, vẫn chưa đủ để xác định thay đổi nào đã giúp nhận thông báo; cần đối chiếu thêm trước khi sửa lịch chính.
- Hai route thử không ghi file, không thay đổi `/calendar.ics` và không thêm sự kiện vào lịch chính. Đường dẫn `/calendar-test.ics` thiếu tham số `start` trả về 400 để tránh việc tự tạo lại cảnh báo khi Apple đồng bộ.
- Sau khi thử, hủy đăng ký riêng lịch **THỬ V2 - Lịch Phụng Vụ (đối chứng)**. Có thể hủy lịch thử phiên bản cũ để tránh nhầm kết quả; giữ nguyên lịch lễ trọng.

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
   - Bộ lọc đủ 12 tháng, kết hợp với Lễ Trọng, Lễ Kính, Lễ Nhớ hoặc Chúa Nhật; tìm được cả các lễ phụ trong cùng ngày.
   - Hiển thị bài đọc và màu áo phụng vụ nếu dữ liệu đầu vào có cung cấp.
3. **Cập nhật danh sách ngày lễ**:
   - Lịch xem trên web: chạy `python3 web_calendar.py` để cập nhật `web_calendar_2027.json`.
   - Lịch đăng ký trên điện thoại: sửa riêng `raw_calendar_data.txt`, mỗi sự kiện gồm ngày `d/m/yyyy`, thứ, tên lễ và dòng `Lễ trọng`.
   - Triển khai dữ liệu mới và khởi động lại ứng dụng để tạo lại file lịch.
   - Người dùng đã đăng ký cùng link sẽ nhận dữ liệu mới khi ứng dụng Lịch đồng bộ lại.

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
