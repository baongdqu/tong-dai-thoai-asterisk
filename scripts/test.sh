#!/bin/bash
# ============================================================
#  test.sh — Kiểm thử tự động tổng đài Asterisk
#  Chạy TRÊN VM: bash test.sh
#
#  Kiểm tra 44 mục: extension, dialplan, IVR, queue, voicemail,
#  meetme, âm thanh, trunk, CDR, ghi âm.
# ============================================================
PASS=0; FAIL=0
ok()  { echo "  [PASS] $1"; PASS=$((PASS+1)); }
bad() { echo "  [FAIL] $1"; FAIL=$((FAIL+1)); }
chk() { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1"; fi; }

AST=/usr/sbin/asterisk
VMDIR=/var/lib/asterisk/sounds/custom
CFGDIR=/etc/asterisk

echo "================================================================"
echo "  KIỂM THỬ TỔNG ĐÀI ABC — PROJECT 2"
echo "  $(date '+%d/%m/%Y %H:%M:%S')"
echo "================================================================"

echo ""
echo "--- 0. ASTERISK ---"
chk "Asterisk đang chạy" "$AST -rx 'core show version' | grep -q 1.6"
V=$($AST -rx "core show version" 2>/dev/null | head -1)
echo "      $V"

echo ""
echo "--- 1. SỐ NỘI BỘ ---"
N1=$(grep -cE '^\[[0-9]{4}\]' $CFGDIR/sip.conf 2>/dev/null || echo 0)
N2=$(grep -cE '^\[[0-9]{4}\]' $CFGDIR/iax.conf 2>/dev/null || echo 0)
[ "$N1" -ge 4 ] && ok "sip.conf: $N1 máy SIP (cần ≥4)" || bad "sip.conf: $N1 máy SIP"
[ "$N2" -ge 3 ] && ok "iax.conf: $N2 máy IAX (cần ≥3)" || bad "iax.conf: $N2 máy IAX"

echo ""
echo "--- 2. DIALPLAN (10 ngữ cảnh) ---"
for ctx in internal outbound from-trunk-b conference ivr-main \
           ivr-sales ivr-tech ivr-hr ivr-feedback invalid-exten; do
  chk "Context [$ctx]" "$AST -rx 'dialplan show $ctx' | grep -q '$ctx'"
done

echo ""
echo "--- 3. CÁC SỐ ĐẶC BIỆT ---"
for e in 5085 6086 7081 7082 8080 8086 8088 4084 500; do
  chk "Extension $e" "$AST -rx 'dialplan show $e' | grep -q '$e'"
done

echo ""
echo "--- 4. GỌI RA NGOÀI (bấm số 9) ---"
chk "Pattern _9X. trong [internal]" \
    "$AST -rx 'dialplan show internal' | grep -q '_9X.'"
chk "Ngữ cảnh [outbound] có pattern" \
    "$AST -rx 'dialplan show outbound' | grep -q '_X.'"

echo ""
echo "--- 5. IVR 5 PHÍM ---"
for k in 1 2 3 4 5; do
  chk "Phím $k trong [ivr-main]" \
      "$AST -rx 'dialplan show ivr-main' | grep -qE \"'$k' =>\""
done

echo ""
echo "--- 6. HÀNG ĐỢI ACD ---"
chk "Queue sales-queue (ringall)" \
    "$AST -rx 'queue show sales-queue' | grep -q ringall"
chk "Queue tech-queue (rrmemory)" \
    "$AST -rx 'queue show tech-queue' | grep -q rrmemory"
chk "sales-queue có ≥3 thành viên" \
    "[ \$(grep -c 'member =>' $CFGDIR/queues.conf) -ge 3 ]"

echo ""
echo "--- 7. HỘP THƯ THOẠI ---"
NB=$(grep -cE '^[0-9]{4} =>' $CFGDIR/voicemail.conf 2>/dev/null || echo 0)
[ "$NB" -ge 7 ] && ok "voicemail.conf: $NB hộp thư (cần ≥7)" \
                || bad "voicemail.conf: $NB hộp thư"
chk "Hộp thư Giám đốc 5085" "grep -q '^5085 =>' $CFGDIR/voicemail.conf"

echo ""
echo "--- 8. PHÒNG HỌP MEETME ---"
chk "Section [rooms] đúng chuẩn" "grep -q '^\[rooms\]' $CFGDIR/meetme.conf"
chk "Phòng 4084 có pin" "grep -q 'conf => 4084,654321' $CFGDIR/meetme.conf"
chk "Có adminpin 123456" "grep -q '4084,654321,123456' $CFGDIR/meetme.conf"
chk "Phòng 4084 chạy được (ConfBridge)" \
    "$AST -rx 'dialplan show 4084@conference' | grep -q 'ConfBridge(4084)'"

echo ""
echo "--- 9. ÂM THANH LỜI CHÀO ---"
NW=$(ls $VMDIR/*.wav 2>/dev/null | wc -l)
[ "$NW" -ge 12 ] && ok "$NW file WAV tiếng Việt (cần ≥12)" \
                 || bad "Chỉ có $NW file WAV"

echo ""
echo "--- 10. TRUNK LIÊN TỔNG ĐÀI ---"
chk "Trunk [ToB] trong iax.conf" "grep -q '^\[ToB\]' $CFGDIR/iax.conf"
chk "Trunk có secret" "grep -A5 '^\[ToB\]' $CFGDIR/iax.conf | grep -q secret"
P=$($AST -rx "iax2 show peers" 2>/dev/null | grep ToB)
echo "      $P"

echo ""
echo "--- 11. CUỘC GỌI THẬT (CDR) ---"
NC=$(wc -l < /var/log/asterisk/cdr-csv/Master.csv 2>/dev/null || echo 0)
[ "$NC" -ge 10 ] && ok "$NC bản ghi CDR" || bad "Chỉ có $NC bản ghi CDR"
chk "Có cuộc gọi ANSWERED" \
    "grep -q ANSWERED /var/log/asterisk/cdr-csv/Master.csv"

echo ""
echo "--- 12. GHI ÂM ---"
NR=$(find /var/spool/asterisk/monitor -name '*.wav' 2>/dev/null | wc -l)
[ "$NR" -ge 1 ] && ok "$NR file ghi âm cuộc gọi" || bad "Không có file ghi âm"

echo ""
echo "================================================================"
echo "  KẾT QUẢ:  $PASS PASS  /  $FAIL FAIL"
echo "================================================================"

exit $([ "$FAIL" -eq 0 ] && echo 0 || echo 1)
