# bt_monitor/bt_data_monitor.py
"""蓝牙读写数据实时监听器 - 支持拆分拼包 + WiFi连接"""

import subprocess
import threading
import time
import os
import json
import csv
import re
from datetime import datetime
from typing import Optional, List, Dict
from collections import deque


def get_connected_devices() -> List[str]:
    """获取所有已连接的设备（包括 WiFi）"""
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    devices = []
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            device_id = line.split('\t')[0].strip()
            devices.append(device_id)
    return devices


def get_device_serial(device_id: str) -> Optional[str]:
    """
    获取设备的真实序列号（用于 WiFi 设备）
    有些设备用 IP:PORT 无法被 logcat 识别，需要用序列号
    """
    try:
        result = subprocess.run(
            f"adb -s {device_id} shell getprop ro.serialno",
            shell=True, capture_output=True, text=True, timeout=3
        )
        if result.returncode == 0 and result.stdout.strip():
            serial = result.stdout.strip()
            # 检查序列号是否有效（不是空字符串且不包含错误信息）
            if serial and len(serial) > 4 and 'error' not in serial.lower():
                return serial
    except:
        pass
    return None


def get_device_model(device_id: str) -> str:
    """获取设备型号"""
    try:
        result = subprocess.run(
            f"adb -s {device_id} shell getprop ro.product.model",
            shell=True, capture_output=True, text=True, timeout=3
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except:
        pass
    return "Unknown"


def auto_connect_wifi(usb_device_id: str, ip: str = None, port: int = 5555) -> Optional[str]:
    """自动连接 WiFi 设备"""
    print(f"\n📡 尝试 WiFi 连接...")

    if ip is None:
        try:
            result = subprocess.run(
                f"adb -s {usb_device_id} shell ip addr show wlan0 | findstr inet",
                shell=True, capture_output=True, text=True, timeout=5
            )
            match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)/\d+', result.stdout)
            if match:
                ip = match.group(1)
                print(f"   📍 获取到 IP: {ip}")
            else:
                print("   ❌ 无法获取 IP，请在手机上查看")
                return None
        except Exception as e:
            print(f"   ❌ 获取 IP 失败: {e}")
            return None

    print(f"   📡 设置无线调试端口 {port}...")
    subprocess.run(
        f"adb -s {usb_device_id} tcpip {port}",
        shell=True, capture_output=True, timeout=5
    )
    time.sleep(3)

    wifi_device = f"{ip}:{port}"
    print(f"   🔗 连接 {wifi_device}...")
    result = subprocess.run(
        f"adb connect {wifi_device}",
        shell=True, capture_output=True, text=True, timeout=10
    )

    if "connected" in result.stdout.lower():
        print(f"   ✅ WiFi 连接成功: {wifi_device}")
        return wifi_device
    else:
        print(f"   ❌ WiFi 连接失败: {result.stdout}")
        return None


def split_packets(raw_data: str) -> List[str]:
    """拆分拼在一起的数据包"""
    pattern = r'44[0-9A-F]{10,}?59'
    matches = re.findall(pattern, raw_data.upper())
    return matches


def parse_packet(packet: str) -> Optional[Dict]:
    """解析单个数据包"""
    if len(packet) < 14:
        return None
    return {
        'sof': packet[0:2],
        'fc': packet[2:4],
        'ac': packet[4:6],
        'len': packet[6:8],
        'data': packet[8:-4],
        'crc': packet[-4:-2],
        'eof': packet[-2:]
    }


class BTDataMonitor:
    """蓝牙读写数据实时监听器 - 支持 WiFi 连接"""

    def __init__(self, device_id=None):
        self.device_id = device_id
        self._effective_device_id = None  # 实际使用的设备 ID
        self.data_dir = "bt_data/"
        self._create_dirs()

        self.write_data = []
        self.read_data = []
        self.notify_data = []

        self.is_running = False
        self.monitor_thread = None

        self.stats = {
            'write_count': 0,
            'read_count': 0,
            'notify_count': 0,
            'start_time': None,
            'end_time': None
        }

        if self.device_id is None:
            self.device_id = self._auto_detect_device()

        # 获取有效的设备 ID
        self._effective_device_id = self._get_effective_device_id()

        self._clear_old_data()

        print("=" * 60)
        print("🔵 蓝牙读写数据监听系统 (支持拆分拼包 + WiFi)")
        print("=" * 60)
        print(f"📁 数据目录: {self.data_dir}")
        print(f"📱 设备: {self.device_id}")
        if self._effective_device_id != self.device_id:
            print(f"   🔧 使用有效设备 ID: {self._effective_device_id}")
        print("=" * 60)

    def _get_effective_device_id(self) -> Optional[str]:
        """获取实际可用的设备 ID"""
        if not self.device_id:
            return None

        # 如果设备 ID 是 WiFi 格式 (IP:PORT)
        if ':' in self.device_id:
            # 先尝试获取序列号
            serial = get_device_serial(self.device_id)
            if serial:
                print(f"   📍 WiFi 设备序列号: {serial}")
                # 验证序列号是否可用
                result = subprocess.run(
                    f"adb -s {serial} shell echo 'test'",
                    shell=True, capture_output=True, text=True, timeout=3
                )
                if result.returncode == 0 and 'test' in result.stdout:
                    print(f"   ✅ 使用序列号: {serial}")
                    return serial

            # 如果序列号不可用，尝试用纯 IP（去掉端口）
            clean_ip = self.device_id.split(':')[0]
            result = subprocess.run(
                f"adb -s {clean_ip} shell echo 'test'",
                shell=True, capture_output=True, text=True, timeout=3
            )
            if result.returncode == 0 and 'test' in result.stdout:
                print(f"   ✅ 使用纯 IP: {clean_ip}")
                return clean_ip

        # 默认使用原始设备 ID
        return self.device_id

    def _auto_detect_device(self) -> Optional[str]:
        """自动检测设备"""
        devices = get_connected_devices()
        if devices:
            print(f"📱 自动检测到设备: {devices[0]}")
            return devices[0]

        print("📱 未检测到设备，尝试 USB 连接...")
        usb_device = "8KE0219604011442"
        result = subprocess.run(
            f"adb -s {usb_device} shell echo 'test'",
            shell=True, capture_output=True, text=True, timeout=3
        )

        if result.returncode == 0:
            wifi_device = auto_connect_wifi(usb_device)
            if wifi_device:
                return wifi_device

        return None

    def _create_dirs(self):
        os.makedirs(self.data_dir, exist_ok=True)

    def _clear_old_data(self):
        """清空旧数据"""
        print("\n🗑️ 清空旧数据...")
        files = [
            "write_data.csv", "write_data.json",
            "read_data.csv", "read_data.json",
            "notify_data.csv", "notify_data.json"
        ]
        for f in files:
            filepath = os.path.join(self.data_dir, f)
            if os.path.exists(filepath):
                os.remove(filepath)
                print(f"  🗑️ 删除: {f}")

        self.write_data = []
        self.read_data = []
        self.notify_data = []
        self.stats['write_count'] = 0
        self.stats['read_count'] = 0
        self.stats['notify_count'] = 0
        print("✅ 旧数据已清空\n")

    def check_device(self) -> bool:
        """检查设备是否在线"""
        if not self.device_id:
            print("❌ 未指定设备")
            return False

        # 使用有效设备 ID 检查
        check_id = self._effective_device_id or self.device_id

        result = subprocess.run(
            f"adb -s {check_id} shell echo 'test'",
            shell=True, capture_output=True, text=True, timeout=5
        )

        if result.returncode == 0 and 'test' in result.stdout:
            print(f"✅ 设备在线: {check_id}")
            return True

        # 如果设备离线，尝试重新连接（如果是 WiFi 设备）
        if ':' in self.device_id:
            print(f"⚠️ WiFi 设备离线，尝试重新连接...")
            ip, port = self.device_id.split(':')
            result = subprocess.run(
                f"adb connect {ip}:{port}",
                shell=True, capture_output=True, text=True, timeout=5
            )
            if "connected" in result.stdout.lower():
                print(f"✅ 重新连接成功: {self.device_id}")
                # 重新获取有效设备 ID
                self._effective_device_id = self._get_effective_device_id()
                return True

        print(f"❌ 设备离线: {self.device_id}")
        return False

    def start(self, duration: int = 0):
        if not self.check_device():
            print("❌ 设备未连接")
            return False

        self.is_running = True
        self.stats['start_time'] = datetime.now()

        print(f"\n🚀 开始监听蓝牙数据...")
        print(f"⏱️ 开始时间: {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        if duration > 0:
            print(f"⏱️ 将持续 {duration} 秒")
        else:
            print("⏱️ 持续监听中，按 Ctrl+C 停止")
        print("-" * 60)

        # 使用有效设备 ID 清空 logcat
        clear_id = self._effective_device_id or self.device_id
        subprocess.run(f"adb -s {clear_id} logcat -c", shell=True, capture_output=True)

        try:
            if duration > 0:
                self._monitor_with_timeout(duration)
            else:
                self._monitor_until_stop()
        except KeyboardInterrupt:
            print("\n⏹️ 用户中断监听")
        finally:
            self.stop()

        return True

    def _monitor_with_timeout(self, duration: int):
        start_time = time.time()
        self.monitor_thread = threading.Thread(target=self._monitor_logcat, daemon=True)
        self.monitor_thread.start()
        while self.is_running and (time.time() - start_time) < duration:
            time.sleep(1)
            self._print_stats()

    def _monitor_until_stop(self):
        self.monitor_thread = threading.Thread(target=self._monitor_logcat, daemon=True)
        self.monitor_thread.start()
        while self.is_running:
            time.sleep(1)
            self._print_stats()

    def _print_stats(self):
        total = self.stats['write_count'] + self.stats['read_count'] + self.stats['notify_count']
        if total > 0:
            print(
                f"\r📊 已捕获: 写入 {self.stats['write_count']} | 读取 {self.stats['read_count']} | 通知 {self.stats['notify_count']}",
                end="")

    def _monitor_logcat(self):
        """监听 logcat - 使用有效设备 ID"""

        # 使用有效设备 ID
        use_id = self._effective_device_id or self.device_id
        cmd = f'adb -s {use_id} logcat -v time'

        # 打印调试信息
        print(f"   🔧 监听命令: adb -s {use_id} logcat -v time")

        process = subprocess.Popen(
            cmd, shell=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True,
            bufsize=1, encoding='utf-8', errors='ignore'
        )

        line_buffer = deque(maxlen=50)

        while self.is_running:
            try:
                line = process.stdout.readline()
                if not line:
                    continue
                line_buffer.append(line)
                self._parse_line(line, list(line_buffer))
            except Exception as e:
                print(f"   ⚠️ 读取日志异常: {e}")
                time.sleep(1)

        process.terminate()

    def _parse_line(self, line: str, line_buffer: List[str]):
        """解析一行日志"""
        line_lower = line.lower()

        # ===== 写入数据 =====
        if '写入数据成功' in line:
            match = re.search(r'写入数据成功\s+([0-9A-F]+)', line, re.IGNORECASE)
            if match:
                data = match.group(1)
                self._record_write_data(data, line)
            return

        if 'onwritesuccess' in line_lower:
            for buf_line in line_buffer[-5:]:
                match = re.search(r'([0-9A-F]{16,})', buf_line, re.IGNORECASE)
                if match and len(match.group(1)) >= 16:
                    self._record_write_data(match.group(1), line)
                    break

        # ===== 通知数据 =====
        if 'onnotify' in line_lower:
            all_lines = [line] + list(line_buffer)[-15:]
            for buf_line in all_lines:
                match = re.search(r'44[0-9A-F]{10,}59', buf_line, re.IGNORECASE)
                if match:
                    data = match.group(0)
                    self._record_notify_data(data, line)
                    return
            self._record_notify_event(line)
            return

    def _record_write_data(self, data: str, raw_line: str):
        """记录写入数据 - 支持拆分"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

        packets = split_packets(data)

        for pkt in packets:
            parsed = self._parse_data_packet(pkt)
            record = {
                'timestamp': timestamp,
                'raw_data': pkt,
                'parsed': parsed,
                'raw_line': raw_line.strip()
            }
            self.write_data.append(record)
            self.stats['write_count'] += 1

            print(f"\n✍️ [WRITE #{self.stats['write_count']}] {pkt}")
            if parsed:
                print(
                    f"   FC=0x{parsed.get('fc', '??')}, AC=0x{parsed.get('ac', '??')}, DATA=0x{parsed.get('data', '??')}")

        self._save_data()

    def _record_notify_data(self, data: str, raw_line: str):
        """记录通知数据 - 支持拆分"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

        packets = split_packets(data)

        for pkt in packets:
            parsed = self._parse_data_packet(pkt)
            record = {
                'timestamp': timestamp,
                'raw_data': pkt,
                'parsed': parsed,
                'raw_line': raw_line.strip()
            }
            self.notify_data.append(record)
            self.stats['notify_count'] += 1

            print(f"\n📡 [NOTIFY #{self.stats['notify_count']}] {pkt}")
            if parsed:
                print(
                    f"   FC=0x{parsed.get('fc', '??')}, AC=0x{parsed.get('ac', '??')}, DATA=0x{parsed.get('data', '??')}")

        self._save_data()

    def _record_notify_event(self, raw_line: str):
        """记录通知事件"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        record = {
            'timestamp': timestamp,
            'raw_data': 'NOTIFY_EVENT_ONLY',
            'parsed': None,
            'raw_line': raw_line.strip()
        }
        self.notify_data.append(record)
        self.stats['notify_count'] += 1
        self._save_data()

    def _record_read_data(self, data: str, raw_line: str):
        """记录读取数据"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        parsed = self._parse_data_packet(data)
        record = {
            'timestamp': timestamp,
            'raw_data': data,
            'parsed': parsed,
            'raw_line': raw_line.strip()
        }
        self.read_data.append(record)
        self.stats['read_count'] += 1
        self._save_data()

    def _parse_data_packet(self, data: str) -> Optional[Dict]:
        """解析数据包"""
        data = data.strip().upper()
        pattern = r'44([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2,})([0-9A-F]{2})59'
        match = re.search(pattern, data)
        if match:
            return {
                'sof': '44', 'fc': match.group(1), 'ac': match.group(2),
                'len': match.group(3), 'data': match.group(4), 'crc': match.group(5), 'eof': '59',
                'data_int': int(match.group(4), 16) if match.group(4) else 0
            }
        return None

    def _save_data(self):
        """保存数据"""
        if self.write_data:
            with open(os.path.join(self.data_dir, "write_data.csv"), 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['时间', '原始数据', 'FC', 'AC', '数据长度', '数据内容', 'CRC'])
                for r in self.write_data:
                    p = r.get('parsed')
                    writer.writerow([
                        r['timestamp'], r['raw_data'],
                        p.get('fc', '') if p else '',
                        p.get('ac', '') if p else '',
                        p.get('len', '') if p else '',
                        p.get('data', '') if p else '',
                        p.get('crc', '') if p else ''
                    ])
            with open(os.path.join(self.data_dir, "write_data.json"), 'w', encoding='utf-8') as f:
                json.dump(self.write_data, f, ensure_ascii=False, indent=2)

        if self.read_data:
            with open(os.path.join(self.data_dir, "read_data.csv"), 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['时间', '原始数据', 'FC', 'AC', '数据长度', '数据内容', 'CRC'])
                for r in self.read_data:
                    p = r.get('parsed')
                    writer.writerow([
                        r['timestamp'], r['raw_data'],
                        p.get('fc', '') if p else '',
                        p.get('ac', '') if p else '',
                        p.get('len', '') if p else '',
                        p.get('data', '') if p else '',
                        p.get('crc', '') if p else ''
                    ])
            with open(os.path.join(self.data_dir, "read_data.json"), 'w', encoding='utf-8') as f:
                json.dump(self.read_data, f, ensure_ascii=False, indent=2)

        if self.notify_data:
            with open(os.path.join(self.data_dir, "notify_data.csv"), 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['时间', '原始数据', 'FC', 'AC', '数据长度', '数据内容', 'CRC'])
                for r in self.notify_data:
                    p = r.get('parsed')
                    writer.writerow([
                        r['timestamp'], r['raw_data'],
                        p.get('fc', '') if p else '',
                        p.get('ac', '') if p else '',
                        p.get('len', '') if p else '',
                        p.get('data', '') if p else '',
                        p.get('crc', '') if p else ''
                    ])
            with open(os.path.join(self.data_dir, "notify_data.json"), 'w', encoding='utf-8') as f:
                json.dump(self.notify_data, f, ensure_ascii=False, indent=2)

    def stop(self):
        self.is_running = False
        self.stats['end_time'] = datetime.now()

        print("\n" + "-" * 60)
        print("📊 监听统计")
        print("-" * 60)
        print(
            f"  开始时间: {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S') if self.stats['start_time'] else 'N/A'}")
        print(
            f"  结束时间: {self.stats['end_time'].strftime('%Y-%m-%d %H:%M:%S') if self.stats['end_time'] else 'N/A'}")
        print(f"  ✍️ 写入数据: {self.stats['write_count']} 条")
        print(f"  📖 读取数据: {self.stats['read_count']} 条")
        print(f"  📡 通知数据: {self.stats['notify_count']} 条")
        print("-" * 60)

        self._save_data()

        print(f"\n📁 数据已保存到: {self.data_dir}")
        print(f"  📄 write_data.csv / write_data.json")
        print(f"  📄 read_data.csv / read_data.json")
        print(f"  📄 notify_data.csv / notify_data.json")
        print("=" * 60)


if __name__ == "__main__":
    import sys

    print("=" * 60)
    print("🔵 蓝牙读写数据监听系统")
    print("=" * 60)

    devices = get_connected_devices()

    if devices:
        print(f"\n📱 检测到设备:")
        for i, dev in enumerate(devices, 1):
            conn_type = "WiFi" if ':' in dev else "USB"
            model = get_device_model(dev)
            print(f"   {i}. {dev} [{conn_type}] ({model})")

    if len(devices) > 1:
        choice = input(f"\n请选择设备 (1-{len(devices)}，回车使用第一个): ").strip()
        if choice:
            try:
                idx = int(choice) - 1
                device_id = devices[idx]
            except:
                device_id = devices[0]
        else:
            device_id = devices[0]
    elif devices:
        device_id = devices[0]
    else:
        print("\n❌ 未检测到设备")
        print("\n请:")
        print("  1. 插上USB线")
        print("  2. 或使用 WiFi 连接: adb connect 192.168.x.x:5555")
        print("  3. 确认 USB 调试已开启")
        sys.exit(1)

    print(f"\n📱 选中的设备: {device_id}")
    monitor = BTDataMonitor(device_id)

    if not monitor.check_device():
        print("❌ 设备未连接")
        sys.exit(1)

    print("\n请选择监听模式:")
    print("  1. 持续监听 (按 Ctrl+C 停止)")
    print("  2. 定时监听 (60秒)")
    print("  3. 定时监听 (120秒)")

    choice = input("\n请输入选择 (1/2/3): ").strip()
    durations = {'1': 0, '2': 60, '3': 120}
    duration = durations.get(choice, 0)

    monitor.start(duration=duration)