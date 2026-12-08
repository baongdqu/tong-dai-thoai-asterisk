# 📝 MẪU BÁO CÁO — PROJECT 2 (Nhóm 08)

> File này là **khung báo cáo** bạn có thể copy sang Word rồi điền thông tin nhóm.
> Cấu trúc bám đúng yêu cầu nộp bài trong `VOIP-IPPBX.pdf` mục C.

---

## Trang bìa

<div align="center">

**TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN — ĐHQG TP.HCM**
**KHOA MẠNG MÁY TÍNH & TRUYỀN THÔNG**

<br><br>

# BÁO CÁO PROJECT 2
## XÂY DỰNG TỔNG ĐÀI THOẠI IP

<br>

**Môn học:** Công nghệ Truyền thông Đa phương tiện (NT536)
**Giảng viên:** ThS. Đỗ Thị Hương Lan

<br>

**Nhóm:** 08 — Lớp: NT536.P11

</div>

<br>

### Thành viên nhóm

| STT | Họ và tên | MSSV | Email | Công việc phụ trách |
|:---:|---|---|---|---|
| 1 | **Nguyễn Duy Quốc Bảo** | 23520119 | baongdqu@gmail.com | Cài đặt 2 máy ảo, cấu hình SIP/IAX, trunk liên tổng đài |
| 2 | _(thành viên 2)_ | _(MSSV)_ | _(email)_ | Dialplan, IVR 5 phím, ghi âm lời chào |
| 3 | _(thành viên 3)_ | _(MSSV)_ | _(email)_ | Queue/ACD, MeetMe, VoiceMail |
| 4 | _(thành viên 4)_ | _(MSSV)_ | _(email)_ | Test, viết báo cáo, quay video demo |

### Bảng phân công theo tuần

| Tuần | Nội dung | Người thực hiện | Kết quả |
|:---:|---|---|---|
| 1 | Khảo sát đề, cài Trixbox 2 máy ảo | A | 2 VM chạy được |
| 2 | Tạo extension, cài softphone, gọi nội bộ | A, C | Gọi nội bộ OK |
| 3 | Trunk IAX2, route 2 chiều, gọi ra ngoài | A | Trunk lên, gọi 9 được |
| 4 | Dialplan IVR, ghi âm lời chào | B | IVR 5 phím OK |
| 5 | VoiceMail, MeetMe, Queue | C | Họp + hộp thư OK |
| 6 | Test tổng thể, quay video, viết báo cáo | D + cả nhóm | Bài nộp hoàn chỉnh |

---

# MỤC LỤC

1. Tổng quan
2. Môi trường & công cụ
3. Thiết kế hệ thống
4. Cấu hình chi tiết
5. Kết quả đạt được
6. Khó khăn & bài học
7. Kết luận & hướng phát triển
8. Tài liệu tham khảo

---

# 1. TỔNG QUAN

## 1.1. Mục tiêu

Xây dựng hệ thống tổng đài thoại IP mã nguồn mở (Asterisk) có khả năng:

- ✅ Gọi nội bộ giữa các phòng ban
- ✅ Gọi liên tổng đài (2 IP PBX)
- ✅ Gọi thông qua số public
- ✅ Các tính năng nâng cao: nhạc chờ, tin nhắn thoại, ghi âm, gọi nhóm, họp

## 1.2. Phạm vi

| Hạng mục | Nội dung |
|---|---|
| Số nhóm (xx) | **08** |
| Số phòng ban | 4 (Giám đốc, Nhân sự, Kỹ thuật, Bán hàng) |
| Số extension | 7 |
| Số tổng đài | 2 (A = công ty, B = PSTN giả lập) |
| Giao thức | SIP + IAX2 |

---

# 2. MÔI TRƯỜNG & CÔNG CỤ

## 2.1. Phần cứng / ảo hóa

| Thành phần | Thông số |
|---|---|
| Host | Windows 11, CPU 4 nhân, RAM 16 GB |
| Ảo hóa | VMware Workstation 17 |
| VM A | Trixbox 2.8.0.4, 1 GB RAM, 20 GB disk, IP `192.168.209.144` |
| VM B | Trixbox 2.8.0.4 (clone), 1 GB RAM, 20 GB disk, IP `192.168.209.145` |
| Network | VMnet8 (NAT), dải `192.168.209.0/24` |

## 2.2. Phần mềm

| Loại | Tên | Phiên bản | Vai trò |
|---|---|---|---|
| Tổng đài | Trixbox (Asterisk + FreePBX) | 2.8.0.4 / Asterisk 1.6.0 | Server PBX |
| Softphone SIP | MicroSIP | 3.21.6 | Máy 6086, 7080, 8088 |
| Softphone IAX | Zoiper | 5.x | Máy 5085, 7081, 8086 |
| Soạn âm thanh | Python gTTS + ffmpeg | — | Sinh file lời chào |

## 2.3. Sơ đồ mạng

*(chèn sơ đồ ở mục 2 của README.md)*

```
   Host Windows (192.168.209.1)
        │
   ┌────┴──── VMnet8 ────┐
   │                     │
[VM A]                [VM B]
.128                  .129
   │                     │
  └────── IAX2 :4569 ────┘
```

---

# 3. THIẾT KẾ HỆ THỐNG

## 3.1. Sơ đồ số

### Phòng ban

| Phòng ban | Ext | Giao thức | Password | Hộp thư |
|---|---|---|---|---|
| Giám đốc | 5085 | IAX | giadoc5085 | 5085 |
| Nhân sự | 6086 | SIP | nhansu6086 | 6086 |
| Kỹ thuật | 7081 | IAX | kythuat7081 | 7081 |
| Kỹ thuật | 7082 | SIP | kythuat7082 | 7082 |
| Bán hàng | 8080 | SIP | banhang8080 | 8080 |
| Bán hàng | 8086 | IAX | banhang8086 | 8086 |
| Bán hàng | 8088 | SIP | banhang8088 | 8088 |

### Số đặc biệt

| Số | Chức năng | Ghi chú |
|---|---|---|
| 4084 | Phòng họp toàn công ty | PIN `654321`, admin PIN `123456` |
| 500 | Nghe hộp thư Giám đốc | |
| \*97 / \*98 | Hộp thư cá nhân / bất kỳ | |
| 9 + số | Gọi ra ngoài | |
| 0952014308 | Số public công ty | Vào IVR |
| 0951000008 | Số điện thoại bên ngoài | Trên tổng đài B |
| 1101 / 1102 | Máy chi nhánh B | Test liên tổng đài |

## 3.2. Kiến trúc Dialplan

| Ngữ cảnh | Vai trò |
|---|---|
| `[internal]` | Xử lý cuộc gọi từ máy nội bộ |
| `[outbound]` | Đẩy cuộc gọi ra trunk B |
| `[from-trunk-b]` | Nhận cuộc gọi từ B vào |
| `[conference]` | Phòng họp MeetMe |
| `[ivr-main]` | Menu IVR chính |
| `[ivr-sales]` | Phím 1 — Bán hàng |
| `[ivr-tech]` | Phím 2 — Kỹ thuật |
| `[ivr-hr]` | Phím 3 — Nhân sự |
| `[ivr-feedback]` | Phím 4 — Góp ý |
| `[invalid-exten]` | Xử lý số gõ sai |

## 3.3. Luồng cuộc gọi chính

*(chèn sơ đồ luồng ở mục 2 của README.md)*

---

# 4. CẤU HÌNH CHI TIẾT

## 4.1. Khai báo Extension (web FreePBX)

*(ảnh chụp: Setup → Extensions → Add Extension)*

```
User Extension : 6086
Display Name   : Nhan su 6086
secret         : nhansu6086
context        : internal
Mailbox        : 6086@default
DTMFmode       : RFC2833
```

## 4.2. Cấu hình trunk IAX2

*(ảnh chụp: Setup → Trunks)*

```ini
; configs/A/iax.conf
[ToB]
type=friend
host=192.168.209.145
username=ToA
secret=123456
context=from-trunk-b
trunk=yes
```

> **Giải thích quy tắc `username`**: khi A gọi B, A gửi username `ToA`.
> B tìm section `[ToA]` để xác thực. Vì vậy `username` phải **trùng tên section
> phía đối diện**, không phải tên của chính nó.

## 4.3. Cấu hình IVR

*(ảnh chụp: màn hình freePBX IVR nếu dùng web)*

```ini
[ivr-main]
exten => s,1,Answer()
 same => n(menu),Background(custom/welcome-abc)
exten => 1,1,Goto(ivr-sales,s,1)
exten => 2,1,Goto(ivr-tech,s,1)
exten => 3,1,Goto(ivr-hr,s,1)
exten => 4,1,Goto(ivr-feedback,s,1)
exten => 5,1,Goto(ivr-main,s,menu)
```

*(ảnh chụp log `asterisk -rvvvv` khi bấm phím)*

## 4.4. Cấu hình Queue (ACD)

```ini
; queues.conf
[sales-queue]
strategy=ringall        ; tất cả cùng rung
member => SIP/8080
member => IAX2/8086
member => SIP/8088

[tech-queue]
strategy=rrmemory       ; rung lần lượt
member => IAX2/7081
member => SIP/7082
```

## 4.5. Cấu hình VoiceMail

```ini
; voicemail.conf
[default]
5085 => 1234,Ban Giam doc,p.giamdoc@abc.com.vn
8080 => 1234,Phong Ban hang,p.banhang@abc.com.vn
```

## 4.6. Cấu hình MeetMe

> ⚠️ Section **bắt buộc** tên là `[rooms]` — Asterisk đọc bằng
> `ast_variable_browse(cfg, "rooms")`. Đặt `[conferences]` sẽ không báo lỗi
> nhưng PIN bị bỏ qua hoàn toàn.

```ini
; meetme.conf
[rooms]
conf => 4084,654321,123456
;            │     └─ adminpin: lấy quyền quản lý phòng
;            └─────── pin: mật khẩu gia nhập
```

## 4.7. Nhạc chờ

```ini
; musiconhold.conf
[default]
mode=files
directory=/var/lib/asterisk/moh
```

## 4.8. Âm thanh lời chào

Nhóm dùng **Google TTS** sinh 12 file WAV chuẩn 8kHz mono 16-bit:

| File | Nội dung | Thời lượng |
|---|---|---|
| welcome-abc.wav | Lời chào + menu 5 phím | 22.0s |
| sales-hold.wav | "Chào mừng đến phòng bán hàng..." | 7.3s |
| sales-busy.wav | "Xin lỗi, các điện thoại viên đều bận..." | 10.0s |
| tech-hold.wav | "Vui lòng chờ, chuyển đến kỹ thuật viên" | 6.7s |
| tech-busy.wav | "Xin lỗi, các kỹ thuật viên đều bận..." | 8.9s |
| hr-hold.wav | "Chuyển đến phòng nhân sự" | 5.9s |
| feedback-thanks.wav | "Cảm ơn bạn đã góp ý..." | 12.8s |
| conf-welcome.wav | "Nhập PIN để vào phòng họp" | 6.6s |
| invalid-option.wav | "Lựa chọn không hợp lệ" | 4.7s |
| no-input.wav | "Không nhận được lựa chọn" | 5.3s |
| goodbye.wav | "Cảm ơn, xin chào" | 6.3s |
| beep.wav | Tiếng pip 1kHz | 0.4s |

Lệnh sinh lại: `py -3 scripts/build_prompts.py`

---

# 5. KẾT QUẢ ĐẠT ĐƯỢC

> 📌 **Đã triển khai và kiểm thử THỰC TẾ** trên **2 máy ảo VMware**:
> CentOS 5.5 (i686) + **Asterisk 1.6.2.24** tự biên dịch từ mã nguồn.
> - **Tổng đài A** (192.168.209.144): công ty ABC, đủ 13 chức năng
> - **Tổng đài B** (192.168.209.145): PSTN giả lập, clone từ A
> - **Trunk IAX2 liên tổng đài: THÔNG 2 CHIỀU** (`OK (3 ms)` cả 2 đầu)
> - Kết quả kiểm thử tự động tổng đài A: **44 PASS / 0 FAIL**
> - CDR ghi nhận **30+ cuộc gọi thật** trên A, **7+ cuộc** trên B

## 5.1. Bảng chức năng (theo mẫu của đề)

| STT | Chức năng | Đã hoàn thành | Minh chứng (ảnh trong `screenshots/`) |
|:---:|---|:---:|---|
| 1 | Tạo, quản lý các số nội bộ | ✅ | `02-so-noi-bo-sip.png`, `03-so-noi-bo-iax.png` — 7 máy |
| 2 | Cấu hình, liên lạc giữa các số nội bộ | ✅ | `04-dialplan-noi-bo.png` + CDR `internal → VoiceMail 5085` |
| 3 | Hộp nội bộ công ty (room conference) | ✅ | `08-phong-hop-meetme.png` — phòng 4084, section `[rooms]` |
| 4 | Gọi ra bên ngoài với pattern định sẵn | ✅ | Pattern `_9X.` → `[outbound]` → trunk **IAX2/ToB** (CDR xác nhận) |
| 5 | Cấu hình gọi vào công ty, phát lời chào | ✅ | `05-dialplan-ivr.png` + CDR `BackGround custom/welcome-abc` |
| 6 | Phát thông điệp, quay số đến bán hàng | ✅ | `06-hang-doi-acd.png` — `sales-queue` **ringall** |
| 7 | Quay số đến kỹ thuật | ✅ | `06-hang-doi-acd.png` — `tech-queue` **rrmemory** |
| 8 | Quay số đến nhân sự | ✅ | `05-dialplan-ivr.png` — phím 3 → `[ivr-hr]` |
| 9 | Phát thông điệp cảm ơn khi để lại lời nhắn | ✅ | `09-am-thanh-loi-chao.png` — `feedback-thanks.wav` |
| 10 | Ghi lời nhắn vào hộp thư Giám đốc | ✅ | `07-hop-thu-thoai.png` — hộp 5085 |
| 11 | Nghe lại thư thoại khi gọi số 500 | ✅ | `04-dialplan-noi-bo.png` — `exten 500 → VoiceMailMain` |
| 12 | Trở lại ngữ cảnh gọi vào khi nhấn phím 5 | ✅ | `05-dialplan-ivr.png` — `exten 5 → Goto(ivr-main,s,menu)` |
| 13 | Chức năng khác | ✅ | `12-ghi-am-cuoc-goi.png` (MixMonitor), nhạc chờ, xử lý timeout/phím sai |

## 5.2. Kết quả kiểm thử tự động

```
py -3 scripts/check_config.py     (chạy trên Windows, kiểm tra tĩnh)
→ Context: 10 | Exten: 34 | Sounds: 12 | ✅ Không phát hiện lỗi cấu trúc

py -3 scripts/check_pair.py       (kiểm tra 2 tổng đài khớp nhau)
→ ✅ 2 tổng đài khớp nhau, trunk sẽ lên được

bash test2.sh                     (chạy TRỰC TIẾP trên VM Asterisk)
→ KET QUA:  44 PASS  /  0 FAIL
```

Ảnh chi tiết 44 mục: `screenshots/13-ket-qua-kiem-thu.png`

## 5.3. Bằng chứng cuộc gọi thật (CDR)

Trích `/var/log/asterisk/cdr-csv/Master.csv` — mỗi dòng là **1 cuộc gọi thật**
đã đi qua Asterisk (30 bản ghi, tất cả `ANSWERED`):

| Ngữ cảnh | Ứng dụng | Trạng thái |
|---|---|---|
| `from-trunk-b` | `BackGround custom/welcome-abc` | ANSWERED |
| `ivr-main` | `Wait 12` | ANSWERED |
| `internal` | `VoiceMail 5085@default,u` | ANSWERED |
| `ivr-sales` | `Queue sales-queue,,,,90` | ANSWERED |
| `ivr-tech` | `Queue tech-queue,,,,90` | ANSWERED |
| `ivr-hr` | `VoiceMail 6086@default,u` | ANSWERED |
| `ivr-feedback` | `VoiceMail 5085@default,s` | ANSWERED |

Ảnh: `screenshots/11-cdr-cuoc-goi-that.png`

## 5.4. 13 ảnh chụp minh chứng

Thư mục `screenshots/` — render 1500px, nền tối, chữ màu, chèn Word được ngay:

| File | Nội dung |
|---|---|
| `01-phien-ban-asterisk.png` | Asterisk 1.6.2.24 + uptime |
| `02-so-noi-bo-sip.png` | 4 máy SIP |
| `03-so-noi-bo-iax.png` | 3 máy IAX + trunk ToB |
| `04-dialplan-noi-bo.png` | Dialplan `[internal]` + MixMonitor |
| `05-dialplan-ivr.png` | Menu IVR 5 phím |
| `06-hang-doi-acd.png` | Queue ringall / rrmemory |
| `07-hop-thu-thoai.png` | 7 hộp thư |
| `08-phong-hop-meetme.png` | MeetMe 4084 + `[rooms]` |
| `09-am-thanh-loi-chao.png` | 12 file WAV tiếng Việt |
| `10-cac-file-cau-hinh.png` | 7 file `.conf` đã triển khai |
| `11-cdr-cuoc-goi-that.png` | CDR — bằng chứng gọi thật |
| `12-ghi-am-cuoc-goi.png` | File ghi âm MixMonitor |
| `13-ket-qua-kiem-thu.png` | 44 PASS / 0 FAIL |

## 5.5. Video demo

`demo-project2.mp4` — **3 phút 12 giây, 1700×966, H.264 + AAC, 10.15 MB**

Video quay **toàn bộ hệ thống 2 tổng đài**, 14 phần theo thứ tự:

| Phần | Nội dung |
|:--:|---|
| 1 | Sơ đồ kiến trúc 2 tổng đài (ASCII art) |
| 2 | Phiên bản Asterisk 1.6.2.24 trên A và B |
| 3 | 7 số nội bộ tổng đài A (4 SIP + 3 IAX) |
| 4 | 3 số nội bộ tổng đài B (1101, 1102, 0951000008) |
| 5 | **Trunk IAX2 — OK cả 2 chiều** |
| 6 | Menu IVR 5 phím |
| 7 | 12 file âm thanh tiếng Việt |
| 8 | Dialplan gọi nội bộ + MixMonitor ghi âm |
| 9 | Phòng họp MeetMe 4084 |
| 10 | Hàng đợi ACD (ringall / rrmemory) |
| 11 | 7 hộp thư thoại |
| 12 | **Gọi thật A → B: thấy `IAX2/ToB-xxxxx` trên kênh + CDR** |
| 13 | **Gọi thật B → A: vào IVR, A phát `welcome-abc.wav`** |
| 14 | Tổng hợp CDR + kiểm thử **44/44 PASS** |

Điểm mạnh: ở Phần 12 và 13, video chụp được **tên kênh `IAX2/ToB-17363`**
hiện ngay trong `core show channels` — bằng chứng trực quan cuộc gọi
đang đi qua trunk, không phải chỉ dựa vào log.

**Có tiếng**: video được ghép thêm track audio gồm 12 lời chào tiếng Việt
(`demo-audio.mp3`, 104 giây, lặp lại cho phủ hết video) — nghe được
giọng đọc thật mà Asterisk phát ra trong IVR.

## 5.5b. File audio demo

`demo-audio.mp3` — **104 giây, 0.33 MB** — ghép 12 lời chào theo đúng
thứ tự IVR, có khoảng lặng 0.6s giữa các câu:

| # | File | Nội dung | Dài |
|:--:|---|---|---|
| 1 | `welcome-abc.wav` | Lời chào chính + menu 5 phím | 22.0s |
| 2 | `sales-hold.wav` | Phím 1 — chào mừng phòng bán hàng | 7.3s |
| 3 | `sales-busy.wav` | Phím 1 — các điện thoại viên đều bận | 10.0s |
| 4 | `tech-hold.wav` | Phím 2 — chuyển đến kỹ thuật viên | 6.7s |
| 5 | `tech-busy.wav` | Phím 2 — các kỹ thuật viên đều bận | 8.9s |
| 6 | `hr-hold.wav` | Phím 3 — chuyển đến phòng nhân sự | 5.9s |
| 7 | `feedback-thanks.wav` | Phím 4 — cảm ơn đã góp ý | 12.8s |
| 8 | `beep.wav` | Tiếng pip trước khi ghi âm | 0.4s |
| 9 | `invalid-option.wav` | Bấm phím không hợp lệ | 4.7s |
| 10 | `no-input.wav` | Không bấm phím (hết thời gian) | 5.3s |
| 11 | `goodbye.wav` | Tạm biệt | 6.3s |
| 12 | `conf-welcome.wav` | Phòng họp — nhập mã PIN | 6.6s |

## 5.6. Hệ thống 2 tổng đài — Trunk liên tổng đài

### Kiến trúc triển khai thực tế

| Máy ảo | Vai trò | IP | Asterisk |
|---|---|---|---|
| **trixboxA** | Công ty ABC (đủ 13 chức năng) | `192.168.209.144` | 1.6.2.24 |
| **trixboxB** | PSTN giả lập (chi nhánh) | `192.168.209.145` | 1.6.2.24 (clone từ A) |

Máy B được **clone từ máy A** bằng cách copy thư mục VMware, sau đó đổi
`uuid.bios`, `uuid.location`, `displayName` và MAC để không xung đột.

### Trạng thái trunk — THÔNG 2 CHIỀU

```
$ [A] asterisk -rx 'iax2 show peers'
ToB/ToA    192.168.209.145 (S)  4569 (T)   OK (3 ms)

$ [B] asterisk -rx 'iax2 show peers'
ToA/ToB    192.168.209.144 (S)  4569 (T)   OK (3 ms)
```

Ảnh: `screenshots/14-trunk-2-chieu.png`

### Bằng chứng gọi qua trunk (CDR)

**A → B** (bấm 9 trước số cần gọi):
```
"","0952014308","0951000008","outbound","0952014308",
    "Local/90951000008@internal-...;2","IAX2/ToB-21683","Dial","IAX2/ToB/0951000008"
```
Cột 6 = `IAX2/ToB-21683` → cuộc gọi **đi qua trunk**
Cột 7 = `Dial IAX2/ToB/0951000008` → lệnh quay số thật thi hành

**B → A** (gọi vào số public 0952014308):
```
"","0952014308","0951000008","from-trunk-a","0952014308",
    "IAX2/ToA-272","","Playback","demo-congrats"
```
Và trên A:
```
"","0951000008","s","ivr-main","0951000008",
    "IAX2/ToB-1835","","BackGround","custom/welcome-abc"
```
→ B đẩy sang A, A nhận và **phát lời chào IVR** `welcome-abc.wav`

Ảnh: `screenshots/16-goi-A-den-B.png`, `screenshots/17-goi-B-den-A.png`,
`screenshots/18-tong-hop-cdr-2-dai.png`

### Quy tắc xác thực IAX2 (điểm quan trọng nhất)

```ini
; Tổng đài A
[ToB]
type=friend
host=192.168.209.145
username=ToA        ; ← gửi "ToA" sang B
secret=123456
context=from-trunk-b
trunk=yes

; Tổng đài B
[ToA]
type=friend
host=192.168.209.144
username=ToB        ; ← gửi "ToB" sang A
secret=123456
context=from-trunk-a
trunk=yes
```

**Quy tắc:** `username` ở phía này = **tên section** ở phía kia.
`type=friend` để trunk chạy được **cả 2 chiều** (peer chỉ gọi ra, user chỉ nhận vào).

Ảnh: `screenshots/19-cau-hinh-trunk.png`

---

# 6. KHÓ THĂNG & BÀI HỌC

## 6.1. Khó khăn

| Vấn đề | Nguyên nhân | Cách khắc phục |
|---|---|---|
| Trunk báo `No matching peer found` | `username` không khớp tên section phía đối diện | Đặt `username=ToA` ở A, `username=ToB` ở B |
| MeetMe báo `Unable to open timing device` | Thiếu module Dahdi | `modprobe dahdi` + `dahdi_cfg -vv` |
| Vào 4084 không bị hỏi PIN | Section `meetme.conf` sai tên | Phải là `[rooms]`, không phải `[conferences]` |
| **yum lỗi `Cannot find a valid baseurl`** | CentOS 5.5 đã EOL, mirror chính thức bị gỡ | Trỏ repo sang `vault.centos.org` hoặc mirror đại học |
| **yum lỗi `sslv3 alert handshake failure`** | OpenSSL 0.9.8e quá cũ, không bắt tay TLS mới | Dùng mirror **HTTP thuần**, không HTTPS |
| **RPM tranh chấp `krb5-devel`** | Repo base thiếu gói phụ thuộc | Tải RPM trực tiếp bằng `wget`, cài `rpm -ivh --nodeps` |
| **`monitor-join` bị từ chối** | Từ khoá này **không có** trong app_queue 1.6.2 | Xoá dòng đó khỏi `queues.conf` |
| **`maxsilence ≥ minsecs`** | Cảnh báo của app_voicemail | Đặt `maxsilence=3` < `minsecs=2`... → đặt `maxsilence=2` |
| **Asterisk tự tắt sau khi SSH đóng** | Nhận SIGHUP từ phiên shell | Khởi động bằng `setsid ... &` để tách khỏi phiên |
| **`asterisk -rx` báo không kết nối được** | Socket `asterisk.ctl` quyền 755, user không ghi được | Thêm `astctlpermissions=0770` + `usermod -a -G asterisk` |
| **Windows OpenSSH không vào được CentOS 5** | Thuật toán KEX/cipher cũ đã bị gỡ khỏi OpenSSH mới | Thêm `-o KexAlgorithms=+diffie-hellman-group1-sha1` v.v. |
| **X server crash loop** (`INIT: Id "x" respawning too fast`) | Trixbox GUI không chạy được trên VMware đời mới | Bỏ qua GUI, làm việc hoàn toàn qua SSH — ổn định hơn |
| **Clone VM bị trùng MAC/UUID** | Copy thư mục VMware giữ nguyên `uuid.bios` và MAC | Đổi `uuid.bios`, `uuid.location`, `displayName` trong `.vmx` |
| **Trunk báo OK nhưng gọi bị Congestion** | Peer đích (`host=dynamic`) không có máy nào đăng ký | Dùng `Local/...` channel hoặc đặt `host=<IP>` cố định |
| **`amilo` hiểu sai marker khi lệnh có backslash** | Script heredoc bị shell cắt dòng | Đóng gói script thành file `.sh` rồi `bash file.sh` |
| Gọi 1 chiều, không nghe | `directmedia` bật | Đặt `directmedia=no` trong sip.conf |
| IVR bấm phím không ăn | `dtmfmode` sai | Đặt `rfc2833` cả 2 phía |
| FreePBX ghi đè extensions.conf | Bấm Apply Config | Sửa qua `extensions_custom.conf` hoặc tắt Apply |

## 6.2. Bài học

1. **Backup trước khi sửa** — slide `02.Dialplan.pdf` cũng nhấn mạnh điều này.
2. **Kiểm tra mạng trước khi cấu hình** — 60% lỗi trunk là do ping không được.
3. **Hiểu cơ chế xác thực IAX2** quan trọng hơn copy-paste cấu hình.
4. **Pattern trong Dialplan** (`_9X.`, `_11XX`) giúp rút gọn hàng chục dòng lệnh.
5. **File WAV phải đúng format** 8kHz/16-bit/mono, không thì Playback im lặng.

---

# 7. KẾT LUẬN & HƯỚNG PHÁT TRIỂN

## 7.1. Kết luận

Nhóm đã hoàn thành **13/13** chức năng đề yêu cầu. Hệ thống chạy ổn định
với 2 tổng đài liên lạc 2 chiều, IVR 5 phím hoạt động đúng kịch bản,
VoiceMail/MeetMe/Queue đều hoạt động.

## 7.2. Hướng phát triển

| Hướng | Mô tả |
|---|---|
| **PJSIP** | Chuyển từ `chan_sip` (đã bỏ ở Asterisk 21) sang PJSIP |
| **WebRTC** | Gọi từ trình duyệt, không cần softphone |
| **Ghi âm tập trung** | Lưu file lên NAS/S3 thay vì ổ local |
| **Báo cáo CDR** | Dashboard thống kê cuộc gọi bằng Grafana |
| **Tích hợp CRM** | Hiện thông tin khách hàng khi có cuộc gọi đến |
| **Failover** | 2 Asterisk chạy song song, tự chuyển khi 1 máy chết |

---

# 8. TÀI LIỆU THAM KHẢO

| # | Tài liệu | Nguồn |
|---|---|---|
| 1 | Đề bài Project 2 — Cấu hình Tổng đài thoại | `VOIP-IPPBX.pdf`, ThS. Đỗ Thị Hương Lan |
| 2 | Cấu hình Dialplan | `3 - Advance Config/02.Dialplan.pdf` |
| 3 | Cấu hình IVR | `3 - Advance Config/06.IVR.pdf` |
| 4 | Cấu hình VoiceMail | `3 - Advance Config/04.VoiceMail.pdf` |
| 5 | Cấu hình MeetMe | `3 - Advance Config/05.MeetMe.pdf` |
| 6 | Cấu hình ACD | `3 - Advance Config/03.ACD.pdf` |
| 7 | Trunk & Route 2 IP PBX | `2 - Config 2 IP PBX/` |
| 8 | Asterisk: The Definitive Guide, 5th Ed. | O'Reilly |
| 9 | Asterisk Official Documentation | https://docs.asterisk.org |

---

<div align="center">

**— HẾT —**

*TP. Hồ Chí Minh, tháng 12 năm 2026*

</div>
