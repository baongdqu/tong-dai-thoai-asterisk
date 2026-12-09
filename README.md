# ☎️ Project 2 — Xây dựng Tổng đài Thoại (Asterisk)

> Đồ án môn **Công nghệ Truyền thông Đa phương tiện (NT536)**
> Khoa Mạng máy tính & Truyền thông — Trường Đại học Công nghệ Thông tin (UIT)

Hệ thống tổng đài thoại IP mã nguồn mở gồm **2 tổng đài Asterisk liên kết với nhau**,
triển khai thực tế trên 2 máy ảo VMware.

![Asterisk](https://img.shields.io/badge/Asterisk-1.6.2.24-orange)
![CentOS](https://img.shields.io/badge/CentOS-5.5-red)
![Tests](https://img.shields.io/badge/tests-44%2F44%20PASS-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

> 📦 **[Tải bản nộp đầy đủ (ZIP 12.5 MB)](https://github.com/baongdqu/tong-dai-thoai-asterisk/releases/latest)**
> — gồm báo cáo, ảnh minh chứng, video demo, cấu hình và âm thanh.
>
> 🎤 **[Kịch bản demo 12 phút trước lớp](HUONG-DAN-DEMO.md)**
> — timeline, lệnh cần chạy, cheat sheet số máy, 12 câu hỏi thầy hay hỏi và phương án dự phòng.

---

## 📋 Mục lục

- [Kiến trúc hệ thống](#-kiến-trúc-hệ-thống)
- [Sơ đồ số](#-sơ-đồ-số)
- [Tính năng đã hoàn thành](#-tính-năng-đã-hoàn-thành)
- [Cài đặt](#-cài-đặt)
- [Cấu hình](#-cấu-hình)
- [Kiểm thử](#-kiểm-thử)
- [Bằng chứng thực tế](#-bằng-chứng-thực-tế)
- [Kịch bản demo](HUONG-DAN-DEMO.md)
- [Cấu trúc repo](#-cấu-trúc-repo)
- [Công nghệ](#-công-nghệ)

---

## 🏗️ Kiến trúc hệ thống

```
       ┌────────────────────────┐        ┌────────────────────────┐
       │   TỔNG ĐÀI A           │        │   TỔNG ĐÀI B           │
       │   192.168.209.144      │        │   192.168.209.145      │
       │   (Công ty ABC)        │◄──────►│   (PSTN giả lập)       │
       │                        │  IAX2  │                        │
       │  5085 6086 7081 7082   │  :4569 │  0951000008 (khách)    │
       │  8080 8086 8088        │        │  1101 1102 (chi nhánh) │
       │                        │        │                        │
       │  • IVR 5 phím          │        │                        │
       │  • Voicemail (7 hộp)   │        │                        │
       │  • MeetMe 4084         │        │                        │
       │  • Queue ACD           │        │                        │
       │  • MixMonitor ghi âm   │        │                        │
       └────────────────────────┘        └────────────────────────┘
```

**Tổng đài B** được clone từ A (copy thư mục VMware, đổi UUID/MAC/IP)
để chạy song song và đóng vai "thế giới bên ngoài".

### Luồng cuộc gọi từ ngoài vào

```
Khách 0951000008 ──gọi──► 0952014308 (số public)
                              │
                              ▼ (trunk IAX2)
                        Tổng đài A: [from-trunk-b]
                              │
                              ▼
                        [ivr-main]: phát welcome-abc.wav
                              │
        ┌────────┬────────────┼────────────┬────────────┐
      phím 1   phím 2       phím 3       phím 4       phím 5
        │        │            │            │            │
     Bán hàng  Kỹ thuật   Nhân sự     Ghi âm góp ý   Nghe lại
     (ringall) (rrmemory)  (Dial)    → hộp thư GĐ    lời chào
```

---

## 🔢 Sơ đồ số

**xx = 08** (số nhóm)

### Phòng ban (tổng đài A)

| Phòng ban | Extension | Giao thức | Mật khẩu | Hộp thư |
|---|---|---|---|---|
| 👔 Giám đốc | **5085** | IAX | `giadoc5085` | 5085 |
| 👥 Nhân sự | **6086** | SIP | `nhansu6086` | 6086 |
| 🔧 Kỹ thuật | **7081** | IAX | `kythuat7081` | 7081 |
| 🔧 Kỹ thuật | **7082** | SIP | `kythuat7082` | 7082 |
| 🛒 Bán hàng | **8080** | SIP | `banhang8080` | 8080 |
| 🛒 Bán hàng | **8086** | IAX | `banhang8086` | 8086 |
| 🛒 Bán hàng | **8088** | SIP | `banhang8088` | 8088 |

### Số đặc biệt

| Số | Chức năng | Ghi chú |
|---|---|---|
| **4084** | Phòng họp toàn công ty | PIN `654321`, adminpin `123456` |
| **500** | Nghe hộp thư Giám đốc | |
| **\*97 / \*98** | Hộp thư cá nhân / bất kỳ | |
| **9** + số | Gọi ra ngoài | VD: `9 0951000008` |
| **0952014308** | Số public công ty | Gọi vào gặp IVR |
| **0951000008** | Số "bên ngoài" | Trên tổng đài B |
| **1101 / 1102** | Máy chi nhánh B | |

---

## ✨ Tính năng đã hoàn thành

| STT | Chức năng | Trạng thái |
|:--:|---|:--:|
| 1 | Tạo, quản lý các số nội bộ (7 máy) | ✅ |
| 2 | Gọi nội bộ giữa các phòng ban | ✅ |
| 3 | Họp toàn công ty (MeetMe 4084) | ✅ |
| 4 | Gọi ra ngoài với pattern `_9X.` | ✅ |
| 5 | Gọi vào công ty, phát lời chào IVR | ✅ |
| 6 | Phím 1 → Bán hàng (queue ringall) | ✅ |
| 7 | Phím 2 → Kỹ thuật (queue rrmemory) | ✅ |
| 8 | Phím 3 → Nhân sự | ✅ |
| 9 | Phím 4 → Cảm ơn + ghi âm góp ý | ✅ |
| 10 | Ghi lời nhắn vào hộp thư Giám đốc | ✅ |
| 11 | Nghe lại thư thoại qua số 500 | ✅ |
| 12 | Phím 5 → nghe lại lời chào | ✅ |
| 13 | Ghi âm (MixMonitor), nhạc chờ, xử lý timeout | ✅ |
| 14 | **Trunk IAX2 liên tổng đài 2 chiều** | ✅ |

---

## 🚀 Cài đặt

> 📖 **Hướng dẫn chi tiết từng bước**: xem [HUONG-DAN-TRIEN-KHAI.md](HUONG-DAN-TRIEN-KHAI.md)
> — bao gồm cài CentOS, sửa yum repo EOL, biên dịch Asterisk, clone VM, cấu hình trunk.

### Yêu cầu

| Thành phần | Phiên bản | Ghi chú |
|---|---|---|
| VMware Workstation / VirtualBox | bất kỳ | chạy 2 VM |
| CentOS | 5.5 (i686) | hoặc FreePBX/AsteriskNOW |
| Asterisk | **1.6.2.24** | tự biên dịch từ source |
| Softphone | Zoiper / MicroSIP | để test máy thật |

### ⚠️ Tương thích phiên bản

Bộ cấu hình này viết cho **Asterisk 1.6.2** (CentOS 5.5). Nếu dùng Asterisk mới hơn:

| Tuỳ chọn cũ (1.6.2) | Thay bằng (≥1.6.2 / 13 / 18) |
|---|---|
| `canreinvite=no` | `directmedia=no` |
| `nat=yes` | `nat=force_rport,comedia` |
| `MeetMe` | `ConfBridge` (không cần Dahdi) |
| `chan_sip` | `PJSIP` (bắt buộc từ Asterisk 21) |

### Biên dịch Asterisk từ source

```bash
# 1. Cài dependencies (CentOS 5.5 đã EOL, phải dùng vault)
cat > /etc/yum.repos.d/CentOS-Vault.repo <<'EOF'
[base]
name=CentOS-5.5 - Base
baseurl=http://mirror.math.princeton.edu/pub/centos-vault/5.5/os/i386/
gpgcheck=0
enabled=1
EOF

yum -y install gcc gcc-c++ make bison flex ncurses-devel openssl-devel \
               zlib-devel libxml2-devel sqlite-devel

# 2. Tải và biên dịch
cd /usr/src
wget http://downloads.asterisk.org/pub/telephony/asterisk/old-releases/asterisk-1.6.2.24.tar.gz
tar xzf asterisk-1.6.2.24.tar.gz
cd asterisk-1.6.2.24
./configure
make -j2
make install

# 3. Tạo user và config mặc định
useradd -r -d /var/lib/asterisk -s /sbin/nologin asterisk
make samples          # hoặc copy thủ công từ configs/

# 4. Khởi động
setsid /usr/sbin/asterisk -U asterisk -G asterisk -p \
   > /var/log/asterisk/console.log 2>&1 < /dev/null &
```

---

## ⚙️ Cấu hình

### Triển khai

```bash
# Tổng đài A
cp configs/A/*.conf /etc/asterisk/
cp sounds/custom/*.wav /var/lib/asterisk/sounds/custom/

# Tổng đài B
cp configs/B/*.conf /etc/asterisk/

# Sửa IP cho khớp mạng của bạn
sed -i 's/192.168.209.145/<IP-tổng-đài-B>/g' /etc/asterisk/iax.conf
sed -i 's/192.168.209.144/<IP-tổng-đài-A>/g' /etc/asterisk/iax.conf

# Nạp lại
asterisk -rx "core reload"
```

### Quy tắc xác thực IAX2 (điểm quan trọng nhất)

```ini
; ===== Tổng đài A =====
[ToB]
type=friend
host=<IP tổng đài B>
username=ToA          ; ← gửi "ToA" sang B
secret=123456
context=from-trunk-b
trunk=yes

; ===== Tổng đài B =====
[ToA]
type=friend
host=<IP tổng đài A>
username=ToB          ; ← gửi "ToB" sang A
secret=123456
context=from-trunk-a
trunk=yes
```

> 🔑 **Quy tắc:** `username` ở phía này = **tên section** ở phía kia.
> Dùng `type=friend` (không phải `peer`/`user`) để trunk chạy **cả 2 chiều**.

### Bẫy MeetMe

```ini
[rooms]                       ; ✅ ĐÚNG — Asterisk đọc bằng ast_variable_browse(cfg, "rooms")
conf => 4084,654321,123456

[conferences]                 ; ❌ SAI — bỏ qua hoàn toàn, mất PIN
conf => 4084,654321,123456
```

### Quyền socket cho user thường

```ini
; /etc/asterisk/asterisk.conf
[files]                       ; ⚠️ phải là [files], không phải [options]
astctlpermissions = 0770
astctlowner = asterisk
astctlgroup = asterisk
```

---

## 🧪 Kiểm thử

### Kiểm tra tĩnh (trên máy dev)

```bash
py -3 scripts/check_config.py    # cấu trúc dialplan
py -3 scripts/check_pair.py      # 2 tổng đài có khớp nhau
```

### Kiểm thử trên VM

```bash
bash test.sh                     # 44 mục kiểm tra
```

**Kết quả thực tế:**

```
============================================================
  KET QUA:  44 PASS  /  0 FAIL
============================================================
```

Bao gồm: 7 extension, 10 ngữ cảnh dialplan, 5 phím IVR,
2 queue ACD, 7 hộp thư, 3 tham số MeetMe, 12 file WAV,
trunk IAX2, CDR, file ghi âm.

---

## 📊 Bằng chứng thực tế

### 📄 Xem mã nguồn đầy đủ

Không phải ảnh cắt ngắn — **toàn bộ nội dung file**, có số dòng và syntax highlight:

| Định dạng | Dùng khi nào | Xem ở đâu |
|---|---|---|
| **PNG siêu dài** | chèn Word, xem liền mạch | [`screenshots/source/full/`](screenshots/source/full/) |
| **PNG chia trang** | in A4, từng trang rõ | [`screenshots/source/pages/`](screenshots/source/pages/) |
| **HTML** | copy code, zoom vô hạn | [`screenshots/source/html/`](screenshots/source/html/) |
| **File gốc** | dùng trực tiếp | [`configs/`](configs/) |

Ví dụ `extensions.conf` — 273 dòng, chia 4 trang:

```
screenshots/source/full/01-extensions-conf.png     (5640 px, 1 ảnh)
screenshots/source/pages/01-extensions-conf-p01.png  (dòng 1–85)
screenshots/source/pages/01-extensions-conf-p02.png  (dòng 86–170)
screenshots/source/pages/01-extensions-conf-p03.png  (dòng 171–255)
screenshots/source/pages/01-extensions-conf-p04.png  (dòng 256–273)
screenshots/source/html/01-extensions-conf.html    (copy được)
```

### 🖥️ Xem output Asterisk đầy đủ

| Bộ | Số dòng | Ghi chú |
|---|---:|---|
| `04-dialplan-internal` | **59** | 16 extension, 56 priority — đủ cả `_11XX`, `_9X.` |
| `05-dialplan-ivr` | **77** | cả 5 ngữ cảnh IVR |
| `12-cdr-day-du` | **116** | 60 bản ghi CDR (chia 2 trang) |
| `14-ket-qua-test` | **80** | đủ 44 mục PASS |
| `18-cdr-B` | **82** | CDR tổng đài B |
| **Tổng** | **759** | 19 bộ · PNG + HTML + TXT |

Xem ở [`screenshots/output/`](screenshots/output/) — mỗi bộ có 3 dạng:
`.png` (ảnh), `.html` (copy text), `.txt` (thuần text).

### 🎬 Bốn bản video

| File | Thời lượng | Đặc điểm |
|---|---|---|
| `demo-project2.mp4` | 3:12 | Quay màn hình Windows Terminal thật, có tiếng (bản CLI cũ) |
| `demo-project2-full.mp4` | 1:38 | **Render từ text — đầy đủ 100%, không bị cửa sổ che** |
| `demo-project2-softphone.mp4` | 2:04 | **Quay thật 3 softphone MicroSIP**: gọi nội bộ, IVR, queue, phòng họp 4084 + PIN, hộp thư 500 |
| `demo-project2-softphone-thuyet-minh.mp4` | **2:51** | ⭐ Bản **thuyết minh tiếng Việt 4 giọng + phụ đề + nhạc nền**: mỗi cảnh có **khung hình dừng (freeze)** để đọc thuyết minh, xong mới chạy footage — **không chồng tiếng** |

Bản `thuyet-minh` cấu trúc: intro `DEMO TỔNG ĐÀI ASTERISK — NHÓM 08` → **thẻ cảnh** (ảnh dừng + thuyết minh + phụ đề)
→ **footage thật** (âm thanh cuộc gọi gốc, có badge cảnh + nhãn *âm thanh gốc*) → … → outro.
**Bốn giọng tách biệt** để người nghe phân biệt vai: dẫn chuyện (nam trầm), kỹ thuật viên (nam cao),
khách hàng (nữ cao), điều phối viên (nữ trầm) — cao độ đo thực tế 124–260 Hz.
Thuyết minh và footage tách riêng nên **không chồng tiếng**; có **nhạc nền** (nhạc chờ Asterisk, CC) ở mức nhỏ,
âm thanh chuẩn hoá **-16.5 LUFS / -1.9 dBTP**, chuyển cảnh fadeblack 0.4 s. Đã đo lại bằng tương quan chéo giữa file gốc và video: **mỗi câu thuyết minh lệch ≤ 5 ms** so với mốc khung hình, audio/video lệch 37 ms ở cuối đuôi im lặng.

Bản `softphone` (không thuyết minh) được quay ngày 09/12/2026 với **3 máy thật**
(6086, 8080, 1101) đăng ký vào 2 tổng đài; tiếng nói trong cuộc gọi đi qua
**micro ảo VB-Cable** (TTS tiếng Việt) nên người xem nghe được hội thoại.

Bản `full`: **2358 frame = 98.25 giây**, đủ **21/21 mốc**
(intro + 19 cảnh + outro), 41 trang, mỗi trang ≤ 26 dòng. Có bộ đếm
"cảnh 5/19 · trang 3/3" góc phải và đã verify bằng `verify_video.py`.

### 📕 Báo cáo PDF

`BaoCao_Nhom08.pdf` — **27 trang A4**, có:
- Trang bìa + thông tin nhóm
- **15 ảnh minh chứng nhúng trực tiếp** (không cần mở folder riêng)
- Bảng sơ đồ số, bảng 13 chức năng, bảng 9 lỗi gặp phải
- Code block có syntax màu

### Trunk IAX2 — thông 2 chiều

```
$ [A] asterisk -rx 'iax2 show peers'
ToB/ToA    192.168.209.145 (S)  4569 (T)   OK (3 ms)

$ [B] asterisk -rx 'iax2 show peers'
ToA/ToB    192.168.209.144 (S)  4569 (T)   OK (3 ms)
```

### CDR — cuộc gọi thật qua trunk

**A → B** (bấm 9 trước số cần gọi):
```
"","0952014308","0951000008","outbound","0952014308",
    "Local/90951000008@internal-...;2","IAX2/ToB-21683","Dial","IAX2/ToB/0951000008"
```
Cột 6 = `IAX2/ToB-21683` → cuộc gọi **đi qua trunk**

**B → A** (gọi vào số public):
```
"","0951000008","0952014308","outbound-b","0951000008",
    "Local/...;2","IAX2/ToA-18517","Dial","IAX2/ToA/0952014308"
```
Và trên A nhận được:
```
"","0951000008","s","ivr-main","0951000008",
    "IAX2/ToB-287","","BackGround","custom/welcome-abc"
```
→ A đã **phát lời chào IVR**

### Thống kê

| Chỉ số | Giá trị |
|---|---|
| Bản ghi CDR trên A | 50+ |
| Cuộc gọi đi qua trunk A→B | 16+ |
| Cuộc gọi đi qua trunk B→A | 10+ |
| File ghi âm (MixMonitor) | 5 |

📁 Ảnh minh chứng chi tiết trong [`screenshots/`](screenshots/)

---

## 📂 Cấu trúc repo

```
project-tong-dai-thoai/
├── configs/
│   ├── A/                       # Tổng đài A (công ty ABC)
│   │   ├── extensions.conf      # dialplan + IVR + conference (273 dòng)
│   │   ├── sip.conf             # 4 máy SIP + trunk SIP dự phòng
│   │   ├── iax.conf             # 3 máy IAX + trunk [ToB]
│   │   ├── voicemail.conf       # 7 hộp thư
│   │   ├── meetme.conf          # phòng họp 4084
│   │   ├── queues.conf          # sales-queue + tech-queue
│   │   └── musiconhold.conf
│   └── B/                       # Tổng đài B (PSTN giả lập)
│       ├── extensions.conf
│       ├── iax.conf             # trunk [ToA]
│       ├── sip.conf
│       └── voicemail.conf
│
├── screenshots/
│   ├── source/                  # 📄 MÃ NGUỒN ĐẦY ĐỦ (không cắt dòng)
│   │   ├── full/                #    11 ảnh siêu dài, toàn bộ file
│   │   │   ├── 01-extensions-conf.png      (273 dòng, 5640 px)
│   │   │   ├── 02-sip-conf.png
│   │   │   └── ...
│   │   ├── pages/               #    16 ảnh chia trang (in A4 được)
│   │   │   ├── 01-extensions-conf-p01.png
│   │   │   └── ...
│   │   └── html/                #    11 file HTML (copy text được)
│   │       └── 01-extensions-conf.html
│   │
│   ├── output/                  # 🖥️ OUTPUT ASTERISK ĐẦY ĐỦ
│   │   ├── full/                #    20 ảnh (không cắt dòng nào)
│   │   ├── pages/               #    ảnh chia trang cho output dài
│   │   ├── html/                #    19 file HTML (copy text được)
│   │   └── *.txt                #    output gốc dạng text
│   │
│   └── *.png                    #    19 ảnh minh chứng tổng hợp ban đầu
│
├── sounds/custom/               # 12 file WAV lời chào tiếng Việt 8kHz
├── scripts/
│   ├── build_prompts.py         # sinh âm thanh bằng Google TTS
│   ├── make_beep.py             # tạo tiếng pip 1 kHz
│   ├── check_config.py          # kiểm tra lỗi cấu hình
│   ├── check_pair.py            # kiểm tra A <-> B khớp nhau
│   ├── test.sh                  # 44 mục kiểm thử trên VM
│   └── package.py               # đóng gói bài nộp
│
├── BaoCao_Nhom08.pdf            # 📕 BÁO CÁO 27 TRANG, 15 ảnh nhúng
├── BaoCao_Nhom08.html           #    cùng nội dung dạng web
├── demo-project2.mp4            # 🎬 video quay màn hình thật (3:12)
├── demo-project2-full.mp4       # 🎬 video render từ text, ĐẦY ĐỦ (1:38 · 2358 frame)
├── demo-audio.mp3               # 🔊 12 lời chào ghép (104s)
│
├── README.md
├── HUONG-DAN-DEMO.md            # 🎤 kịch bản demo 12 phút + cheat sheet + Q&A
├── HUONG-DAN-TRIEN-KHAI.md      # hướng dẫn từng bước từ đầu
├── HUONG-DAN-LIEN-TONG-DAI.md   # chuyên sâu về trunk IAX2
└── MAU-BAO-CAO.md               # nguồn của báo cáo PDF
```

---

## 🛠️ Công nghệ

| Thành phần | Chi tiết |
|---|---|
| **Tổng đài** | Asterisk 1.6.2.24 (tự biên dịch từ source) |
| **HĐH** | CentOS 5.5 (i686), kernel 2.6.18 |
| **Giao thức** | SIP, IAX2 |
| **Codec** | G.711 µ-law / A-law, GSM |
| **Ảo hoá** | VMware Workstation 17, VMnet8 (NAT) |
| **Âm thanh** | Google TTS (gTTS) + ffmpeg → WAV 8 kHz mono 16-bit |
| **Script** | Python 3 (paramiko, Pillow, mss, pyautogui) |

---

## 📝 Ghi chú kỹ thuật

Những lỗi thực tế đã gặp và cách xử lý (rút ra từ quá trình triển khai):

| Vấn đề | Nguyên nhân | Cách sửa |
|---|---|---|
| `No matching peer found` | `username` không khớp section đối diện | Đặt `username=ToA` ở A, `username=ToB` ở B |
| `Unable to open timing device` | MeetMe cần Dahdi | `modprobe dahdi` hoặc dùng ConfBridge |
| `MeetMe()` lỗi, `meetme list` không tồn tại | `app_meetme.so` không được build vì thiếu `dahdi-linux` | `module show like meetme` = 0 modules → đổi sang `ConfBridge()` (có sẵn từ 1.6.2) |
| Vào 4084 không hỏi PIN | Section sai tên | Phải là `[rooms]` |
| `Unknown keyword: monitor-join` | Không có trong app_queue 1.6.2 | Xoá dòng đó |
| Asterisk tự tắt khi đóng SSH | Nhận SIGHUP | Khởi động bằng `setsid ... &` |
| `asterisk -rx` không kết nối | Socket 755, user không ghi được | `astctlpermissions` trong `[files]` |
| yum lỗi `baseurl` | CentOS 5.5 đã EOL | Dùng `vault.centos.org` hoặc mirror HTTP |
| Windows SSH ↔ CentOS 5 | Thuật toán cũ bị gỡ | `-o KexAlgorithms=+diffie-hellman-group1-sha1` |
| Clone VM trùng MAC/UUID | Copy giữ nguyên `.vmx` | Đổi `uuid.bios` + `uuid.location` |
| Softphone báo **408 Request Timeout** dù cấu hình đúng | `iptables` CentOS chặn UDP mới (`REJECT ... icmp-host-prohibited`) — gói tới card mạng nhưng bị firewall chặn | Mở `5060/udp` (SIP), `4569/udp` (IAX2), `10000-20000/udp` (RTP) trong chain `RH-Firewall-1-INPUT`, rồi `service iptables save` |
| Reboot VM xong tổng đài không chạy | Asterisk biên dịch từ source, không có init script | Tạo `/usr/local/sbin/startast.sh` và gọi trong `/etc/rc.local` |

---

## 📄 License

MIT — xem [LICENSE](LICENSE)

Dự án phục vụ mục đích học tập. Tài liệu gốc của môn học
(đề bài, slide) không được phân phối lại trong repo này.

---

<div align="center">

**Nhóm 08** — Công nghệ Truyền thông Đa phương tiện (NT536)

TP. Hồ Chí Minh, tháng 12 năm 2026

</div>




