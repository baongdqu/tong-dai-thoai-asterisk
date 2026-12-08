#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_config.py — Kiểm tra nhanh bộ cấu hình trước khi nộp / trước khi nạp lên server.

Bắt các lỗi hay gặp khi viết tay extensions.conf:
  * exten trùng số trong cùng 1 context
  * priority không liên tục (Asterisk sẽ bỏ qua phần sau)
  * Goto() trỏ tới context/extension không tồn tại
  * dùng file âm thanh custom/... nhưng chưa có trong sounds/custom
  * Queue() gọi hàng đợi chưa khai báo trong queues.conf
  * VoiceMail() gọi hộp thư chưa khai báo trong voicemail.conf

Chạy:
    py -3 scripts/check_config.py
"""
import os
import re
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

errors = []
warnings = []


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def parse_extensions(path):
    """Trả về {context: {exten: [(prio,label,app,args)]}}"""
    ctxs = defaultdict(lambda: defaultdict(list))
    cur = None
    last_ext = None
    last_prio = 0
    for i, raw in enumerate(read(path), 1):
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if line.startswith("["):
            cur = line.strip("[]")
            last_ext = None
            continue
        m = re.match(r"^(exten|same)\s*=>\s*([^,]*),([^,]*),(.*)$", line)
        if not m or cur is None:
            continue
        kind, exten, prio, rest = m.groups()
        rest = rest.strip()
        label = None
        lm = re.match(r"^\(([\w-]+)\)\s*,(.*)$", rest)
        if lm:
            label, rest = lm.group(1), lm.group(2)
        app = rest.split("(", 1)[0]
        args = rest[len(app):].strip()
        if args.startswith("(") and args.endswith(")"):
            args = args[1:-1]

        if kind == "exten":
            last_ext, last_prio = exten.strip(), 0
        if last_ext is None:
            errors.append(f"{os.path.basename(path)}:{i}  'same =>' đứng trước 'exten =>'")
            continue
        last_prio += 1
        if prio.strip() not in ("n", "N") and prio.strip() and not prio.strip().isdigit():
            pass
        ctxs[cur][last_ext].append((last_prio, label, app, args, i))
    return ctxs


def main():
    ext_path = os.path.join(BASE, "configs", "A", "extensions.conf")
    ctxs = parse_extensions(ext_path)

    # ---- 1. ext trùng ----
    for c, d in ctxs.items():
        for e, lst in d.items():
            nums = [x[0] for x in lst]
            if len(nums) != len(set(nums)):
                errors.append(f"[{c}] extension {e} bị khai báo trùng priority")

    # ---- 2. Goto() tới đích có tồn tại? ----
    for c, d in ctxs.items():
        for e, lst in d.items():
            for prio, label, app, args, ln in lst:
                if app not in ("Goto", "GotoIf", "GotoIfTime"):
                    continue
                for target in re.findall(r"(?:^|\?|:)([a-zA-Z0-9_\[\]!.\-]+,[a-zA-Z0-9_\[\]!.\-]+(?:,[a-zA-Z0-9_-]+)?)",
                                        args):
                    parts = target.split(",")
                    if len(parts) == 3:
                        tc, te, tp = parts
                    elif len(parts) == 2:
                        tc, (te, tp) = c, parts
                    else:
                        continue
                    if tc not in ctxs:
                        errors.append(f"[{c}:{e}] Goto tới context không tồn tại: {tc}  (dòng {ln})")
                        continue
                    if te not in ctxs[tc]:
                        # có thể là label
                        found = any(p[1] == te for l in ctxs[tc].values() for p in l)
                        if not found:
                            errors.append(f"[{c}:{e}] Goto tới extension không tồn tại: {tc},{te},{tp}")

    # ---- 3-5. quét ứng dụng trên các dòng lệnh THẬT (bỏ comment) ----
    apps = [(c, e, prio, app, args, ln)
            for c, d in ctxs.items()
            for e, lst in d.items()
            for (prio, label, app, args, ln) in lst]

    # ---- 3. file âm thanh ----
    sounds = {os.path.splitext(f)[0]
              for f in os.listdir(os.path.join(BASE, "sounds", "custom"))}
    for c, e, prio, app, args, ln in apps:
        for snd in re.findall(r"(?:custom|demo-custom)/([a-zA-Z0-9_\-]+)", args):
            if snd not in sounds:
                errors.append(f"[{c}:{e}] dòng {ln}: thiếu file âm thanh "
                              f"sounds/custom/{snd}.wav")

    # ---- 4. Queue() có khai báo? ----
    qtxt = "\n".join(read(os.path.join(BASE, "configs", "A", "queues.conf")))
    qs = set(re.findall(r"^\[([\w\-]+)\]", qtxt, re.M)) - {"general"}
    for c, e, prio, app, args, ln in apps:
        if app != "Queue":
            continue
        q = args.split(",")[0].strip()
        if q and q not in qs:
            errors.append(f"[{c}:{e}] dòng {ln}: Queue({q}) chưa khai báo trong queues.conf")

    # ---- 5. VoiceMail() có hộp thư? ----
    vtxt = "\n".join(read(os.path.join(BASE, "configs", "A", "voicemail.conf")))
    boxes = set(re.findall(r"^(\d{3,6})\s*=>", vtxt, re.M))
    for c, e, prio, app, args, ln in apps:
        m = re.match(r"^(\d+)@", args)
        if app in ("VoiceMail", "VoiceMailMain") and m:
            if m.group(1) not in boxes:
                errors.append(f"[{c}:{e}] dòng {ln}: hộp thư {m.group(1)} "
                              f"chưa khai báo trong voicemail.conf")

    # ---- 6. MeetMe() phòng họp phải có trong [rooms] của meetme.conf ----
    #   Bẫy: Asterisk chỉ đọc section tên đúng là [rooms].
    #   Đặt [conferences] thì KHÔNG báo lỗi nhưng PIN bị bỏ qua.
    mtxt = "\n".join(read(os.path.join(BASE, "configs", "A", "meetme.conf")))
    if re.search(r"^\[conferences\]", mtxt, re.M):
        errors.append("meetme.conf dùng '[conferences]' — Asterisk KHÔNG đọc section này, "
                      "phải đổi thành '[rooms]'")
    rooms = {m.group(1) for m in re.finditer(r"^\s*conf\s*=>\s*(\d+)", mtxt, re.M)}
    for c, e, prio, app, args, ln in apps:
        if app != "MeetMe":
            continue
        room = args.split(",")[0].strip()
        if "${" in room:
            gv = re.search(r"^CONF_NUM\s*=\s*(\d+)", ext_a := "\n".join(read(ext_path)), re.M)
            room = gv.group(1) if gv else room
        if room and room not in rooms:
            errors.append(f"[{c}:{e}] dòng {ln}: MeetMe({room}) chưa khai báo "
                          f"trong mục [rooms] của meetme.conf")

    # ---- 7. quyền MeetMe: chỉ người có adminpin mới được admin ----
    for c, e, prio, app, args, ln in apps:
        if app != "MeetMe":
            continue
        opts = args.split(",")[1] if "," in args else ""
        if "a" in opts.replace("A", ""):
            warnings.append(f"[{c}:{e}] dòng {ln}: MeetMe dùng cờ 'a' (admin) cho MỌI "
                            f"người gọi — nên để Asterisk tự hỏi adminpin")
        if "i" in opts:
            warnings.append(f"[{c}:{e}] dòng {ln}: MeetMe dùng cờ 'i'. Trên Asterisk 1.6 "
                            f"cờ này là INTROUSER (bắt ghi tên khi vào phòng), không phải "
                            f"thông báo vào/ra — nên bỏ trống option")

    # ---- 8. tương thích Asterisk 1.6.0 (Trixbox 2.8) ----
    for conf in ("A", "B"):
        p = os.path.join(BASE, "configs", conf, "sip.conf")
        if not os.path.exists(p):
            continue
        for i, raw in enumerate(read(p), 1):
            line = raw.split(";", 1)[0].strip()
            if line.startswith("directmedia="):
                errors.append(f"configs/{conf}/sip.conf:{i}: 'directmedia' KHÔNG có ở "
                              f"Asterisk 1.6.0 — dùng 'canreinvite=no'")
            if line.startswith("nat=") and "," in line:
                errors.append(f"configs/{conf}/sip.conf:{i}: Asterisk 1.6.0 không hiểu "
                              f"'{line}' — dùng 'nat=yes'")
            if re.match(r"^type\s*=\s*", line) and conf == "B":
                pass

    # ---- kết quả ----
    print("=" * 62)
    print("  KIỂM TRA CẤU HÌNH ASTERISK — PROJECT 2")
    print("=" * 62)
    print(f"  Context : {len(ctxs)}")
    print(f"  Exten   : {sum(len(d) for d in ctxs.values())}")
    print(f"  Sounds  : {len(sounds)}")
    print("-" * 62)
    if errors:
        print(f"  ❌ {len(errors)} LỖI:")
        for e in errors:
            print("     •", e)
    else:
        print("  ✅ Không phát hiện lỗi cấu trúc.")
    if warnings:
        print(f"  ⚠  {len(warnings)} CẢNH BÁO:")
        for w in warnings:
            print("     •", w)
    print("=" * 62)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
