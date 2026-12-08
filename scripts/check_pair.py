#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_pair.py — Kiểm tra tính NHẤT QUÁN giữa cấu hình tổng đài A và B.

Đây là loại lỗi hay gặp nhất khi làm project 2 tổng đài:
  * A trỏ host sang IP của chính nó  -> trunk không bao giờ lên
  * username ở A không khớp tên section ở B -> IAX báo "no matching peer"
  * context gửi sang B không tồn tại trong extensions.conf của B -> cuộc gọi rớt
  * cùng 1 extension khai báo ở cả 2 tổng đài nhưng khác giao thức

Chạy:
    py -3 scripts/check_pair.py
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(BASE, "configs", "A")
B = os.path.join(BASE, "configs", "B")

errors, notes = [], []


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sections(txt):
    """Trả {ten_section: {key: value}}
    Hỗ trợ cả cú pháp kế thừa:  [6086](template-sip)
    """
    out, cur = {}, None
    for raw in txt.splitlines():
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if line.startswith("["):
            m = re.match(r"^\[([^\]]+)\](?:\(([^)]*)\))?", line)
            if m:
                cur = m.group(1).strip()
                out.setdefault(cur, {})
            continue
        if cur and "=" in line and line[0] not in "[(":
            k, v = line.split("=", 1)
            out[cur][k.strip()] = v.strip()
    return out


def contexts(txt):
    return set(re.findall(r"^\[([\w\-]+)\]", txt, re.M)) - {"general", "globals"}


def must(cond, err_msg, ok_msg):
    """cond đúng -> ghi nhận ok_msg ; sai -> ghi lỗi err_msg."""
    if cond:
        notes.append("✔ " + ok_msg)
    else:
        errors.append(err_msg)


def main():
    iax_a, iax_b = sections(read(os.path.join(A, "iax.conf"))), \
                   sections(read(os.path.join(B, "iax.conf")))
    ext_a, ext_b = read(os.path.join(A, "extensions.conf")), \
                   read(os.path.join(B, "extensions.conf"))
    ctx_b = contexts(ext_b)
    ctx_a = contexts(ext_a)

    # ---- 1. IP: mỗi bên phải trỏ sang IP của BÊN KIA ----
    ip_a = iax_a.get("ToB", {}).get("host", "")
    ip_b = iax_b.get("ToA", {}).get("host", "")
    must(ip_a and ip_b, "Chưa khai báo host cho một trong 2 đầu trunk",
         "Đã khai báo host cho cả 2 đầu trunk")
    must(ip_a != ip_b,
         f"IP trunk A->B ({ip_a}) KHÔNG được trùng IP B->A ({ip_b}) — "
         f"mỗi bên phải trỏ sang máy kia",
         f"IP trunk A->B ({ip_a}) khác IP B->A ({ip_b})")

    # ---- 2. username khớp tên section bên kia ----
    u_a = iax_a.get("ToB", {}).get("username", "")
    u_b = iax_b.get("ToA", {}).get("username", "")
    must(u_a == "ToA",
         f"A phải khai báo username=ToA (đang là '{u_a}') để khớp section [ToA] bên B",
         "A khai báo username=ToA, khớp section [ToA] bên B")
    must(u_b == "ToB",
         f"B phải khai báo username=ToB (đang là '{u_b}') để khớp section [ToB] bên A",
         "B khai báo username=ToB, khớp section [ToB] bên A")

    # ---- 3. secret 2 đầu giống nhau ----
    s_a = iax_a.get("ToB", {}).get("secret", "")
    s_b = iax_b.get("ToA", {}).get("secret", "")
    must(s_a == s_b and bool(s_a),
         f"secret 2 đầu trunk phải giống nhau (A='{s_a}', B='{s_b}')",
         f"secret 2 đầu trunk giống nhau ('{s_a}')")

    # ---- 4. context phải tồn tại trên chính máy khai báo ----
    #  A.[ToB].context = ngữ cảnh A dùng để xử lý cuộc gọi ĐI VÀO từ B
    #                  -> phải tồn tại trong extensions.conf của A
    #  B.[ToA].context = ngữ cảnh B dùng để xử lý cuộc gọi ĐI VÀO từ A
    #                  -> phải tồn tại trong extensions.conf của B
    c_in_on_a = iax_a.get("ToB", {}).get("context", "")
    c_in_on_b = iax_b.get("ToA", {}).get("context", "")
    must(c_in_on_a in ctx_a,
         f"A khai báo context '{c_in_on_a}' cho cuộc gọi từ B, "
         f"nhưng ngữ cảnh này KHÔNG có trong extensions.conf của A",
         f"A nhận cuộc gọi từ B vào ngữ cảnh [{c_in_on_a}]")
    must(c_in_on_b in ctx_b,
         f"B khai báo context '{c_in_on_b}' cho cuộc gọi từ A, "
         f"nhưng ngữ cảnh này KHÔNG có trong extensions.conf của B",
         f"B nhận cuộc gọi từ A vào ngữ cảnh [{c_in_on_b}]")

    # ---- 5. A phải có ngữ cảnh gọi ra và ngữ cảnh nhận cuộc gọi vào ----
    must("outbound" in ctx_a, "A thiếu ngữ cảnh [outbound] để gọi ra ngoài",
         "A có ngữ cảnh [outbound] để gọi ra ngoài")
    must("ivr-main" in ctx_a, "A thiếu ngữ cảnh [ivr-main] cho IVR",
         "A có ngữ cảnh [ivr-main] cho IVR")

    # ---- 6. số public khai báo 2 nơi phải giống nhau ----
    pub_a = re.search(r"PUBLIC_NUM=(\S+)", ext_a)
    pub_b = re.search(r"PUBLIC_ABC=(\S+)", ext_b)
    if pub_a and pub_b:
        must(pub_a.group(1) == pub_b.group(1),
             f"Số public phải giống nhau ở 2 tổng đài "
             f"(A='{pub_a.group(1)}', B='{pub_b.group(1)}')",
             f"Số public giống nhau ở 2 tổng đài ({pub_a.group(1)})")

    # ---- 7. đọc số trong đề bài ----
    must("0952014308" in ext_a and "0952014308" in ext_b,
         "Số public 0952014308 (xx=08) chưa có mặt ở cả 2 tổng đài",
         "Số public 0952014308 (xx=08) có mặt ở cả 2 tổng đài")
    must("0951000008" in ext_b,
         "Số bên ngoài 0951000008 chưa có trên tổng đài B",
         "Số bên ngoài 0951000008 có trên tổng đài B")

    # ---- 8. mọi máy SIP/IAX được Dial() đều phải có khai báo ----
    sip_a = sections(read(os.path.join(A, "sip.conf")))
    missing = sorted(ch for ch in set(re.findall(r"Dial\((?:SIP|IAX2)/(\d+)", ext_a))
                     if ch not in sip_a and ch not in iax_a)
    must(not missing,
         "Các máy được Dial() nhưng chưa khai báo trong sip.conf/iax.conf của A: "
         + ", ".join(missing),
         f"Cả {len(set(re.findall(r'Dial\(\S+/(\d+)', ext_a)))} máy được Dial() "
         f"đều đã khai báo trong sip.conf/iax.conf")

    print("=" * 66)
    print("  KIỂM TRA NHẤT QUÁN  TỔNG ĐÀI A  <->  TỔNG ĐÀI B")
    print("=" * 66)
    for n in notes:
        print("  " + n)
    print("-" * 66)
    if errors:
        print(f"  ❌ {len(errors)} LỖI:")
        for e in errors:
            print("     •", e)
    else:
        print("  ✅ 2 tổng đài khớp nhau, trunk sẽ lên được.")
    print("=" * 66)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
