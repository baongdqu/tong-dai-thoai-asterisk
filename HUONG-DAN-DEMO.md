# 🎤 HƯỚNG DẪN DEMO — BÁO CÁO SÁNG MAI

> Dành cho buổi báo cáo **Project 2 — Xây dựng tổng đài thoại IP (Nhóm 08)**
> Mục tiêu: **12 phút** trình diễn trước thầy, chứng minh hệ thống **chạy thật**, không chỉ nói trên slide.
> Repo: https://github.com/baongdqu/tong-dai-thoai-asterisk

---

## 🎯 Thầy chấm cái gì? (bám đúng 3 điểm này)

| # | Thầy muốn thấy | Bạn chứng minh bằng |
|:--:|---|---|
| 1 | **Đủ chức năng theo đề** (12 mục trong PDF) | Bảng đối chiếu + demo từng mục |
| 2 | **Chạy thật, không phải vẽ** | CDR, log cuộc gọi, `test.sh` 44/44 PASS, 2 VM sống |
| 3 | **Hiểu mình làm gì** | Trả lời được câu hỏi kỹ thuật (mục ❓ bên dưới) |

> 💡 Câu thần chú mở đầu: *"Hệ thống gồm 2 tổng đài Asterisk 1.6.2.24 trên CentOS 5.5, nối nhau bằng trunk IAX2. Em xin demo theo đúng thứ tự: gọi nội bộ → gọi ra ngoài → IVR → hàng đợi → thư thoại → phòng họp → bằng chứng CDR."*

---

## 🔢 BẢNG THÔNG SỐ — IN RA 1 TỜ (cheat sheet)

### 🖥️ Máy ảo

| Máy | IP | Vai trò | VMware |
|---|---|---|---|
| **Tổng đài A** | `192.168.209.144` | Công ty ABC (trụ sở) | VMnet8 NAT |
| **Tổng đài B** | `192.168.209.145` | PSTN giả lập + chi nhánh | VMnet8 NAT |
| Máy Windows | `192.168.209.1` | Chạy softphone | host của VMnet8 |

### ☎️ Số nội bộ tổng đài A

| Số | Phòng | Giao thức | Mật khẩu | Ghi chú |
|---|---|---|---|---|
| `5085` | Giám đốc | **IAX** | `giadoc5085` | 🎙️ **tự động ghi âm** cuộc gọi |
| `6086` | Nhân sự | SIP | `nhansu6086` | |
| `7081` | Kỹ thuật | IAX | `kythuat7081` | |
| `7082` | Kỹ thuật | SIP | `kythuat7082` | |
| `8080` | Bán hàng | SIP | `banhang8080` | agent queue |
| `8086` | Bán hàng | IAX | `banhang8086` | agent queue |
| `8088` | Bán hàng | SIP | `banhang8088` | agent queue |

### 📞 Tổng đài B + số đặc biệt

| Số | Ý nghĩa | Mật khẩu |
|---|---|---|
| `1101` / `1102` | Máy chi nhánh (SIP) | `chinhanh1101` / `chinhanh1102` |
| `0951000008` | "Điện thoại khách hàng" (IAX) | `khachhang` |
| `0952014308` | Số public của công ty ABC | — |
| `4084` | Phòng họp (ConfBridge) | PIN gia nhập `654321` — xem mục 🔧 |
| `500` | Nghe hộp thư Giám đốc | PIN hộp thư `1234` |
| `*97` / `*98` | Hộp thư của mình / nhập số hộp thư | `1234` |
| `9 + số` | Gọi ra ngoài (bỏ số 9) | — |

### 🔗 Trunk & IVR

| Mục | Giá trị |
|---|---|
| Trunk | IAX2, secret `123456`, A `[ToB]` ↔ B `[ToA]` |
| IVR | `1` bán hàng (queue ringall) · `2` kỹ thuật (rrmemory) · `3` nhân sự · `4` góp ý (ghi âm) · `5` nghe lại |
| Queue | `sales-queue` ringall 3 agent · `tech-queue` rrmemory 2 agent |
| Ghi âm | `/var/spool/asterisk/monitor/gd-*.wav` |
| CDR | `/var/log/asterisk/cdr-csv/Master.csv` |

---

## ✅ ĐÃ CHUẨN BỊ SẴN (kiểm chứng tối 09/12/2026)

| Hạng mục | Trạng thái | Ghi chú |
|---|:--:|---|
| MicroSIP cho 3 máy | ✅ | Cài + tạo 3 shortcut ngoài Desktop, **đã Online thật** |
| Đăng ký SIP | ✅ | A: `6086` (11 ms), `8080` (3 ms) · B: `1101` (5 ms) |
| Trunk IAX2 | ✅ | A→B và B→A đều `OK`, độ trễ 4–9 ms |
| Cuộc gọi thật qua trunk | ✅ | CDR 09/12 13:50 `1101 → IAX2/ToB` **ANSWERED** |
| Tường lửa VM | ✅ đã mở | UDP `5060`, `4569`, `10000-20000` (đã lưu vĩnh viễn) |
| Asterisk tự khởi động | ✅ đã bật | `/usr/local/sbin/startast.sh` + `rc.local`, **đã test reboot** |

> 🎯 Nghĩa là: sáng mai chỉ cần **bật 2 VM** — Asterisk tự lên, 3 softphone tự Online. Không phải gõ lệnh gì.

## 🌙 ĐÊM NAY — CHỈ CÒN 4 VIỆC (~20 phút)

- [ ] **1. Tải bản nộp về máy** (đừng phụ thuộc mạng lớp học)
      → https://github.com/baongdqu/tong-dai-thoai-asterisk/releases/latest (ZIP 26.78 MB, **đã kiểm tra có PDF + 2 video**)
      Giải nén ra `Desktop\Nhom08_Project2\`
- [ ] **2. Mở 3 shortcut MicroSIP → thử 1 vòng** (mục 🧰 bên dưới): `8088` để lại lời nhắn → `*97` + PIN `1234`; và `4084` + PIN `654321` → phải vào được phòng họp. Lỗi thì báo tôi ngay.
- [ ] **3. Tạo snapshot** trong VMware: `VM → Snapshot → Take Snapshot`, đặt tên `DEMO-OK`
- [ ] **4. Ngủ.** Không sửa config gì nữa sau 23h 😅

---

## 🧰 SOFTPHONE — ĐÃ CÀI SẴN

Ngoài Desktop có **3 shortcut**, mỗi cái là một máy điện thoại độc lập:

| Shortcut | Máy | Server | User / Pass |
|---|---|---|---|
| `1 - MicroSIP 6086 (A Nhan su)` | Phòng Nhân sự | `192.168.209.144` | `6086` / `nhansu6086` |
| `2 - MicroSIP 8080 (A Ban hang)` | Phòng Bán hàng (agent) | `192.168.209.144` | `8080` / `banhang8080` |
| `3 - MicroSIP 1101 (B Chi nhanh)` | Khách hàng / chi nhánh | `192.168.209.145` | `1101` / `chinhanh1101` |

- Bấm đúp là chạy. Góc dưới cửa sổ phải hiện **`Online`** màu xanh.
- Muốn gọi: gõ số vào ô trên cùng → Enter. Nhận cuộc gọi: bấm nút xanh.
- Mỗi shortcut là 1 thư mục riêng trong `C:\Users\s3cr3t\MicroSIP-DEMO\` (portable) → **chạy 3 máy cùng lúc được**, không đè cấu hình nhau.

> ⚠️ **Đừng** mở bản MicroSIP ở Start Menu (bản cài) — bản đó không có tài khoản, mở nhầm chỉ tổ rối.
> ⚠️ Nếu di chuyển/đổi tên thư mục `MicroSIP-DEMO` thì shortcut sẽ hỏng → tạo lại shortcut.

### 🎁 Zoiper 5 (IAX — tuỳ chọn, không bắt buộc)

Dùng để máy `5085` (Giám đốc, IAX) nói chuyện với MicroSIP `6086` (SIP)
→ câu chốt đẹp: *"SIP và IAX nói chuyện được với nhau, và cuộc gọi tự động được ghi âm"*.

```
Protocol : IAX2
Domain   : 192.168.209.144
Username : 5085
Password : giadoc5085
```

> ⚠️ Nếu Zoiper đòi tạo tài khoản/không cài được thì **bỏ qua** — kịch bản vẫn chạy đủ với 3 máy MicroSIP và các file âm thanh có sẵn.

---

## 🎧 COPY GHI ÂM VỀ WINDOWS (để bật nghe trong lớp)

Mở PowerShell trên Windows (mạng VMnet8 phải đang bật):

```powershell
mkdir "$env:USERPROFILE\Desktop\demo-sound"
scp root@192.168.209.144:/var/spool/asterisk/monitor/*.wav "$env:USERPROFILE\Desktop\demo-sound\"
scp root@192.168.209.144:/var/spool/asterisk/voicemail/default/5085/INBOX/msg*.wav "$env:USERPROFILE\Desktop\demo-sound\"
```

> Nếu `scp` không kết nối được (OpenSSH trên CentOS 5.5 hay lỗi thuật toán), dùng **WinSCP** kéo–thả 2 thư mục trên.
> Không làm được cũng không sao: bật file trong `demo-sound` bằng Windows Media Player là xong, hoặc dùng `demo-audio.mp3` có sẵn.

---

## 🔧 ĐÃ SỬA GÌ TRÊN 2 MÁY ẢO (nên biết để trả lời thầy)

> Đêm 09/12, khi test thật thì phát hiện 2 lỗi khiến softphone **không đăng ký được** dù cấu hình đúng. Đã sửa và lưu vĩnh viễn:

| Vấn đề | Nguyên nhân | Cách sửa (đã làm, cả A và B) |
|---|---|---|
| Softphone báo **408 Request Timeout** | `iptables` của CentOS chặn mọi UDP mới (rule `REJECT ... icmp-host-prohibited`) → gói SIP vào tới card mạng nhưng bị firewall chặn, Asterisk không bao giờ thấy | Mở UDP `5060` (SIP), `4569` (IAX2), `10000-20000` (RTP), rồi `service iptables save` |
| Sau khi **reboot VM, tổng đài chết** | Asterisk biên dịch từ source, không có init script → không tự chạy | Tạo `/usr/local/sbin/startast.sh` + gọi trong `/etc/rc.local` → **đã test reboot thành công** |
| Phòng họp **4084 báo lỗi, không ai vào được** | `app_meetme.so` chưa từng được build (thiếu `dahdi-linux` + kernel headers) → `module show like meetme` = **0 modules** | Đổi `MeetMe(${CONF_NUM})` → `Authenticate(654321)` + `ConfBridge(4084)` trong `[conference]` (đã làm). `meetme.conf` giữ nguyên làm thiết kế |

Kiểm tra lại nhanh nếu có gì lạ:

```bash
# 1. Tường lửa còn mở đúng cổng?
iptables -L RH-Firewall-1-INPUT -n | head -6
# 2. Asterisk còn sống?
asterisk -rx "core show uptime"
# 3. Nếu chết: khởi động lại (mất ~15 giây)
bash /usr/local/sbin/startast.sh
# 4. Xem log khởi động
tail -5 /var/log/asterisk/boot-start.log
```

---

## 🖥️ SÁNG MAI — TIMELINE

| Giờ | Việc làm |
|---|---|
| **T-45'** | Bật laptop → bật **VM A trước**, đợi login → bật **VM B** (đừng bật cùng lúc). **Asterisk tự chạy**, chờ ~40 giây sau khi login |
| **T-40'** | Trên mỗi VM: `ifconfig eth0 \| grep inet` → phải là `.144` / `.145`. Nếu khác → xem mục 🆘 "IP bị đổi" |
| **T-35'** | `asterisk -rx "core show version"` trên cả 2 → phải ra `1.6.2.24` |
| **T-30'** | `asterisk -rx "iax2 show peers"` → phải thấy `ToB/ToA ... OK` (trunk thông). Nếu `UNKNOWN` → chờ 1 phút |
| **T-25'** | Mở **3 shortcut MicroSIP** → cả 3 phải **Online**. Test loa/mic: từ `6086` gọi `8088` → để lời nhắn → gọi `*97` + PIN `1234` → nghe lại giọng mình |
| **T-15'** | Mở sẵn: ① VMware (2 VM cạnh nhau) ② 3 cửa sổ MicroSIP ③ `BaoCao_Nhom08.pdf` ④ tab GitHub |
| **T-5'** | Tắt thông báo Windows (Focus Assist), tăng cỡ chữ terminal (Ctrl + cuộn chuột), tắt screensaver |
| **T-0'** | 🎤 Bắt đầu |

> 🚨 **Tuyệt đối không** `yum update`, không reboot VM sát giờ, không sửa config lúc này.

---

## 🎬 KỊCH BẢN DEMO — 12 PHÚT, 7 CẢNH

### Cảnh 0 — Mở màn (1') 🗺️

- Mở `BaoCao_Nhom08.pdf` trang **sơ đồ kiến trúc** (hoặc README).
- Nói: *"Hai tổng đài A và B, mỗi cái là một máy ảo CentOS 5.5 chạy Asterisk 1.6.2.24. A là công ty ABC, B đóng vai mạng PSTN bên ngoài. Hai bên nối nhau bằng trunk IAX2. Đây là 2 máy ảo đang chạy thật."*
- Chỉ vào 2 cửa sổ VMware: *"A là .144, B là .145."*

### Cảnh 1 — Chứng minh hệ thống sống (2') 🩺

Mở **terminal của VM A** (đang ở console, không cần SSH):

```bash
asterisk -rx "core show version"
asterisk -rx "sip show peers"
asterisk -rx "iax2 show peers"
```

- Chỉ dòng `ToB/ToA 192.168.209.145 ... OK` → *"Trunk liên tổng đài đang thông, độ trễ 4 ms."*
- Sang **VM B**, chạy đúng 3 lệnh đó → thấy `ToA/ToB ... OK` (chứng minh **2 chiều**).

> 💬 Nếu thầy hỏi "sao biết thật?" → *"Ping IAX2 qualify chạy mỗi 60 giây, đây là kết quả đo thật giữa 2 máy ảo ạ."*

### Cảnh 2 — Gọi nội bộ + gọi ra ngoài (3') 📞

**2a. Nội bộ SIP ↔ SIP**
- MicroSIP `A-6086` bấm **`8080`** → máy `A-8080` (profile thứ 2) reo → nhấc lên nói vài câu.
- *(Nếu không mở được 2 profile: bấm `8088` → hộp thư chưa ai nghe → để lại lời nhắn → bấm `*97` + PIN `1234` nghe lại chính giọng mình. Cách này chứng minh cả **thu** và **phát** âm thanh.)*

**2b. SIP ↔ IAX (nếu có Zoiper)**
- MicroSIP `6086` bấm **`5085`** → Zoiper reo → nhấc lên nói.
- Nói: *"Cuộc gọi này **tự động được ghi âm** vì số 5085 có `MixMonitor` — em sẽ chứng minh ở cảnh 5."*

**2c. Gọi ra ngoài (bấm 9)**
- MicroSIP `6086` bấm **`9` + `0951000008`** → nghe lời chào "khách hàng" phát ra từ tổng đài B.
- Nói: *"Số 9 là mã gọi ra. Asterisk bỏ số 9, đẩy sang B qua trunk, và gắn CALLERID là số public `0952014308` — thầy xem CDR sẽ thấy đúng số này."*

### Cảnh 3 — IVR + hàng đợi ACD (3') 🤖

- MicroSIP profile `B-1101` (vai khách hàng) bấm **`0952014308`** → nghe **lời chào tiếng Việt** (file WAV tự thu).
- Bấm **`1`** → nghe "xin chờ máy" → **nhạc chờ** → máy `A-8080` reo → nhấc lên nói chuyện.
- Cúp máy. Gọi lại, bấm **`2`** → vào `tech-queue` (rrmemory, rung lần lượt từng máy) → hết 90 giây không ai nhấc → nghe thông báo bận rồi cúp.
- Nói: *"Phím 1 là ringall — tất cả agent cùng reo, hết thời gian thì khách được để lại lời nhắn. Phím 2 là rrmemory — rung lần lượt, nhớ máy vừa trực để chia đều tải."*
- 🧠 Ăn điểm: *"Em đặt `TIMEOUT(digit)=4` và `TIMEOUT(response)=12`, dùng `Background` thay vì `Playback` để khách bấm phím **ngắt lời** được."*

### Cảnh 4 — Thư thoại (2') 📬

- MicroSIP `A-6086` bấm **`*97`** → nhập PIN **`1234`** → nghe danh sách lời nhắn vừa để lại ở cảnh 3.
- Hoặc bấm **`500`** → nghe hộp thư Giám đốc.
- Nói: *"Có 7 hộp thư, PIN 1234, tối đa 3 phút mỗi lời nhắn."*

### Cảnh 5 — Phòng họp 4084 + ghi âm (2') 👥

- Từ `A-6086` bấm **`4084`** → nghe lời chào phòng họp → bấm **`654321`** (mật khẩu gia nhập theo đề) → vào phòng.
- Mở thêm `A-8080` bấm `4084` + `654321` → **2 máy nói chuyện trong phòng họp**.
- Trên VM A: `asterisk -rx "core show channels"` → thấy `ConfBridge(4084)`. Nếu gõ sai PIN: `Authenticate` cho nhập lại, quá số lần sẽ cúp.
- Nói phần ghi âm: *"Đây là file ghi âm cuộc gọi với Giám đốc — số 5085 có `MixMonitor` nên tự ghi."*
  → bật file `.wav` trong `Desktop\demo-sound`.
- 🧠 Nếu thầy hỏi **"sao không phải MeetMe?"**: *"MeetMe cần module `app_meetme` + timing source DAHDI. Bản Asterisk biên dịch trên CentOS 5.5 không có `dahdi-linux` nên `app_meetme.so` không được build (`module show like meetme` = 0). Em giữ nguyên `meetme.conf` (pin 654321 / adminpin 123456) làm thiết kế, và dùng `ConfBridge` có sẵn trong 1.6.2 để phòng họp vẫn chạy thật ạ."*

### Cảnh 6 — Bằng chứng cuối (1') 🧾

Trên VM A:

```bash
bash /root/test.sh            # hoặc đường dẫn bạn đã copy test.sh
tail -5 /var/log/asterisk/cdr-csv/Master.csv
```

- Chỉ dòng **`KẾT QUẢ: 44 PASS / 0 FAIL`**.
- Chỉ CDR: *"Đây là cuộc gọi em vừa thực hiện: từ `0951000008` vào `0952014308`, thời lượng thật, trạng thái `ANSWERED`, đi qua `IAX2/ToB`."*
- Kết: *"Repo công khai + bản nộp ZIP + video demo, em gửi thầy link ạ."*

---

## 🆘 PHƯƠNG ÁN B — KHI CÓ SỰ CỐ

| Sự cố | Xử lý tại chỗ |
|---|---|
| 🐌 **VM chưa boot xong / treo** | Đừng đứng chờ im lặng: mở PDF + video `demo-project2.mp4` (3:12, có tiếng) nói tiếp trong lúc chờ |
| 🔌 **IP bị đổi** (DHCP cấp số khác) | Xem mục "IP bị đổi" bên dưới — sửa 4 dòng `host=` rồi reload, mất ~2 phút |
| 📵 **Trunk không lên (UNKNOWN)** | `ifconfig` 2 bên, `ping` chéo; `asterisk -rx "iax2 reload"`; kiểm tra VMware **Network Adapter = VMnet8** |
| 🔇 **Gọi được mà không nghe** | `canreinvite=no` + `nat=yes` đã đặt sẵn; thử `asterisk -rx "sip reload"` |
| 💻 **Softphone không Online** | Trên VM chạy `iptables -L RH-Firewall-1-INPUT -n \| head -6` → phải thấy ACCEPT `5060`/`4569`/`10000:20000`. Thiếu thì chạy lại mục 🔧 |
| 🔥 **Máy ảo không lên nổi** (nặng nhất) | **Chuyển hẳn sang "chế độ bằng chứng"**: PDF (27 trang, 15 ảnh) + video 2 bản + ảnh `screenshots/` + CDR + output test 44 PASS. Nói: *"Em có quay video toàn bộ quá trình chạy thật trên lab, và đây là repo công khai ạ."* |

### 🔧 IP bị đổi — sửa nhanh

Nếu A không còn `.144` hoặc B không còn `.145`:

```bash
# Trên A: sửa IP của B (2 file)
vi /etc/asterisk/iax.conf      # section [ToB]      -> host=<IP mới của B>
vi /etc/asterisk/sip.conf      # section [toB-sip]  -> host=<IP mới của B>
asterisk -rx "iax2 reload"

# Trên B: sửa IP của A
vi /etc/asterisk/iax.conf      # section [ToA]      -> host=<IP mới của A>
vi /etc/asterisk/sip.conf      # section [fromA-sip]-> host=<IP mới của A>
asterisk -rx "iax2 reload"
```

> 💡 Cách chắc ăn nhất: **đặt IP tĩnh** cho 2 VM (`system-config-network`) — 3 phút, khỏi lo cả buổi.

---

## ❓ 12 CÂU HỎI THẦY HAY HỎI — TRẢ LỜI SẴN

| # | Câu hỏi | Trả lời gọn (thuộc lòng) |
|:--:|---|---|
| 1 | Vì sao nối 2 tổng đài bằng **IAX2** mà không phải SIP? | IAX2 dùng **1 cổng UDP 4569** cho cả báo hiệu + thoại, dễ qua NAT, gộp nhiều cuộc gọi trên 1 kết nối. Trunk IAX2 ổn định hơn trong lab. |
| 2 | Bên A ghi `[ToB]` mà `username=ToA`, sao ngược vậy? | `[ToB]` là **tên peer phía mình**, `username` là tên mình gửi đi khi xác thực. Bên B có section `[ToA]` để nhận → đối xứng `[ToA] username=ToB`. |
| 3 | `requirecalltoken=no` để làm gì? | Asterisk 1.6+ mặc định bật *call token* chống spam. Bản 1.6.0 ↔ 1.6.2 lệch nhau nên tắt đi cho trunk thông. |
| 4 | Sao lại `canreinvite=no` + `nat=yes`? | Để **media luôn đi qua Asterisk**: (a) `MixMonitor` ghi âm được, (b) tránh thoại 1 chiều khi qua NAT. |
| 5 | Queue **ringall** khác **rrmemory**? | ringall: **tất cả** agent reo cùng lúc (khách chờ ít, agent bận nhiều). rrmemory: reo **lần lượt**, nhớ máy vừa trực (chia đều tải). |
| 6 | Sao dùng **MeetMe** chứ không ConfBridge? | Ngược lại: đề thiết kế MeetMe (có PIN/admin PIN), nhưng MeetMe cần **timing source DAHDI** — bản build trên CentOS 5.5 không có `dahdi-linux` nên `app_meetme.so` không được tạo. Vì vậy bản chạy thật dùng **ConfBridge** + `Authenticate(654321)` cho mật khẩu gia nhập; `meetme.conf` giữ nguyên làm thiết kế. |
| 7 | Vì sao **không** truyền option `i` hay `a` cho MeetMe? | Ở 1.6, `i` = bắt người dùng **đọc tên** (khác nghĩa so với bản mới), `a` = cấp admin cho **tất cả**. Muốn PIN cho user, admin riêng → để mặc định. |
| 8 | Ghi âm lưu ở đâu, bằng gì? | `MixMonitor()` đặt trong extension `5085` → `/var/spool/asterisk/monitor/gd-<ngày>-<số gọi>.wav`. |
| 9 | Làm sao chứng minh cuộc gọi **đi qua trunk** chứ không phải nội bộ? | CDR có cột **`dstchannel = IAX2/ToB-xxxx`** + `iax2 show peers` thấy `OK` + trên B có log `from-trunk-a`. |
| 10 | IVR dùng `Background` hay `Playback`? Khác gì? | `Background` phát file **nhưng vẫn nhận phím** (ngắt lời được); `Playback` phát hết mới nhận. |
| 11 | Khách không bấm gì thì sao? | Nhánh `t`: đếm 3 lần, nhắc `no-input`, lần 3 phát `goodbye` rồi cúp. Bấm sai → nhánh `i` → `invalid-option` → quay lại menu. |
| 12 | Phiên bản & môi trường? | **CentOS 5.5 + Asterisk 1.6.2.24**, biên dịch từ source (yum đã EOL nên phải trỏ vault), 2 VM VMware Workstation, mạng VMnet8 NAT. |

### 🎯 Ba câu "tủ" nên nói chủ động (không cần thầy hỏi)

1. *"Em dùng `Background` + `TIMEOUT(digit/response)` để menu IVR phản hồi tức thì, không bắt khách chờ hết lời chào."*
2. *"Em phải tắt `requirecalltoken` vì trunk giữa 2 bản Asterisk khác nhau sẽ bị từ chối xác thực."*
3. *"Mọi thứ đều có bằng chứng: CDR 56 bản ghi, 44/44 test PASS, 19 ảnh chụp, 2 video — tất cả trong repo công khai."*

---

## ✅ CHECKLIST 1 TRANG — IN RA DÁN MÀN HÌNH

```
TRƯỚC KHI VÀO LỚP
[ ] 2 VM đã boot (Asterisk tự chạy), đăng nhập root
[ ] IP đúng: A=192.168.209.144   B=192.168.209.145
[ ] asterisk -rx "iax2 show peers"  -> ToB/ToA = OK  (cả 2 máy)
[ ] 3 shortcut MicroSIP tren Desktop -> ca 3 bao Online
[ ] Da goi thu 8088 -> *97 (mic + loa deu ok)
[ ] PDF + video + demo-sound đã mở sẵn trên Desktop
[ ] Tắt thông báo Windows, tắt screensaver, sạc đủ pin

THỨ TỰ DEMO
1. Sơ đồ kiến trúc (PDF)
2. core show version / sip show peers / iax2 show peers
3. 6086 -> 8080 (nội bộ)  |  6086 -> 9 0951000008 (ra ngoài)
4. 1101 -> 0952014308  -> bấm 1 (queue) -> bấm 2 (rrmemory)
5. *97 + PIN 1234 (thư thoại)
6. 4084 + PIN 654321 (phòng họp)  |  core show channels  |  nghe file ghi âm
7. bash test.sh -> 44 PASS  |  tail CDR

CÂU CHỐT
"Toàn bộ mã nguồn, cấu hình, ảnh, video và bản nộp nằm trong repo công khai
 baongdqu/tong-dai-thoai-asterisk. Em xin hết ạ."
```

---

## 📌 NHỮNG LỖI ĐỪNG MẮC

| ❌ Đừng | ✅ Nên |
|---|---|
| Đứng im chờ VM boot | Vừa chờ vừa nói kiến trúc bằng PDF |
| Bấm số sai rồi im lặng | *"Em xin phép bấm lại"* — tự nhiên, không sao |
| Đọc lại slide | Nói **cái slide không có**: lý do chọn, lỗi đã gặp, cách sửa |
| Nói "chắc là do..." | Nói *"em kiểm tra log"* rồi chạy `asterisk -rvvv` |
| Demo quá nhiều tính năng | Ưu tiên 4 cảnh đầu, cảnh 5–6 để dự phòng thời gian |

---

## 🔗 LINK CẦN MỞ SẴN

| Mục | Link / đường dẫn |
|---|---|
| Repo | https://github.com/baongdqu/tong-dai-thoai-asterisk |
| Bản nộp ZIP | https://github.com/baongdqu/tong-dai-thoai-asterisk/releases/latest |
| Toàn bộ file (Code → Download ZIP) | https://github.com/baongdqu/tong-dai-thoai-asterisk |
| Báo cáo PDF | `Desktop\Nhom08_Project2\BaoCao_Nhom08.pdf` |
| Video thật 3:12 | `Desktop\Nhom08_Project2\demo-project2.mp4` |
| Video tổng hợp 1:38 | `Desktop\Nhom08_Project2\demo-project2-full.mp4` |
| **Video softphone mới 2:04** | `Desktop\Nhom08_Project2\demo-project2-softphone.mp4` |
| ⭐ **Video có thuyết minh 2:37** | `Desktop\Nhom08_Project2\demo-project2-softphone-thuyet-minh.mp4` |
| Ảnh minh chứng | `Desktop\Nhom08_Project2\screenshots\` |

---

📌 **Việc duy nhất còn lại của bạn tối nay:** mở 3 shortcut MicroSIP, gọi thử 1 vòng cho chắc micro/loa, tải sẵn PDF + video, rồi tạo snapshot `DEMO-OK`. Sáng mai chỉ việc bật máy.


