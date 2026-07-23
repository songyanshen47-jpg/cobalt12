# encoding_fix.py
"""
编码修复模块 - 解决 Windows 终端中文乱码问题
在所有脚本开头导入此模块即可
"""

import sys
import io
import os


def fix_encoding():
    """
    修复 Windows 终端编码问题
    在脚本开头调用: import encoding_fix; encoding_fix.fix_encoding()
    """
    if sys.platform == 'win32':
        # 设置标准输出为 UTF-8
        try:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
        except Exception as e:
            pass

        # 设置环境变量
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        os.environ['PYTHONUTF8'] = '1'

        print("✅ 编码已设置为 UTF-8")


# 自动执行
fix_encoding()