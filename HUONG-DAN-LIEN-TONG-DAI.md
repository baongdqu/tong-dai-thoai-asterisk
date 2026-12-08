# 🔗 HƯỚNG DẪN CHI TIẾT — GỌI LIÊN TỔNG ĐÀI (2 IP PBX)

> Phần này là **khó nhất** của Project 2 và cũng là phần bộ kiểm tra `check_pair.py` kiểm tra kỹ nhất.
> Làm đúng thứ tự dưới đây thì trunk sẽ lên ngay lần đầu.

---

## 🧠 Trước tiên: hình dung cho đúng

Có **2 tổng đài độc lập**, mỗi cái là 1 máy ảo riêng:

```
   ┌────────────────────────┐            ┌────────────────────────┐
   │   TỔNG ĐÀI A           │            │   TỔNG ĐÀI B           │
   │   192.168.209.144       │            │   192.168.209.145       │
   │   (Công ty ABC)        │            │   (PSTN giả lập)       │
   │                        │            │                        │
   │  5085 6086 7081 7082   │            │  0951000008 (khách)    │
   │  8080 8086 8088        │            │  1101 1102 (chi nhánh) │
   │                        │            │                        │
   │  [ToB] ────────────────┼──IAX2──────┼──► [ToA]               │
   │   username = ToA       │   :4569    │    username = ToB      │
   │   secret   = 123456    │            │    secret   = 123456   │
   └────────────────────────┘            └────────────────────────┘
```

**Không có "số public" thật.** Số `0952014308` chỉ là **một extension số học** được khai báo trên tổng đài B. Khi ai đó "gọi số public", thực chất là B chạy `Dial(IAX2/ToA/0952014308)` → cuộc gọi chạy qua trunk sang A → A thấy số đích `0952014308` trong `[from-trunk-b]` → chuyển vào IVR.

---

## 🔑 Quy tắc xác thực IAX2 — chỗ 90% nhóm làm sai

### Cách IAX2 xác thực

Khi A gọi B, A **gửi kèm `username`** của mình. B sẽ tìm **section có tên = username đó** rồi so `secret`.

```
A: [ToB] username=ToA   ──── gửi "ToA" ────►   B: tìm section [ToA] ✔
B: [ToA] username=ToB   ──── gửi "ToB" ────►   A: tìm section [ToB] ✔
```

Vì vậy:

| Bên | Section | `username=` phải bằng | Lý do |
|---|---|---|---|
| A | `[ToB]` | **`ToA`** | B có section tên `ToA` |
| B | `[ToA]` | **`ToB`** | A có section tên `ToB` |

> ⚠️ **Sai lầm phổ biến**: đặt `username=trixboxa` ở A và `username=trixboxb` ở B (như trong ảnh PDF cũ), rồi tạo thêm section `[901]`, `[902]`... Kết quả: `No matching peer found`. Chỉ cần **1 section mỗi bên**, username trỏ chéo sang tên section bên kia.

### Vì sao dùng `type=friend` chứ không phải `peer`/`user`?

| type | Gọi ra được | Nhận được | Dùng khi |
|---|:---:|:---:|---|
| `peer` | ✅ | ❌ | Chỉ 1 chiều |
| `user` | ❌ | ✅ | Chỉ 1 chiều |
| **`friend`** | ✅ | ✅ | **Trunk 2 chiều** ← dùng cái này |

---

## 📋 Trình tự làm (đúng thứ tự, đừng nhảy bước)

### Bước 0 — Kiểm tra mạng trước khi sờ vào Asterisk

```bash
# Trên máy ảo A
ping 192.168.209.145          # phải thấy reply

# Trên máy ảo B
ping 192.168.209.144

# Kiểm tra cổng IAX2 (4569) có mở không — trên A:
telnet 192.168.209.145 4569   # thấy "Connected" là OK
```

**Nếu ping không được** → dừng lại, sửa mạng máy ảo trước. Trunk không bao giờ lên nếu 2 máy không ping được nhau.

```bash
# Tắt firewall (chỉ trong môi trường lab!)
service iptables stop
chkconfig iptables off        # tắt luôn sau reboot
```

### Bước 1 — Nạp `iax.conf` cho cả 2 máy

```bash
# Máy A
scp configs/A/iax.conf root@192.168.209.144:/etc/asterisk/
ssh root@192.168.209.144 'cp /etc/asterisk/iax.conf /root/iax.conf.bak'
ssh root@192.168.209.144 'asterisk -rx "iax2 reload"'

# Máy B
scp configs/B/iax.conf root@192.168.209.145:/etc/asterisk/
ssh root@192.168.209.145 'cp /etc/asterisk/iax.conf /root/iax.conf.bak'
ssh root@192.168.209.145 'asterisk -rx "iax2 reload"'
```

> 💡 **Luôn backup trước khi ghi đè.** Slide `02.Dialplan.pdf` cũng nhắc: *"Trước khi cấu hình cần lưu lại tập tin extensions.conf gốc"*.

### Bước 2 — Xác minh trunk đã "lên"

```bash
# Trên A
asterisk -rx "iax2 show peers"

# Kết quả ĐÚNG phải là:
# Name/Username    Host                  Mask          Port      Status
# ToB/ToA          192.168.209.145  (S)  255.255.255.255 4569  OK (3 ms)
#                 ^^^^^^^^^^^^^^ username hiển thị là "ToA" — đó là điều ta muốn
```

**Bảng chẩn đoán:**

| Status hiện ra | Nghĩa | Cách sửa |
|---|---|---|
| `OK (x ms)` | ✅ Trunk tốt | Xong, sang bước 3 |
| `UNKNOWN` | Chưa kết nối lần nào | Gọi thử 1 cuộc để nó bắt tay |
| `UNREACHABLE` | Sai IP / firewall / B chưa chạy | `ping`, `service iptables stop` |
| `LAGGED (xxxx ms)` | Đường truyền chậm | Bình thường trong VM, vẫn gọi được |
| Không thấy dòng nào | Section sai tên / chưa reload | `iax2 show config`, kiểm tra `[ToB]` |

### Bước 3 — Kiểm tra xác thực cụ thể

```bash
# Trên A — thử "gõ cửa" B
asterisk -rx "iax2 show registry"
```

Nếu thấy lỗi, xem log realtime:

```bash
asterisk -rvvvvv
# rồi ở terminal khác gọi thử:
asterisk -rx "channel originate IAX2/ToB/1101 application Wait 10"
```

Log sẽ nói rõ:

| Dòng log | Nguyên nhân |
|---|---|
| `Call accepted by 192.168.209.145` | ✅ Thành công |
| `No matching peer found` | `username` không khớp tên section bên kia |
| `No authority found` | Sai `secret` |
| `Unable to create channel` | Sai số đích, hoặc `Dial()` sai cú pháp |

### Bước 4 — Nạp `extensions.conf` và test

```bash
# A
scp configs/A/extensions.conf root@192.168.209.144:/etc/asterisk/
ssh root@192.168.209.144 'asterisk -rx "dialplan reload"'

# B
scp configs/B/extensions.conf root@192.168.209.145:/etc/asterisk/
ssh root@192.168.209.145 'asterisk -rx "dialplan reload"'
```

Xác minh dialplan đã nạp:

```bash
# Trên A
asterisk -rx "dialplan show from-trunk-b"
# phải thấy: '0952014308' => 1. Goto(ivr-main,s,1)

asterisk -rx "dialplan show ivr-sales"
# phải thấy các priority 1..n
```

---

## 🎯 4 kịch bản test liên tổng đài

### Kịch bản 1 — A gọi B (ra ngoài)

| Máy | Bấm | Đi qua | Kết quả |
|---|---|---|---|
| 6086 (A) | `9 0951000008` | `[internal]` → `[outbound]` → `IAX2/ToB` | Máy khách trên B reo |

```bash
# Xem cuộc gọi có thật sự đi qua trunk không:
asterisk -rx "core show channels"
```

### Kịch bản 2 — B gọi A (vào số public)

| Máy | Bấm | Đi qua | Kết quả |
|---|---|---|---|
| 1101 (B) | `0952014308` | `[internal-b]` → `[outbound-b]` → `IAX2/ToA` | Nghe lời chào IVR |

### Kịch bản 3 — Gọi thẳng máy chi nhánh

| Máy | Bấm | Đi qua | Kết quả |
|---|---|---|---|
| 6086 (A) | `1101` | `[internal]` → `_11XX` → `IAX2/ToB/1101` | Máy 1101 trên B reo |

### Kịch bản 4 — Toàn bộ luồng IVR

```
1101 (B) bấm 0952014308
   ↓
B: [outbound-b] Normal → Dial(IAX2/ToA/0952014308)
   ↓ trunk IAX2
A: [from-trunk-b] 0952014308 → Goto(ivr-main,s,1)
   ↓
A: phát custom/welcome-abc.wav
   ↓
Bấm 1 → [ivr-sales] → Queue(sales-queue) → 8080/8086/8088 cùng reo
Bấm 4 → [ivr-feedback] → VoiceMail(5085@default,s) → ghi âm
   ↓
A: 5085 bấm 500 → nghe lại lời nhắn
```

---

## 🧪 Chạy bộ kiểm tra tự động

```bash
py -3 scripts/check_pair.py
```

Script sẽ kiểm tra 11 điểm và chỉ ra chính xác lỗi nào:

```
✔ IP trunk A->B (192.168.209.145) khác IP B->A (192.168.209.144)
✔ A khai báo username=ToA  để khớp section [ToA] bên B
✔ B khai báo username=ToB  để khớp section [ToB] bên A
✔ secret 2 đầu trunk giống nhau (123456)
✔ A nhận cuộc gọi từ B vào ngữ cảnh [from-trunk-b] (có tồn tại)
✔ B nhận cuộc gọi từ A vào ngữ cảnh [from-trunk-a] (có tồn tại)
```

Nếu bạn đổi IP máy ảo, **nhớ sửa `host=` trong cả 2 file `iax.conf`** rồi chạy lại script.

---

## 🩺 Bảng tra lỗi nhanh

| Hiện tượng | Kiểm tra đầu tiên | Cách sửa |
|---|---|---|
| `iax2 show peers` trống trơn | Tên section | Phải có **đúng** `[ToB]` ở A và `[ToA]` ở B |
| `UNREACHABLE` | `ping` giữa 2 máy | Sửa network adapter VMware, tắt iptables |
| `No matching peer found` | `username=` | Đặt username = tên section **bên kia** |
| `No authority found` | `secret=` | 2 bên phải giống hệt nhau |
| Gọi được nhưng **không có tiếng** | codec | Cả 2 bên cùng `allow=ulaw` + `allow=alaw` |
| Gọi ù một chiều | `trunk=yes` | Đã có ở cả 2 file mẫu |
| Máy B reo nhưng **câm** | `directmedia`/NAT | Với IAX2 thường ổn; nếu vẫn lỗi thêm `transfer=no` |
| IVR không phát lời chào | File wav | `ls /var/lib/asterisk/sounds/custom/`, `chown asterisk:asterisk` |
| Bấm phím IVR không ăn | `dtmfmode` | `rfc2833` ở cả 2 phía, và trunk phải cho DTMF đi qua |
| Trunk OK nhưng gọi 9... không ra | `_9X.` pattern | `dialplan show internal`, `dialplan show outbound` |

---

## 📎 Đối chiếu với tài liệu của thầy cô

Bộ cấu hình này **tương đương** với 2 ảnh PDF trong `2 - Config 2 IP PBX.zip`:

| Tài liệu PDF | Bộ cấu hình này | Ghi chú |
|---|---|---|
| `1.Trunk ToA.pdf` — *"Trung kế qua trixbox A"* | `configs/B/iax.conf` → `[ToA]` | Cùng ý tưởng, viết gọn hơn |
| `2.Route ToA.pdf` — Dial Pattern `1xxx` | `configs/B/extensions.conf` → `[outbound-b]` | Dùng pattern `_11XX` thay `1xxx` |
| `1.Trunk ToB.pdf` | `configs/A/iax.conf` → `[ToB]` | |
| `2.Route ToB.pdf` | `configs/A/extensions.conf` → `[internal]` `_11XX` | |

> 📌 Khác biệt **có chủ ý**: PDF dùng `username=trixboxa`/`trixboxb` + Register String. Bộ này dùng `username` trỏ chéo tên section, **không cần register** — chạy ổn định hơn và ít lỗi hơn khi 2 máy ảo khởi động lại không cùng lúc.
>
> Nếu thầy cô **yêu cầu làm đúng như PDF**, chỉ cần đổi trong `configs/A/iax.conf`:
> ```ini
> [ToB]
> username=trixboxa
> ...
> ```
> và thêm dòng vào `[general]`:
> ```ini
> register => trixboxa:12345@192.168.209.145
> ```
> Nhưng phải khai báo thêm section `[trixboxb]` bên B tương ứng.
