# get_current_app.py
"""获取当前打开的App信息"""

import subprocess
import re


def get_current_app(device_id="8KE0219604011442"):
    """获取当前前台应用"""

    # 方法1：通过dumpsys window
    cmd = f"adb -s {device_id} shell dumpsys window | findstr mCurrentFocus"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    if result.stdout:
        # 解析: mCurrentFocus=Window{xxx u0 com.example.app/com.example.MainActivity}
        match = re.search(r'u0\s+([^/]+)/([^\s]+)', result.stdout)
        if match:
            package = match.group(1)
            activity = match.group(2)
            print(f"📱 当前应用:")
            print(f"  包名: {package}")
            print(f"  Activity: {activity}")
            return package, activity

    # 方法2：通过dumpsys activity
    cmd = f"adb -s {device_id} shell dumpsys activity activities | findstr mResumedActivity"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    if result.stdout:
        match = re.search(r'mResumedActivity:.*\{[^}]+\s+([^/]+)/([^\s]+)', result.stdout)
        if match:
            package = match.group(1)
            activity = match.group(2)
            print(f"📱 当前应用:")
            print(f"  包名: {package}")
            print(f"  Activity: {activity}")
            return package, activity

    print("❌ 无法获取当前应用")
    return None, None


if __name__ == "__main__":
    get_current_app()