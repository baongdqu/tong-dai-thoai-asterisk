#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_prompts.py — Tạo toàn bộ file âm thanh lời chào cho tổng đài ABC.

Vì sao cần script này:
    Project yêu cầu nộp kèm "các file âm thanh báo hiệu". Nếu tự thu bằng
    micro sẽ lệch format, phải convert bằng sox/ffmpeg rất mất thời gian.
    Script này dùng Google TTS (gTTS) sinh thẳng file WAV chuẩn mà Asterisk
    đọc được:  8000 Hz, mono, 16-bit PCM  (đúng format của Playback()).

Chạy:
    py -3 scripts/build_prompts.py

Kết quả:
    sounds/custom/*.wav   -> copy vào /var/lib/asterisk/sounds/custom/
    Gọi trong dialplan bằng:  Playback(custom/welcome-abc)

Yêu cầu:
    py -3 -m pip install gTTS
"""
import os
import sys
import subprocess
import tempfile
import shutil
import wave

try:
    from gtts import gTTS
except ImportError:
    sys.exit("Thiếu thư viện. Chạy: py -3 -m pip install gTTS")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "sounds", "custom")

# ---------------------------------------------------------------------------
# Nội dung các câu thông báo (khớp đúng yêu cầu đề bài)
# ---------------------------------------------------------------------------
PROMPTS = {
    "welcome-abc":
        "Chào mừng quý khách đã gọi đến công ty ABC. "
        "Vui lòng nhấn phím 1 để kết nối với phòng bán hàng. "
        "Nhấn phím 2 để được hỗ trợ về kỹ thuật. "
        "Nhấn phím 3 để biết thông tin tuyển dụng. "
        "Nhấn phím 4 để để lại lời nhắn hay góp ý cho Ban Giám đốc. "
        "Nhấn phím 5 để nghe lại lời chào.",

    "sales-hold":
        "Chào mừng bạn đã đến phòng bán hàng. "
        "Vui lòng đợi trong giây lát để được kết nối với điện thoại viên.",

    "sales-busy":
        "Xin lỗi, hiện tại các điện thoại viên đều bận. "
        "Vui lòng để lại lời nhắn sau tiếng bíp, hoặc thực hiện lại cuộc gọi. "
        "Xin cảm ơn.",

    "tech-hold":
        "Quý khách vui lòng chờ trong giây lát, cuộc gọi sẽ được chuyển "
        "lần lượt đến các kỹ thuật viên.",

    "tech-busy":
        "Xin lỗi, hiện tại các kỹ thuật viên đều bận. "
        "Vui lòng chờ trong giây lát để thực hiện lại cuộc gọi. "
        "Xin cảm ơn.",

    "hr-hold":
        "Quý khách vui lòng chờ trong giây lát, cuộc gọi sẽ được chuyển "
        "đến phòng nhân sự.",

    "feedback-thanks":
        "Xin chân thành cảm ơn bạn đã góp ý cho công ty chúng tôi. "
        "Vui lòng để lại lời nhắn sau tiếng bíp. "
        "Khi hoàn tất, bạn có thể gác máy hoặc nhấn phím thăng để kết thúc.",

    "conf-welcome":
        "Chào mừng bạn đã tham gia phòng họp toàn công ty. "
        "Vui lòng nhập mã PIN để gia nhập phòng họp.",

    "invalid-option":
        "Lựa chọn không hợp lệ. Vui lòng nhấn lại phím theo hướng dẫn.",

    "no-input":
        "Chúng tôi không nhận được lựa chọn của bạn. "
        "Vui lòng nhấn phím theo hướng dẫn.",

    "goodbye":
        "Cảm ơn quý khách đã gọi đến công ty ABC. Xin chào và hẹn gặp lại.",
}


def to_asterisk_wav(mp3_path, wav_path):
    """Chuyển mp3 -> wav 8kHz mono 16-bit bằng ffmpeg."""
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", mp3_path,
        "-ar", "8000",          # sample rate mà Asterisk/G.711 dùng
        "-ac", "1",             # mono
        "-acodec", "pcm_s16le", # 16-bit PCM
        wav_path,
    ]
    subprocess.run(cmd, check=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    tmp = tempfile.mkdtemp()
    ok, fail = 0, 0

    for name, text in PROMPTS.items():
        mp3 = os.path.join(tmp, name + ".mp3")
        wav = os.path.join(OUT_DIR, name + ".wav")
        try:
            gTTS(text=text, lang="vi", slow=False).save(mp3)
            to_asterisk_wav(mp3, wav)
            with wave.open(wav) as w:
                print(f"  ✔ {name}.wav  ({w.getnframes()/w.getframerate():5.1f}s  "
                      f"{w.getframerate()}Hz  {w.getnchannels()}ch)")
            ok += 1
        except Exception as e:
            print(f"  ✘ {name}: {e}")
            fail += 1

    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nXong: {ok} file OK, {fail} lỗi.")
    print(f"Thư mục: {OUT_DIR}")
    print("\nCopy lên server:")
    print("  scp sounds/custom/*.wav root@<IP-server>:/var/lib/asterisk/sounds/custom/")
    print("  astcli -rx 'core reload'   # hoặc asterisk -rx 'dialplan reload'")


if __name__ == "__main__":
    main()
