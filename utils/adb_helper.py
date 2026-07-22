# utils/adb_helper.py
"""ADB辅助工具 - 用于蓝牙等系统操作"""

import subprocess
import re
import time
from utils.logger import log


class ADBHelper:
    """ADB辅助类"""

    def __init__(self, device_id=None):
        self.device_id = device_id or "8KE0219604011442"
        self.base_cmd = f"adb -s {self.device_id}"

    def _run_cmd(self, cmd):
        """执行ADB命令"""
        full_cmd = f"{self.base_cmd} {cmd}"
        try:
            result = subprocess.run(full_cmd, shell=True, capture_output=True, text=True)
            return result.stdout.strip(), result.stderr.strip()
        except Exception as e:
            log.error(f"ADB命令执行失败: {e}")
            return "", ""

    # ========== 蓝牙相关 ==========

    def get_bt_status(self):
        """获取蓝牙开关状态"""
        stdout, _ = self._run_cmd("shell settings get global bluetooth_on")
        return stdout.strip() == "1"

    def set_bt_status(self, enable=True):
        """设置蓝牙开关"""
        value = "1" if enable else "0"
        self._run_cmd(f"shell settings put global bluetooth_on {value}")
        log.info(f"蓝牙已{'开启' if enable else '关闭'}")
        time.sleep(1)

    def get_bt_address(self):
        """获取蓝牙地址"""
        stdout, _ = self._run_cmd("shell settings get global bluetooth_address")
        return stdout.strip()

    def get_paired_devices(self):
        """获取已配对设备列表"""
        stdout, _ = self._run_cmd("shell dumpsys bluetooth_manager")
        devices = []

        # 解析配对设备
        pattern = r'name:\s*(\S+)\s+address:\s*([A-F0-9:]+)'
        matches = re.findall(pattern, stdout)
        for name, address in matches:
            devices.append({
                'name': name,
                'address': address
            })
        return devices

    def get_connected_device(self):
        """获取当前连接的蓝牙设备"""
        stdout, _ = self._run_cmd("shell dumpsys bluetooth_manager | findstr Connected")
        if stdout:
            # 解析设备名
            match = re.search(r'name:\s*(\S+)', stdout)
            if match:
                return match.group(1)
        return None

    def get_bt_logs(self, lines=100, filter_str="bluetooth"):
        """获取蓝牙日志"""
        stdout, _ = self._run_cmd(f"logcat -d -v time | findstr -i {filter_str} | tail -{lines}")
        return stdout.split('\n') if stdout else []

    def clear_bt_logs(self):
        """清空蓝牙日志"""
        self._run_cmd("logcat -c")

    def enable_hci_log(self):
        """开启HCI日志（需要root或系统权限）"""
        self._run_cmd("shell bt_hci_log --enable")
        log.info("HCI日志已开启")

    def pull_hci_logs(self, dest_path="./hci_logs/"):
        """导出HCI日志"""
        import os
        os.makedirs(dest_path, exist_ok=True)
        self._run_cmd(f"pull /data/misc/bluetooth/logs/hci_log.pkl {dest_path}")
        log.info(f"HCI日志已保存到: {dest_path}")

    # ========== 系统操作 ==========

    def press_back(self):
        """按返回键"""
        self._run_cmd("shell input keyevent KEYCODE_BACK")

    def press_home(self):
        """按Home键"""
        self._run_cmd("shell input keyevent KEYCODE_HOME")

    def press_recent(self):
        """按最近任务键"""
        self._run_cmd("shell input keyevent KEYCODE_APP_SWITCH")

    def wake_up(self):
        """唤醒屏幕"""
        self._run_cmd("shell input keyevent KEYCODE_WAKEUP")

    def unlock(self):
        """解锁屏幕"""
        self._run_cmd("shell input keyevent KEYCODE_MENU")
        self._run_cmd("shell input keyevent KEYCODE_BACK")