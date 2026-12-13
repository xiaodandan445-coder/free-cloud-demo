#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
白嫖服务器 · 演示站（单文件，零依赖）

用法：
    python3 serve.py            # 默认 8080
    PORT=8081 python3 serve.py  # 换端口

它做三件事：
  1. 首页  /            返回一个能看的页面，页面上实时显示这台机器的真实信息
  2. 接口  /api/status  返回 JSON（主机名、内核、CPU、内存、运行时长）
  3. 探活  /health      返回 ok

页面上的数字全部来自服务器本身，所以这真是台服务器，当场可证。
"""

import json
import os
import platform
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get('PORT', '8080'))
START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, 'index.html')


def read_first(path, key):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if line.startswith(key):
                    return int(line.split()[1]) * 1024
    except Exception:
        pass
    return 0


def memory_bytes():
    for p in ('/sys/fs/cgroup/memory.max', '/sys/fs/cgroup/memory/memory.limit_in_bytes'):
        try:
            with open(p, 'r', encoding='utf-8') as f:
                v = f.read().strip()
            if v and v not in ('max', '-1'):
                return int(v)
        except Exception:
            pass
    total = read_first('/proc/meminfo', 'MemTotal:')
    if total:
        return total
    try:
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [
                ('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong),
                ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                ('ullAvailExtendedVirtual', ctypes.c_ulonglong),
            ]

        st = MS()
        st.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
        return int(st.ullTotalPhys)
    except Exception:
        return 0


def disk_bytes():
    try:
        import shutil

        return shutil.disk_usage('/').total
    except Exception:
        return 0


def collect():
    up = int(time.time() - START)
    return {
        'hostname': socket.gethostname(),
        'os': platform.system() + ' ' + platform.release(),
        'kernel': platform.version(),
        'arch': platform.machine(),
        'python': platform.python_version(),
        'cpu': os.cpu_count() or 0,
        'mem_gb': round(memory_bytes() / 1024 ** 3, 1) if memory_bytes() else 0,
        'disk_gb': round(disk_bytes() / 1024 ** 3, 1) if disk_bytes() else 0,
        'server_time': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()),
        'uptime_sec': up,
        'uptime': '%d 小时 %d 分 %d 秒' % (up // 3600, up % 3600 // 60, up % 60),
        'region': os.environ.get('CODESPACE_NAME', '') or os.environ.get('HOSTNAME', ''),
    }


def render(info):
    try:
        with open(PAGE, 'r', encoding='utf-8') as f:
            html = f.read()
    except Exception:
        html = '<h1>{{hostname}}</h1><p>{{os}}</p>'
    for k, v in info.items():
        html = html.replace('{{%s}}' % k, str(v))
    return html.encode('utf-8')


class Handler(BaseHTTPRequestHandler):
    server_version = 'FreeCloudDemo/1.0'

    def _send(self, code, body, ctype='text/html; charset=utf-8'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path in ('/', '/index.html'):
            self._send(200, render(collect()))
        elif path == '/api/status':
            body = json.dumps(collect(), ensure_ascii=False, indent=2).encode('utf-8')
            self._send(200, body, 'application/json; charset=utf-8')
        elif path == '/health':
            self._send(200, b'ok', 'text/plain; charset=utf-8')
        else:
            self._send(404, b'404', 'text/plain; charset=utf-8')

    def log_message(self, fmt, *args):
        print('[%s] %s' % (time.strftime('%H:%M:%S'), fmt % args), flush=True)


def main():
    info = collect()
    print('=' * 46)
    print(' 白嫖服务器 · 演示站已启动')
    print(' 主机  : %s' % info['hostname'])
    print(' 系统  : %s' % info['os'])
    print(' CPU   : %s 核   内存: %s G' % (info['cpu'], info['mem_gb']))
    print(' 端口  : %s' % PORT)
    print(' 本机  : http://127.0.0.1:%s' % PORT)
    print('=' * 46, flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), Handler).serve_forever()


if __name__ == '__main__':
    main()
