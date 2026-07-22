# parse_bt_data.py
"""解析蓝牙数据包 - 按协议格式"""

import re
from collections import Counter


class BTPacketParser:
    """蓝牙数据包解析器"""

    # 协议定义
    SOF = 0x44  # 'D'
    EOF = 0x59  # 'Y'

    def __init__(self):
        self.packets = []
        self.fc_stats = Counter()
        self.ac_stats = Counter()

    def parse_packet(self, hex_string):
        """解析单个数据包"""
        # 清理字符串
        hex_string = hex_string.strip().upper()

        # 查找完整的帧 (SOF ... EOF)
        pattern = r'44([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2,})([0-9A-F]{2})59'
        match = re.search(pattern, hex_string)

        if match:
            fc = match.group(1)  # 功能码
            ac = match.group(2)  # 地址码
            length = match.group(3)  # 数据长度
            data = match.group(4)  # 数据区域
            crc = match.group(5)  # CRC校验

            # 计算数据长度（字节）
            data_len = int(length, 16)
            actual_data_len = len(data) // 2

            return {
                'raw': hex_string,
                'sof': '44 (D)',
                'fc': fc,
                'ac': ac,
                'length': length,
                'data_len': data_len,
                'data': data,
                'data_bytes': [data[i:i + 2] for i in range(0, len(data), 2)],
                'crc': crc,
                'eof': '59 (Y)',
                'valid': data_len == actual_data_len
            }
        return None

    def parse_log_file(self, log_file):
        """解析日志文件"""
        print(f"📊 解析日志文件: {log_file}")

        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # 查找所有"写入数据成功"后面的数据
        pattern = r'写入数据成功\s+([0-9A-F]+)'
        matches = re.findall(pattern, content, re.IGNORECASE)

        print(f"  找到 {len(matches)} 个数据包")

        valid_packets = []
        for hex_str in matches:
            packet = self.parse_packet(hex_str)
            if packet:
                valid_packets.append(packet)
                self.fc_stats[packet['fc']] += 1
                self.ac_stats[packet['ac']] += 1

        self.packets = valid_packets
        return valid_packets

    def analyze(self):
        """分析数据包"""
        print("\n" + "=" * 60)
        print("蓝牙数据包分析报告")
        print("=" * 60)

        print(f"\n📦 总数据包: {len(self.packets)}")

        if not self.packets:
            print("  没有有效数据包")
            return

        # 功能码统计
        print("\n📊 功能码分布:")
        for fc, count in self.fc_stats.most_common():
            print(f"    FC=0x{fc}: {count} 次")

        # 地址码统计
        print("\n📊 地址码分布:")
        for ac, count in self.ac_stats.most_common():
            print(f"    AC=0x{ac}: {count} 次")

        # 数据内容分析
        print("\n📊 数据值分析:")
        data_values = {}
        for p in self.packets:
            data_hex = p['data']
            data_int = int(data_hex, 16) if data_hex else 0
            if data_hex not in data_values:
                data_values[data_hex] = {
                    'count': 0,
                    'values': []
                }
            data_values[data_hex]['count'] += 1
            data_values[data_hex]['values'].append(data_int)

        # 按出现次数排序
        sorted_data = sorted(data_values.items(), key=lambda x: x[1]['count'], reverse=True)
        print(f"  共 {len(sorted_data)} 种不同的数据值")
        for i, (hex_val, info) in enumerate(sorted_data[:10]):
            print(f"    DATA=0x{hex_val}: {info['count']} 次")
            if info['values']:
                avg = sum(info['values']) / len(info['values'])
                print(f"      平均值: {avg:.0f} (范围: {min(info['values'])}-{max(info['values'])})")

        # 显示样本
        print("\n📋 数据样本 (前5条):")
        for i, p in enumerate(self.packets[:5]):
            print(f"  [{i + 1}] {p['raw']}")
            print(f"      FC=0x{p['fc']}, AC=0x{p['ac']}, DATA=0x{p['data']}")

        return self.packets

    def export_to_csv(self, output_file="bt_data.csv"):
        """导出到CSV"""
        import csv

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['序号', '原始数据', 'FC', 'AC', '数据长度', '数据(HEX)', 'CRC', '有效'])

            for i, p in enumerate(self.packets):
                writer.writerow([
                    i + 1,
                    p['raw'],
                    p['fc'],
                    p['ac'],
                    p['data_len'],
                    p['data'],
                    p['crc'],
                    '✅' if p['valid'] else '❌'
                ])

        print(f"\n📁 数据已导出到: {output_file}")


# ========== 主程序 ==========
if __name__ == "__main__":
    import os

    parser = BTPacketParser()

    # 查找最新的日志文件
    log_dir = "cobalt_bt_logs/"
    if os.path.exists(log_dir):
        files = [f for f in os.listdir(log_dir) if f.endswith('.log') and '_data' in f]
        if files:
            files.sort(reverse=True)
            log_file = os.path.join(log_dir, files[0])
            parser.parse_log_file(log_file)
            parser.analyze()
            parser.export_to_csv()
        else:
            print("⚠️ 未找到数据日志文件")
    else:
        print("⚠️ 日志目录不存在")