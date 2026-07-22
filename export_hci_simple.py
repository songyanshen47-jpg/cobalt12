# export_hci_simple.py
"""简单导出HCI日志"""

import subprocess
import os
from datetime import datetime

device_id = "8KE0219604011442"
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
local_dir = f"hci_logs_{timestamp}/"

print("🔍 查找HCI日志文件...")

# 可能的路径
paths = [
    "/data/misc/bluetooth/logs/",
    "/data/misc/bluedroid/",
    "/sdcard/bt_hci_logs/",
    "/storage/emulated/0/Android/data/com.android.bluetooth/files/",
    "/data/log/bluetooth/",
]

found = False
for path in paths:
    print(f"\n📂 检查: {path}")

    # 检查目录是否存在
    cmd = f"adb -s {device_id} shell 'ls {path} 2>/dev/null'"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    if result.stdout.strip():
        print(f"  ✅ 目录存在，文件:")
        for line in result.stdout.strip().split('\n'):
            print(f"    - {line}")

        # 导出
        print(f"\n📥 导出: {path}")
        os.makedirs(local_dir, exist_ok=True)

        cmd = f"adb -s {device_id} pull {path} {local_dir}"
        pull_result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

        if pull_result.returncode == 0:
            print(f"  ✅ 已导出到: {local_dir}")
            found = True
            break
        else:
            print(f"  ❌ 导出失败: {pull_result.stderr}")
    else:
        print(f"  ❌ 目录不存在或为空")

if not found:
    print("\n⚠️ 未找到HCI日志文件")
    print("\n💡 请确认:")
    print("  1. 已在手机上开启'蓝牙HCI信息收集日志'")
    print("  2. 已进行蓝牙操作（连接、传输数据等）")
    print("  3. 可能需要重启蓝牙或重启手机")