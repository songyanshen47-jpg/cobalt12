# bt_monitor/wireshark_monitor.py
"""Wireshark 蓝牙实时抓包监听系统 - 动态扫描与手动确认版"""

import subprocess
import threading
import time
import os
import json
import csv
import re
import queue
from datetime import datetime

# ==================== 配置区 ====================
TARGET_NAME = "COBALT"             # 目标设备名称关键字
INTERFACE = "COM4-4.6"             # Wireshark 识别到的嗅探接口
TSHARK_EXE = r"D:\Program Files\Wireshark\tshark.exe"
# ===============================================

class WiresharkMonitor:
    def __init__(self):
        self.interface = INTERFACE
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_dir = os.path.dirname(self.script_dir)
        self.data_dir = os.path.join(self.project_dir, "bt_data")
        
        self._create_dirs()

        self.write_data = []
        self.notify_data = []

        self.is_running = False
        self.monitor_thread = None
        self._process = None

        self.packet_queue = queue.Queue()
        self.start_processing = False

        self.stats = {
            'write_count': 0,
            'notify_count': 0,
            'start_time': None,
            'end_time': None
        }

        self._clear_old_data()

        print("=" * 60)
        print("[Wireshark] 蓝牙动态扫描锁定系统 (手动确认过滤版)")
        print("=" * 60)
        print(f"[DIR] 数据目录: {self.data_dir}")
        print(f"[TARGET] 目标名称: {TARGET_NAME}")
        print(f"[IFACE] 抓包接口: {self.interface}")
        print("[!] 请务必确保 Wireshark 软件界面已经完全关闭！")
        print("=" * 60)

    def _create_dirs(self):
        os.makedirs(self.data_dir, exist_ok=True)

    def _clear_old_data(self):
        print("\n[INIT] 初始化并清空数据文档...")
        csv_files = ["write_data.csv", "notify_data.csv"]
        json_files = ["write_data.json", "notify_data.json"]
        
        for f in csv_files:
            filepath = os.path.join(self.data_dir, f)
            with open(filepath, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['时间', '原始数据', 'FC', 'AC', '数据长度', '数据内容', 'CRC'])
            print(f"  [+] 创建/清空: {f}")
            
        for f in json_files:
            filepath = os.path.join(self.data_dir, f)
            with open(filepath, 'w', encoding='utf-8') as file:
                json.dump([], file, ensure_ascii=False, indent=2)
            print(f"  [+] 创建/清空: {f}")

    def scan_for_device(self) -> str:
        """运行 tshark 扫描当前环境，寻找目标名称并返回其最新 MAC 地址"""
        print(f"\n[SCAN] 正在雷达扫描环境中 '{TARGET_NAME}' 的最新 MAC 地址 (请保持设备未连接)...")
        
        # 清除环境变量，确保 extcap 处于纯净扫描模式
        if "NRF_SNIFFER_AUTO_FOLLOW" in os.environ:
            del os.environ["NRF_SNIFFER_AUTO_FOLLOW"]
            
        scan_cmd = [
            TSHARK_EXE,
            "-i", self.interface,
            "-l",
            "-T", "fields",
            "-e", "_ws.col.Source",
            "-e", "btcommon.eir_ad.entry.device_name"
        ]
        
        try:
            scan_process = subprocess.Popen(
                scan_cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE, 
                text=True, 
                encoding='utf-8', 
                errors='ignore'
            )
            
            found_mac = None
            start_scan_time = time.time()
            
            while True:
                # 扫描超时控制 (30秒)
                if time.time() - start_scan_time > 30:
                    print("[SCAN] 扫描超时！请确保设备处于闪烁(广播)状态。")
                    break
                    
                line = scan_process.stdout.readline()
                if not line:
                    break
                    
                parts = line.strip().split('\t')
                if len(parts) >= 2:
                    mac = parts[0]
                    name = parts[1]
                    # 模糊匹配
                    if TARGET_NAME.lower() in name.lower():
                        found_mac = mac
                        print(f"[SCAN] ✅ 成功发现目标！最新 MAC 地址为: {found_mac} (设备名: {name})")
                        break
                        
            scan_process.terminate()
            scan_process.wait(timeout=2)
            return found_mac
            
        except Exception as e:
            print(f"[SCAN] 扫描过程发生异常: {e}")
            return None

    def start(self):
        self.is_running = True
        self.stats['start_time'] = datetime.now()

        # 第一步：动态扫描获取 MAC 地址
        target_mac = self.scan_for_device()
        if not target_mac:
            print("\n[ERROR] 无法找到目标设备，请重试！")
            return

        print(f"\n[RUN] 正在重启嗅探器并强行锁定目标: {target_mac} ...")
        
        # 传递给我们在 nrf_sniffer_ble.py 中注入的补丁，触发底层 follow_device
        os.environ["NRF_SNIFFER_AUTO_FOLLOW"] = target_mac

        # 第二步：先在后台启动真正的 tshark 抓包线程，确保不会漏掉手机连接的那一瞬间数据
        self.monitor_thread = threading.Thread(target=self._run_pipeline, daemon=True)
        self.monitor_thread.start()

        # 第三步：提示用户连接并等待输入 1
        print("-" * 60)
        print("【抓包已在后台悄悄启动！请现在去手机连接蓝牙。】")
        print("【手机连接成功后，请输入数字 1 并回车，开始向显示过滤器输入 btatt.value 进行过滤处理：】")
        print("-" * 60)
        
        while self.is_running:
            try:
                user_input = input().strip()
                if user_input == "1":
                    print("\n[INFO] 已确认连接！正在向显示过滤器应用 btatt.value 并输出同步数据...\n")
                    self.start_processing = True
                    self._process_queue_loop()
                    break
                else:
                    print("输入错误，请输入 1 以开始显示数据：")
            except KeyboardInterrupt:
                print("\n[STOP] 用户中断监听")
                self.stop()
                break

    def _process_queue_loop(self):
        """主线程负责从队列中取出数据并解析，持续到停止"""
        while self.is_running:
            try:
                # 阻塞读取队列，超时0.5秒以便检查 is_running 标志
                line = self.packet_queue.get(timeout=0.5)
                self._parse_tshark_output(line)
            except queue.Empty:
                continue
            except KeyboardInterrupt:
                print("\n[STOP] 用户中断监听")
                self.stop()
                break
        self.stop()

    def _run_pipeline(self):
        """后台抓包管线：负责调用 tshark 并将输出存入队列"""
        tshark_cmd = [
            TSHARK_EXE,
            "-i", self.interface, 
            "-l",  # 强制 tshark 实时刷新标准输出
            "-T", "fields", 
            "-e", "btatt.value",
            "-e", "btatt.opcode",
            "-Y", "btatt"
        ]

        try:
            # bufsize=0 要求不带缓冲，且必须是二进制模式
            self._process = subprocess.Popen(
                tshark_cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                bufsize=0
            )

            # 采用逐行阻塞读取二进制流的方式，完全绕开 Python 的 TextIOWrapper 缓冲
            while self.is_running:
                line_bytes = self._process.stdout.readline()
                if not line_bytes:
                    break  # EOF
                
                try:
                    line = line_bytes.decode('utf-8', errors='ignore').strip()
                    if line:
                        # 核心控制逻辑：抓到的数据存入缓冲队列，等待主线程(输入1之后)来消费
                        self.packet_queue.put(line)
                except:
                    pass
            
            if self.is_running:
                self.stop()

        except Exception as e:
            print(f"\n[ERROR] 抓包进程异常: {e}")
            import sys
            sys.stdout.flush()
            self.stop()

    def _parse_tshark_output(self, line: str):
        """解析 tshark 输出的字段: value\topcode"""
        parts = line.split('\t')
        if not parts or len(parts) < 1: return
        
        value_hex = parts[0].replace(':', '').upper()
        if not value_hex: return

        opcode = parts[1] if len(parts) > 1 else ""
        
        if "52" in opcode or "12" in opcode:
            self._record_data(value_hex, "WRITE")
        elif "1B" in opcode.upper():
            self._record_data(value_hex, "NOTIFY")
        else:
            self._record_data(value_hex, "NOTIFY")

    def _record_data(self, data: str, direction: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        pattern = r'44([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2,}?)([0-9A-F]{2})59'
        matches = list(re.finditer(pattern, data))
        
        if not matches:
            return

        new_records = []
        for match in matches:
            pkt = match.group(0)
            parsed = {
                'sof': '44', 
                'fc': match.group(1), 
                'ac': match.group(2),
                'len': match.group(3), 
                'data': match.group(4), 
                'crc': match.group(5), 
                'eof': '59'
            }
            
            record = {
                'timestamp': timestamp,
                'raw_data': pkt,
                'parsed': parsed
            }
            new_records.append(record)
            
            if direction == "WRITE":
                self.write_data.append(record)
                self.stats['write_count'] += 1
                icon = "[WRITE]"
            else:
                self.notify_data.append(record)
                self.stats['notify_count'] += 1
                icon = "[NOTIFY]"

            import sys
            print(f"\n{icon} [#{self.stats['write_count'] if direction == 'WRITE' else self.stats['notify_count']}] {pkt}")
            print(f"   FC=0x{parsed['fc']}, AC=0x{parsed['ac']}, DATA=0x{parsed['data']}")
            sys.stdout.flush() # 强制刷新终端输出，消除终端卡顿

        if new_records:
            if direction == "WRITE":
                self._append_csv("write_data.csv", new_records)
                self._save_json_fast("write_data.json", self.write_data)
            else:
                self._append_csv("notify_data.csv", new_records)
                self._save_json_fast("notify_data.json", self.notify_data)

    def _append_csv(self, filename: str, records: list):
        filepath = os.path.join(self.data_dir, filename)
        file_exists = os.path.exists(filepath)
        with open(filepath, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['时间', '原始数据', 'FC', 'AC', '数据长度', '数据内容', 'CRC'])
            for r in records:
                p = r.get('parsed', {})
                writer.writerow([
                    r.get('timestamp', ''), r.get('raw_data', ''),
                    p.get('fc', ''), p.get('ac', ''), p.get('len', ''),
                    p.get('data', ''), p.get('crc', '')
                ])

    def _save_json_fast(self, filename: str, data_list: list):
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data_list, f, ensure_ascii=False, indent=2)

    def stop(self):
        self.is_running = False
        if self._process:
            try:
                self._process.terminate()
            except:
                pass

if __name__ == "__main__":
    monitor = WiresharkMonitor()
    monitor.start()