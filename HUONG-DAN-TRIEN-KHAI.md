# 🔗 HƯỚNG DẪN TRIỂN KHAI 2 TỔNG ĐÀI TỪ ĐẦU

> Tài liệu này hướng dẫn **từng bước** dựng lại toàn bộ hệ thống 2 tổng đài
> từ con số 0, đúng như đã triển khai thực tế.

**Kết quả cuối cùng:**

| Máy ảo | Vai trò | IP |
|---|---|---|
| `trixboxA` | Công ty ABC (đủ 13 chức năng) | `192.168.209.144` |
| `trixboxB` | PSTN giả lập (chi nhánh) | `192.168.209.145` |

---

## 📋 Mục lục

1. [Chuẩn bị](#1--chuẩn-bị)
2. [Cài máy ảo A](#2--cài-máy-ảo-a)
3. [Biên dịch Asterisk](#3--biên-dịch-asterisk)
4. [Khắc phục sự cố môi trường](#4--khắc-phục-sự-cố-môi-trường)
5. [Triển khai cấu hình A](#5--triển-khai-cấu-hình-a)
6. [Clone sang máy ảo B](#6--clone-sang-máy-ảo-b)
7. [Cấu hình B và trunk](#7--cấu-hình-b-và-trunk)
8. [Kiểm thử](#8--kiểm-thử)

---

## 1. 🧰 Chuẩn bị

| Thành phần | Ghi chú |
|---|---|
| VMware Workstation | bản 15+ |
| ISO CentOS 5.5 (i686) | hoặc FreePBX/AsteriskNOW |
| Dung lượng đĩa | **≥ 15 GB** (mỗi VM ~1 GB, nhưng cần chỗ snapshot) |
| RAM | 2 × 1 GB |
| Mạng | VMnet8 (NAT), dải `192.168.209.0/24` |

> ⚠️ **Không đặt VM trên Google Drive/OneDrive** — sẽ chậm và dễ hỏng file.

---

## 2. 🖥️ Cài máy ảo A

### 2.1. Tạo VM

1. VMware → **New Virtual Machine** → **Typical**
2. **Installer disc image** → trỏ tới ISO CentOS 5.5
3. Guest OS: **Linux → CentOS 5** (32-bit)
4. Tên: `trixboxA`
5. Disk: **10 GB**, chọn **Store as single file**
6. **Customize Hardware** → RAM **1024 MB**, Network: **NAT**

### 2.2. Cài CentOS

1. Chọn **Install CentOS** → Next
2. Keyboard: **U.S. English**
3. Partitioning: **Remove all partitions** → review → Next
4. Network: **Edit** → bỏ tick IPv6 → OK
5. Root password: `123456789`
6. Packages: bỏ hết, chỉ giữ **Base** (sẽ cài thêm sau)
7. Reboot

### 2.3. Tạo user thường

```bash
# Đăng nhập root qua console, tạo user
useradd baonguyen
passwd baonguyen           # đặt: 123456789
usermod -a -G wheel baonguyen
```

### 2.4. Kiểm tra IP

```bash
/sbin/ifconfig eth0 | grep "inet addr"
# Ví dụ: inet addr:192.168.209.144
```

Ghi nhớ IP này — sẽ dùng làm `IPA`.

---

## 3. 🔨 Biên dịch Asterisk

### 3.1. Sửa DNS (CentOS 5.5 chưa có DNS)

```bash
cp /etc/resolv.conf /etc/resolv.conf.bak
printf 'nameserver 8.8.8.8\nnameserver 1.1.1.1\n' > /etc/resolv.conf

# Kiểm tra
ping -c 1 8.8.8.8
```

### 3.2. Sửa yum repo (CentOS 5.5 đã EOL)

Repo chính thức đã bị gỡ. Phải dùng vault:

```bash
mkdir -p /root/backup-repos
cp /etc/yum.repos.d/*.repo /root/backup-repos/ 2>/dev/null
rm -f /etc/yum.repos.d/CentOS-Base.repo /etc/yum.repos.d/CentOS-Media.repo

cat > /etc/yum.repos.d/CentOS-Vault.repo <<'EOF'
[base]
name=CentOS-5.5 - Base
baseurl=http://mirror.math.princeton.edu/pub/centos-vault/5.5/os/i386/
gpgcheck=0
enabled=1
EOF

yum clean all
yum list gcc          # phải thấy gói
```

> ⚠️ **Dùng HTTP, không HTTPS** — OpenSSL 0.9.8e của CentOS 5.5
> không bắt tay được TLS mới (`sslv3 alert handshake failure`).

### 3.3. Cài dependencies

```bash
yum -y install gcc gcc-c++ make bison flex \
               ncurses-devel openssl-devel zlib-devel libxml2-devel
```

Nếu yum báo thiếu `krb5-devel`, tải RPM trực tiếp:

```bash
cd /tmp
B=http://mirror.math.princeton.edu/pub/centos-vault/5.5/os/i386/CentOS
wget $B/libxml2-devel-2.6.26-2.1.2.8.i386.rpm
wget $B/ncurses-devel-5.5-24.20060715.i386.rpm
wget $B/openssl-devel-0.9.8e-12.el5_4.6.i386.rpm
wget $B/krb5-devel-1.6.1-36.el5_4.1.i386.rpm
wget $B/zlib-devel-1.2.3-3.i386.rpm
wget $B/flex-2.5.4a-41.fc6.i386.rpm
rpm -ivh --nodeps *.rpm
```

### 3.4. Tải và biên dịch

```bash
cd /usr/src
wget http://downloads.asterisk.org/pub/telephony/asterisk/old-releases/asterisk-1.6.2.24.tar.gz
tar xzf asterisk-1.6.2.24.tar.gz
cd asterisk-1.6.2.24

# Configure (chạy nền vì mất ~2 phút)
nohup ./configure > /tmp/cfg.log 2>&1 &

# Chờ xong rồi build
nohup make -j2 > /tmp/make.log 2>&1 &
```

Theo dõi tiến độ:
```bash
tail -f /tmp/make.log
```

### 3.5. Cài đặt

```bash
make install
```

> 💡 Nếu `make install` bị ngắt (SSH timeout), chạy lại bằng `nohup`:
> ```bash
> nohup make install > /tmp/install.log 2>&1 &
> ```

Nếu thiếu file config:
```bash
cd /usr/src/asterisk-1.6.2.24
mkdir -p /etc/asterisk
for f in configs/*.conf configs/*.conf.sample; do
  [ -f "$f" ] || continue
  base="${f%.sample}"
  [ -f "/etc/asterisk/$(basename $base)" ] || cp "$f" "/etc/asterisk/$(basename $base)"
done
```

### 3.6. Tạo user `asterisk`

```bash
useradd -r -d /var/lib/asterisk -s /sbin/nologin asterisk
id asterisk

mkdir -p /var/run/asterisk /var/log/asterisk /var/spool/asterisk
chown -R asterisk:asterisk /var/run/asterisk /var/log/asterisk \
                            /var/spool/asterisk /var/lib/asterisk
```

### 3.7. File `asterisk.conf` — **quan trọng**

```bash
cat > /etc/asterisk/asterisk.conf <<'EOF'
[directories]
astetcdir => /etc/asterisk
astmoddir => /usr/lib/asterisk/modules
astvarlibdir => /var/lib/asterisk
astdatadir => /var/lib/asterisk
astagidir => /var/lib/asterisk/agi-bin
astspooldir => /var/spool/asterisk
astrundir => /var/run/asterisk
astlogdir => /var/log/asterisk
astsbindir => /usr/sbin

[options]
verbose = 3
debug = 0
nofork = no

; ⚠️ astctl* PHAI nam trong [files], khong phai [options]
[files]
astctlpermissions = 0770
astctlowner = asterisk
astctlgroup = asterisk
EOF

chown asterisk:asterisk /etc/asterisk/asterisk.conf
chmod 640 /etc/asterisk/asterisk.conf
```

> 🚨 **Bẫy:** đặt `astctlpermissions` trong `[options]` sẽ **không có tác dụng**.
> Asterisk 1.6.2 đọc chúng từ section `[files]` (xem `main/asterisk.c`).
> Kết quả: socket `asterisk.ctl` vẫn là 755, user thường không dùng `asterisk -rx` được.

---

## 4. 🔧 Khắc phục sự cố môi trường

### 4.1. X server crash loop

Nếu console hiện:
```
INIT: Id "x" respawning too fast: disabled for 5 minutes
```

Đây là GUI Trixbox không chạy được trên VMware đời mới. **Bỏ qua GUI**,
làm việc hoàn toàn qua SSH. Không ảnh hưởng Asterisk.

### 4.2. Bật SSH key (để script tự động chạy)

Trên Windows:
```powershell
ssh-keygen -t rsa -b 2048 -f vmkey -N '""'
Get-Content vmkey.pub
```

Copy nội dung public key sang VM:
```bash
mkdir -p /home/baonguyen/.ssh
cat >> /home/baonguyen/.ssh/authorized_keys <<'EOF'
ssh-rsa AAAAB3... (dan noi dung vmkey.pub vao day)
EOF
chmod 700 /home/baonguyen/.ssh
chmod 600 /home/baonguyen/.ssh/authorized_keys
chown -R baonguyen:baonguyen /home/baonguyen/.ssh
```

### 4.3. Windows OpenSSH ↔ CentOS 5

OpenSSH mới đã gỡ thuật toán cũ. Phải thêm cờ:

```bash
ssh -i vmkey \
  -o KexAlgorithms=+diffie-hellman-group1-sha1,diffie-hellman-group14-sha1 \
  -o HostKeyAlgorithms=+ssh-rsa,ssh-dss \
  -o PubkeyAcceptedAlgorithms=+ssh-rsa \
  -o PubkeyAcceptedKeyTypes=+ssh-rsa \
  -o Ciphers=+aes128-cbc,3des-cbc \
  -o MACs=+hmac-sha1,hmac-md5 \
  baonguyen@192.168.209.144 "asterisk -rx 'core show version'"
```

---

## 5. 📦 Triển khai cấu hình A

### 5.1. Copy file

```bash
# Từ máy dev
scp "configs/A/*.conf" root@<IPA>:/etc/asterisk/
scp "sounds/custom/*.wav" root@<IPA>:/var/lib/asterisk/sounds/custom/
```

### 5.2. Sửa IP trong config cho khớp mạng

```bash
# Trên VM A
sed -i 's/192.168.209.145/<IP tong dai B>/g' /etc/asterisk/iax.conf
sed -i 's/192.168.209.145/<IP tong dai B>/g' /etc/asterisk/sip.conf
```

### 5.3. Phân quyền

```bash
chown -R asterisk:asterisk /etc/asterisk
chmod 644 /etc/asterisk/*.conf
chown -R asterisk:asterisk /var/lib/asterisk/sounds/custom
```

### 5.4. Khởi động Asterisk

```bash
# Khởi động BỀN VỮNG (setsid tách khỏi phiên SSH)
pkill -9 -f "/usr/sbin/asterisk" 2>/dev/null
sleep 2
rm -f /var/run/asterisk/asterisk.ctl /var/run/asterisk/asterisk.pid
cd /
setsid /usr/sbin/asterisk -U asterisk -G asterisk -p \
   > /var/log/asterisk/console.log 2>&1 < /dev/null &
sleep 15

# Kiểm tra
asterisk -rx "core show version"
asterisk -rx "dialplan show internal"
```

> ⚠️ Nếu dùng `&` thường, đóng SSH sẽ gửi **SIGHUP** làm Asterisk chết.
> Phải dùng `setsid ... &` để tách hoàn toàn.

---

## 6. 🧬 Clone sang máy ảo B

### 6.1. Tắt VM A an toàn

```powershell
# Trên Windows
$vmrun = "C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe"
$A = "C:\Users\<user>\Documents\Virtual Machines\trixboxA\trixboxA.vmx"
& $vmrun -T ws stop $A hard
```

### 6.2. Copy thư mục

```powershell
Copy-Item "C:\...\trixboxA" "C:\...\trixboxB" -Recurse
```

### 6.3. Sửa file `.vmx` — **BẮT BUỘC**

Phải đổi 4 thứ, nếu không 2 VM sẽ xung đột:

| Trường | Sửa thành |
|---|---|
| `displayName` | `"trixboxB"` |
| `uuid.bios` | UUID mới (random) |
| `uuid.location` | UUID mới (random) |
| `ethernet0.generatedAddress` | MAC mới |

Script Python tự động:

```python
import re, uuid, random

VMX = r"C:\...\trixboxB\trixboxA.vmx"
OUT = r"C:\...\trixboxB\trixboxB.vmx"
src = open(VMX, encoding="utf-8").read()

def rnd_uuid():
    u = uuid.uuid4().hex
    p = [u[i:i+2] for i in range(0, 32, 2)]
    return " ".join(p[:8]) + "-" + " ".join(p[8:])

out = re.sub(r'^displayName\s*=\s*".*"', 'displayName = "trixboxB"', src, flags=re.M)
out = re.sub(r'^uuid\.bios\s*=\s*".*"', f'uuid.bios = "{rnd_uuid()}"', out, flags=re.M)
out = re.sub(r'^uuid\.location\s*=\s*".*"', f'uuid.location = "{rnd_uuid()}"', out, flags=re.M)
out = re.sub(r'^nvram\s*=\s*".*"', 'nvram = "trixboxB.nvram"', out, flags=re.M)
out = re.sub(r'^extendedConfigFile\s*=\s*".*"', 'extendedConfigFile = "trixboxB.vmxf"', out, flags=re.M)
open(OUT, "w", encoding="utf-8").write(out)
```

Sau đó đổi tên `trixboxA.nvram` → `trixboxB.nvram`, `trixboxA.vmxf` → `trixboxB.vmxf`,
xoá `trixboxA.vmx`, `vmware.log`, `*.lck`.

### 6.4. Khởi động VM B

```powershell
& $vmrun -T ws start "C:\...\trixboxB\trixboxB.vmx" nogui
```

VMware sẽ tự sinh MAC mới. Tìm IP qua MAC:

```powershell
Get-NetNeighbor -AddressFamily IPv4 |
  Where-Object { $_.LinkLayerAddress -eq "00-0C-29-XX-XX-XX" }
```

---

## 7. ⚙️ Cấu hình B và trunk

### 7.1. Đổi danh tính

```bash
# Trên VM B
sed -i 's/^HOSTNAME=.*/HOSTNAME=trixboxB.localdomain/' /etc/sysconfig/network
hostname trixboxB.localdomain
```

### 7.2. Deploy config B

```bash
# Backup config A cũ
BK=/root/backup-configA-$(date +%Y%m%d-%H%M%S)
mkdir -p "$BK"; cp -a /etc/asterisk/. "$BK"/

# Copy config B
cp configs/B/extensions.conf /etc/asterisk/
cp configs/B/iax.conf /etc/asterisk/
cp configs/B/sip.conf /etc/asterisk/
cp configs/B/voicemail.conf /etc/asterisk/

# Sửa IP trỏ về A
sed -i 's/192.168.209.144/<IP tong dai A>/g' /etc/asterisk/iax.conf
sed -i 's/192.168.209.144/<IP tong dai A>/g' /etc/asterisk/sip.conf

chown -R asterisk:asterisk /etc/asterisk
```

### 7.3. Khởi động B

```bash
pkill -9 -f "/usr/sbin/asterisk"; sleep 2
rm -f /var/run/asterisk/asterisk.ctl
setsid /usr/sbin/asterisk -U asterisk -G asterisk -p \
   > /var/log/asterisk/console.log 2>&1 < /dev/null &
sleep 15
```

### 7.4. Kiểm tra trunk 2 chiều

```bash
# Trên A
asterisk -rx "iax2 show peers"
# Phải thấy: ToB/ToA   <IP-B>  4569 (T)  OK (x ms)

# Trên B
asterisk -rx "iax2 show peers"
# Phải thấy: ToA/ToB   <IP-A>  4569 (T)  OK (x ms)
```

> 🚨 Nếu **UNREACHABLE**: kiểm tra `host=` trong `iax.conf` đã đúng IP chưa,
> và firewall: `service iptables stop`.

---

## 8. 🧪 Kiểm thử

### 8.1. Kiểm tra tự động

```bash
bash test.sh
```

Kết quả mong đợi:
```
============================================================
  KET QUA:  44 PASS  /  0 FAIL
============================================================
```

### 8.2. Gọi thử qua trunk

```bash
# Trên A: gọi ra ngoài (bấm 9)
asterisk -rx "channel originate Local/90951000008@internal application Wait 6"

# Trên B: gọi vào số public
asterisk -rx "channel originate Local/0952014308@outbound-b application Wait 6"

# Xem bản ghi CDR
tail -20 /var/log/asterisk/cdr-csv/Master.csv
```

Cột 6 trong CDR phải ghi `IAX2/ToB-xxxxx` (từ A) hoặc `IAX2/ToA-xxxxx` (từ B).

### 8.3. Kiểm tra từ softphone thật

| Máy | SIP server | Username | Password |
|---|---|---|---|
| Zoiper (IAX) | `<IPA>` | 5085 | giadoc5085 |
| MicroSIP | `<IPA>` | 6086 | nhansu6086 |

Gọi thử:
- `5085` → máy Giám đốc reo
- `4084` → nhập PIN `654321`
- `9 0951000008` → qua trunk sang B
- `1101` → gọi thẳng máy chi nhánh

---

## ✅ Checklist hoàn thành

- [ ] 2 VM chạy, ping được nhau
- [ ] Asterisk 1.6.2.24 chạy trên cả 2
- [ ] `iax2 show peers` → trunk OK cả 2 đầu
- [ ] `sip show peers` → 7 máy trên A, 3 trên B
- [ ] `bash test.sh` → 44/44 PASS
- [ ] CDR có bản ghi `IAX2/ToB-xxxxx` và `IAX2/ToA-xxxxx`
- [ ] Nghe được lời chào tiếng Việt khi gọi `0952014308`
- [ ] Ghi âm hoạt động (`/var/spool/asterisk/monitor/`)
