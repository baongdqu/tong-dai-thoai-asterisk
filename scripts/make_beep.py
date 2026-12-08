#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_beep.py — Tạo file "tiếng pip" (beep) cho VoiceMail.

Asterisk có sẵn file beep.wav trong sounds, NHƯNG nhiều bản cài thiếu.
Script này sinh 1 file beep 1kHz ngắn 0.4 giây, đúng chuẩn 8kHz mono
để VoiceMail phát trước khi ghi âm.

Chạy:
    py -3 scripts/make_beep.py
"""
import os
import math
import struct
import wave

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "sounds", "custom", "beep.wav")

RATE = 8000
FREQ = 1000.0
DUR = 0.4
VOL = 0.35


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    n = int(RATE * DUR)
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        frames = bytearray()
        for i in range(n):
            # fade in/out 20ms để không bị "pop" ở đầu/cuối
            t = i / RATE
            env = 1.0
            fade = 0.02
            if t < fade:
                env = t / fade
            elif t > DUR - fade:
                env = (DUR - t) / fade
            val = int(VOL * env * 32767 * math.sin(2 * math.pi * FREQ * t))
            frames += struct.pack("<h", max(-32768, min(32767, val)))
        w.writeframes(bytes(frames))
    print(f"  ✔ {OUT}  ({DUR}s, {RATE}Hz, 1kHz tone)")


if __name__ == "__main__":
    main()
