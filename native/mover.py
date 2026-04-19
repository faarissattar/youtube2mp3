#!/usr/bin/env python3
import sys, json, struct, shutil, os

def read_msg():
    raw = sys.stdin.buffer.read(4)
    if not raw:
        sys.exit(0)
    n = struct.unpack('@I', raw)[0]
    return json.loads(sys.stdin.buffer.read(n).decode())

def send_msg(obj):
    data = json.dumps(obj).encode()
    sys.stdout.buffer.write(struct.pack('@I', len(data)) + data)
    sys.stdout.buffer.flush()

msg = read_msg()
src = msg.get('path', '')
dst_dir = os.path.expanduser('~/Desktop/Beats')
dst = os.path.join(dst_dir, os.path.basename(src))

try:
    os.makedirs(dst_dir, exist_ok=True)
    shutil.move(src, dst)
    send_msg({'ok': True, 'dst': dst})
except Exception as e:
    send_msg({'ok': False, 'error': str(e)})