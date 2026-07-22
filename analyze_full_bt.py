# analyze_full_bt.py
"""完整蓝牙数据分析 - 写入 + 读取"""

import re
import os
from collections import Counter
import csv


class FullBTParser:
    """完整蓝牙数据解析"""

    def __init__(self):
        self.write_packets = []
        self.read_packets = []
        self.notify_packets = []

    def parse_log_file(self, log_file):
        """解析日志文件"""
        print(f"📊 解析日志文件: {log_file}")

        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # 1. 解析写入数据 (App → 设备)
        write_pattern = r'写入数据成功\s+([0-9A-F]+)'
        write_matches = re.findall(write_pattern, content, re.IGNORECASE)

        # 2. 解析读取数据 (设备 → App)
        read_pattern = r'读取数据[:：]\s*([0-9A-F]+)'
        read_matches = re.findall(read_pattern, content, re.IGNORECASE)

        # 3. 解析通知数据 (设备主动推送)
        notify_pattern = r'onCharacteristicChanged.*?value[:：]\s*([0-9A-F]+)'
        notify_matches = re.findall(notify_pattern, content, re.IGNORECASE)

        # 4. 解析GATT读取
        gatt_read_pattern = r'readCharacteristic.*?uuid:\s*([0-9a-f-]+)'
        gatt_read_matches = re.findall(gatt_read_pattern, content, re.IGNORECASE)

        print(f"\n📊 统计结果:")
        print(f"  ✍️ 写入数据: {len(write_matches)} 条")
        print(f"  📖 读取数据: {len(read_matches)} 条")
        print(f"  📡 通知数据: {len(notify_matches)} 条")
        print(f"  🔍 GATT读取: {len(gatt_read_matches)} 次")

        # 解析写入包
        for hex_str in write_matches:
            packet = self._parse_packet(hex_str)
            if packet:
                packet['type'] = 'WRITE'
                self.write_packets.append(packet)

        # 解析读取包
        for hex_str in read_matches:
            packet = self._parse_packet(hex_str)
            if packet:
                packet['type'] = 'READ'
                self.read_packets.append(packet)

        # 解析通知包
        for hex_str in notify_matches:
            packet = self._parse_packet(hex_str)
            if packet:
                packet['type'] = 'NOTIFY'
                self.notify_packets.append(packet)

        return {
            'write': self.write_packets,
            'read': self.read_packets,
            'notify': self.notify_packets
        }

    def _parse_packet(self, hex_string):
        """解析单个数据包"""
        hex_string = hex_string.strip().upper()

        # 格式: 44 FC AC LEN DATA CRC 59
        pattern = r'44([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2,})([0-9A-F]{2})59'
        match = re.search(pattern, hex_string)

        if match:
            fc = match.group(1)
            ac = match.group(2)
            length = match.group(3)
            data = match.group(4)
            crc = match.group(5)

            return {
                'raw': hex_string,
                'sof': '44',
                'fc': fc,
                'ac': ac,
                'len': length,
                'data': data,
                'crc': crc,
                'eof': '59'
            }
        return None

    def analyze(self):
        """分析数据"""
        print("\n" + "=" * 70)
        print("蓝牙数据包分析报告 (写入 + 读取)")
        print("=" * 70)

        # 写入分析
        print(f"\n✍️ 写入数据包: {len(self.write_packets)} 条")
        if self.write_packets:
            fc_stats = Counter([p['fc'] for p in self.write_packets])
            ac_stats = Counter([p['ac'] for p in self.write_packets])

            print("  功能码分布:")
            for fc, count in fc_stats.most_common(5):
                print(f"    FC=0x{fc}: {count} 次")

            print("  数据样本:")
            for p in self.write_packets[:5]:
                print(f"    {p['raw']} (FC=0x{p['fc']}, DATA=0x{p['data']})")

        # 读取分析
        print(f"\n📖 读取数据包: {len(self.read_packets)} 条")
        if self.read_packets:
            for p in self.read_packets[:5]:
                print(f"    {p['raw']} (FC=0x{p['fc']}, DATA=0x{p['data']})")

        # 通知分析
        print(f"\n📡 通知数据包: {len(self.notify_packets)} 条")
        if self.notify_packets:
            for p in self.notify_packets[:5]:
                print(f"    {p['raw']} (FC=0x{p['fc']}, DATA=0x{p['data']})")

        return {
            'write_count': len(self.write_packets),
            'read_count': len(self.read_packets),
            'notify_count': len(self.notify_packets)
        }

    def export_csv(self, output_file="bt_full_data.csv"):
        """导出CSV"""
        all_packets = []
        for p in self.write_packets:
            p_copy = p.copy()
            p_copy['direction'] = 'WRITE'
            all_packets.append(p_copy)

        for p in self.read_packets:
            p_copy = p.copy()
            p_copy['direction'] = 'READ'
            all_packets.append(p_copy)

        for p in self.notify_packets:
            p_copy = p.copy()
            p_copy['direction'] = 'NOTIFY'
            all_packets.append(p_copy)

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['方向', '原始数据', 'FC', 'AC', '数据长度', '数据(HEX)', 'CRC'])

            for p in all_packets:
                writer.writerow([
                    p['direction'],
                    p['raw'],
                    p['fc'],
                    p['ac'],
                    p['len'],
                    p['data'],
                    p['crc']
                ])

        print(f"\n📁 数据已导出到: {output_file}")


# ========== 主程序 ==========
if __name__ == "__main__":
    parser = FullBTParser()

    # 查找最新的日志文件
    log_dir = "bt_full_logs/"
    if os.path.exists(log_dir):
        files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
        if files:
            files.sort(reverse=True)
            log_file = os.path.join(log_dir, files[0])
            parser.parse_log_file(log_file)
            parser.analyze()
            parser.export_csv()
        else:
            print("⚠️ 未找到日志文件")
    else:
        print("⚠️ 日志目录不存在")