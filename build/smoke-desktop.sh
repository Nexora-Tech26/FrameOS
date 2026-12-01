#!/usr/bin/env bash
set -Eeuo pipefail
mkdir -p smoke
iso=$(find dist -maxdepth 1 -name '*.iso' -print -quit)
xorriso -osirrox on -indev "$iso" -extract /casper/vmlinuz smoke/vmlinuz -extract /casper/initrd smoke/initrd
qemu-system-x86_64 -machine accel=tcg -cpu max -smp 4 -m 4096 -device virtio-vga -display none -monitor unix:smoke/monitor,server=on,wait=off -serial file:smoke/serial.log -cdrom "$iso" -kernel smoke/vmlinuz -initrd smoke/initrd -append 'boot=casper username=frameos hostname=frameos console=ttyS0 systemd.journald.forward_to_console=1 systemd.journald.max_level_console=info ---' >smoke/qemu.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 180); do
 if grep -q 'FRAME_SMOKE_PASS' smoke/serial.log 2>/dev/null; then
  sleep 5
  python3 - <<'PY'
import socket,time,os
s=socket.socket(socket.AF_UNIX);s.connect('smoke/monitor');s.recv(4096);s.sendall(b'screendump smoke/desktop.ppm\n');time.sleep(2);s.close()
PY
  test -s smoke/desktop.ppm
  exit 0
 fi
 if grep -q 'FRAME_SMOKE_FALLBACK' smoke/serial.log 2>/dev/null; then break; fi
 kill -0 "$pid" || break
 sleep 5
done
python3 - <<'PY' || true
import socket,time
s=socket.socket(socket.AF_UNIX);s.connect('smoke/monitor');s.recv(4096);s.sendall(b'screendump smoke/desktop.ppm\n');time.sleep(2);s.close()
PY
echo 'Frame taskbar activation not verified' >&2
exit 1
