#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
package.py — Đóng gói bài nộp Project 2 thành 1 file ZIP theo đúng yêu cầu đề.

Cấu trúc ZIP:
    Nhom08_Project2/
    ├── BaoCao_Nhom08.md          (khung báo cáo, điền tên rồi xuất PDF)
    ├── README.md                 (hướng dẫn triển khai)
    ├── HUONG-DAN-LIEN-TONG-DAI.md
    ├── demo-project2.mp4         (video demo)
    ├── screenshots/              (13 ảnh minh chứng PNG)
    ├── configs/A/                (7 file cấu hình tổng đài A)
    ├── configs/B/                (4 file cấu hình tổng đài B)
    ├── sounds/custom/            (12 file WAV lời chào)
    └── scripts/                  (script build/test)
"""
import os
import shutil
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"C:\Users\s3cr3t\My Drive\baongdqu@gmail.com\( network engineering )\project - xây dựng tổng đài thoại"
ROOT = "Nhom08_Project2"
OUT = os.path.join(BASE, "Nhom08_Project2.zip")


def add_dir(zf, src, dst_prefix):
    n = 0
    for root, _, files in os.walk(src):
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, src)
            arc = f"{dst_prefix}/{rel}".replace("\\", "/")
            zf.write(full, arc)
            n += 1
    return n


def add_file(zf, path, arcname):
    if os.path.exists(path):
        zf.write(path, f"{ROOT}/{arcname}")
        return 1
    print(f"  ! thieu: {os.path.basename(path)}")
    return 0


def main():
    if os.path.exists(OUT):
        os.remove(OUT)

    print("=" * 64)
    print("  DONG GOI BAI NOP — NHOM 08")
    print("=" * 64)

    total = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        # Tài liệu
        total += add_file(zf, os.path.join(BASE, "MAU-BAO-CAO.md"), "BaoCao_Nhom08.md")
        total += add_file(zf, os.path.join(BASE, "README.md"), "README.md")
        total += add_file(zf, os.path.join(BASE, "HUONG-DAN-LIEN-TONG-DAI.md"),
                          "HUONG-DAN-LIEN-TONG-DAI.md")
        # Video
        total += add_file(zf, os.path.join(BASE, "demo-project2.mp4"), "demo-project2.mp4")
        total += add_file(zf, os.path.join(BASE, "demo-audio.mp3"), "demo-audio.mp3")
        # Ảnh
        n = add_dir(zf, os.path.join(BASE, "screenshots"), f"{ROOT}/screenshots")
        total += n
        print(f"  + screenshots/         {n} file")
        # Cấu hình
        n = add_dir(zf, os.path.join(BASE, "configs", "A"), f"{ROOT}/configs/A")
        total += n
        print(f"  + configs/A/           {n} file")
        n = add_dir(zf, os.path.join(BASE, "configs", "B"), f"{ROOT}/configs/B")
        total += n
        print(f"  + configs/B/           {n} file")
        # Âm thanh
        n = add_dir(zf, os.path.join(BASE, "sounds", "custom"),
                    f"{ROOT}/sounds/custom")
        total += n
        print(f"  + sounds/custom/       {n} file")
        # Script
        n = add_dir(zf, os.path.join(BASE, "scripts"), f"{ROOT}/scripts")
        total += n
        print(f"  + scripts/             {n} file")

    size = os.path.getsize(OUT) / 1024 / 1024
    print()
    print("=" * 64)
    print(f"  TONG: {total} file  ->  {size:.2f} MB")
    print(f"  {OUT}")
    print("=" * 64)

    # Liệt kê nội dung
    print()
    print("  NOI DUNG ZIP:")
    with zipfile.ZipFile(OUT) as zf:
        for info in sorted(zf.infolist(), key=lambda i: i.filename):
            if info.is_dir():
                continue
            print(f"    {info.file_size:>9,} B  {info.filename}")


if __name__ == "__main__":
    main()
