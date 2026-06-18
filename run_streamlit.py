#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Streamlit 安全启动器 — 在导入 Streamlit 之前修复 Windows SSL 证书问题
用法: python run_streamlit.py
等价于: streamlit run scripts/app.py
"""

# ==== 必须在所有 import 之前执行 ====
import os, sys, ssl
os.environ['STREAMLIT_GLOBAL_DEVELOPMENT_MODE'] = 'false'

# Monkey-patch: 绕过 Windows 证书存储加载失败
_original_create_default_context = ssl.create_default_context

def _patched_create_default_context(*args, **kwargs):
    try:
        return _original_create_default_context(*args, **kwargs)
    except ssl.SSLError:
        return ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

ssl.create_default_context = _patched_create_default_context
# ==== SSL patch 完成 ====

# 切换到项目根目录
project_root = os.path.dirname(os.path.abspath(__file__))
os.chdir(project_root)
sys.path.insert(0, project_root)

# 设置命令行参数并启动 Streamlit
sys.argv = [
    'streamlit', 'run',
    'app.py',
    '--server.port', '8501',
    '--browser.serverAddress', 'localhost',
]

if __name__ == '__main__':
    print('Starting Streamlit with SSL patch...')
    print(f'Project: {project_root}')
    print(f'App: app.py')
    print('-' * 50)

    from streamlit.web.cli import main
    main()
