# bt_write_parser.py
"""蓝牙写入数据解析器 - 按照协议格式解析"""

import json
import csv
import os
import re
from collections import Counter
from datetime import datetime


class BTWriteParser:
    """蓝牙写入数据解析器"""

    def __init__(self, data_dir="data/"):
        self.data_dir = data_dir

    def parse_packet(self, data: str) -> dict:
        """
        解析单个数据包

        协议格式:
        SOF(44) | FC(1) | AC(1) | LEN(1) | DATA(1-255) | CRC8(1) | EOF(59)
        """
        data = data.strip().upper()

        # 查找完整数据包: 44...59
        pattern = r'44([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2})([0-9A-F]{2,})([0-9A-F]{2})59'
        match = re.search(pattern, data)

        if match:
            fc = match.group(1)  # 功能码
            ac = match.group(2)  # 地址码
            length = match.group(3)  # 数据长度（十六进制）
            data_area = match.group(4)  # 数据区域
            crc = match.group(5)  # CRC校验

            data_len = int(length, 16)  # 数据长度（十进制）
            expected_data_len = data_len * 2  # 十六进制字符数

            return {
                'raw': data,
                'sof': '44',
                'sof_meaning': 'D',
                'fc': int(fc, 16),
                'fc_hex': fc,
                'ac': int(ac, 16),
                'ac_hex': ac,
                'len': int(length, 16),
                'len_hex': length,
                'data_hex': data_area,
                'data_int': int(data_area, 16) if data_area else 0,
                'data_bytes': [data_area[i:i + 2] for i in range(0, len(data_area), 2)],
                'crc': int(crc, 16),
                'crc_hex': crc,
                'eof': '59',
                'eof_meaning': 'Y',
                'valid': len(data_area) == expected_data_len,
                'length_match': len(data_area) == expected_data_len
            }

        return {'valid': False, 'raw': data}

    def parse_write_data(self, data_list):
        """批量解析写入数据"""
        results = []
        for data in data_list:
            if isinstance(data, dict):
                # 如果是字典，提取raw_data
                raw = data.get('raw_data', '')
                if raw:
                    parsed = self.parse_packet(raw)
                    parsed['timestamp'] = data.get('timestamp', '')
                    results.append(parsed)
            elif isinstance(data, str):
                parsed = self.parse_packet(data)
                results.append(parsed)

        return results

    def load_data_from_json(self):
        """从JSON加载写入数据"""
        json_file = os.path.join(self.data_dir, "write_data.json")
        if os.path.exists(json_file):
            with open(json_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def load_data_from_csv(self, csv_file):
        """从CSV加载写入数据"""
        data_list = []
        if os.path.exists(csv_file):
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                header = next(reader)  # 跳过标题
                for row in reader:
                    if len(row) >= 2:
                        data_list.append({
                            'timestamp': row[0],
                            'raw_data': row[1]
                        })
        return data_list

    def analyze(self, data_list=None):
        """分析数据"""
        if data_list is None:
            data_list = self.load_data_from_json()

        if not data_list:
            print("⚠️ 没有数据")
            return

        print("=" * 60)
        print("📊 蓝牙写入数据分析报告")
        print("=" * 60)
        print(f"总数据包: {len(data_list)}")

        # 解析所有数据
        parsed_data = self.parse_write_data(data_list)
        valid_packets = [p for p in parsed_data if p.get('valid', False)]
        invalid_packets = [p for p in parsed_data if not p.get('valid', False)]

        print(f"有效数据包: {len(valid_packets)}")
        print(f"无效数据包: {len(invalid_packets)}")

        if not valid_packets:
            print("⚠️ 没有有效数据包")
            return

        # 统计功能码分布
        fc_counter = Counter()
        ac_counter = Counter()
        len_counter = Counter()
        data_values = []

        for p in valid_packets:
            fc_counter[p['fc_hex']] += 1
            ac_counter[p['ac_hex']] += 1
            len_counter[p['len_hex']] += 1
            data_values.append(p['data_int'])

        print("\n📊 功能码分布:")
        for fc, count in fc_counter.most_common():
            print(f"  FC=0x{fc}: {count} 次")

        print("\n📊 地址码分布:")
        for ac, count in ac_counter.most_common():
            print(f"  AC=0x{ac}: {count} 次")

        print("\n📊 数据长度分布:")
        for length, count in len_counter.most_common():
            print(f"  LEN=0x{length}: {count} 次")

        if data_values:
            print(f"\n📊 数据值范围: 0x{min(data_values):04X} ~ 0x{max(data_values):04X}")
            print(f"  十进制范围: {min(data_values)} ~ {max(data_values)}")

        # 显示样本
        print("\n📋 数据样本 (前10条):")
        for i, p in enumerate(valid_packets[:10]):
            print(f"  [{i + 1}] {p['raw']}")
            print(f"      FC=0x{p['fc_hex']}, AC=0x{p['ac_hex']}, LEN=0x{p['len_hex']}, DATA=0x{p['data_hex']}")
            print(f"      数据长度: {p['len']} 字节, CRC=0x{p['crc_hex']}")

        return {
            'total': len(data_list),
            'valid': len(valid_packets),
            'invalid': len(invalid_packets),
            'fc_stats': dict(fc_counter),
            'ac_stats': dict(ac_counter)
        }

    def export_to_csv(self, data_list=None, output_file=None):
        """导出到CSV"""
        if data_list is None:
            data_list = self.load_data_from_json()

        if not data_list:
            print("⚠️ 没有数据")
            return

        if output_file is None:
            output_file = os.path.join(self.data_dir, "parsed_write_data.csv")

        parsed_data = self.parse_write_data(data_list)

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                '时间', '原始数据', 'SOF', 'FC', 'AC', 'LEN', '数据长度(字节)',
                '数据区域(HEX)', '数据区域(INT)', 'CRC', 'EOF', '有效'
            ])

            for p in parsed_data:
                if p.get('valid', False):
                    writer.writerow([
                        p.get('timestamp', ''),
                        p['raw'],
                        f"{p['sof']}({p['sof_meaning']})",
                        f"0x{p['fc_hex']}",
                        f"0x{p['ac_hex']}",
                        f"0x{p['len_hex']}",
                        p['len'],
                        p['data_hex'],
                        p['data_int'],
                        f"0x{p['crc_hex']}",
                        f"{p['eof']}({p['eof_meaning']})",
                        '✅'
                    ])
                else:
                    writer.writerow([
                        p.get('timestamp', ''),
                        p.get('raw', ''),
                        '', '', '', '', '', '', '', '', '', '❌'
                    ])

        print(f"✅ 已导出到: {output_file}")


def main():
    parser = BTWriteParser()

    print("=" * 60)
    print("🔵 蓝牙写入数据解析器")
    print("=" * 60)

    # 1. 从JSON加载数据
    data_list = parser.load_data_from_json()

    if not data_list:
        print("⚠️ 没有找到数据文件")
        print("请先运行 bt_data_monitor.py 抓取数据")
        return

    # 2. 分析数据
    parser.analyze(data_list)

    # 3. 导出到CSV
    parser.export_to_csv(data_list)

    # 4. 如果有数据，显示数据包列表
    parsed = parser.parse_write_data(data_list)
    valid = [p for p in parsed if p.get('valid', False)]

    print("\n" + "=" * 60)
    print("📋 数据包详情")
    print("=" * 60)
    for i, p in enumerate(valid):
        print(f"\n[{i + 1}] {p['raw']}")
        print(f"    SOF: {p['sof']} ({p['sof_meaning']})")
        print(f"    FC:  0x{p['fc_hex']}")
        print(f"    AC:  0x{p['ac_hex']}")
        print(f"    LEN: 0x{p['len_hex']} ({p['len']} bytes)")
        print(f"    DATA: 0x{p['data_hex']} (INT: {p['data_int']})")
        print(f"    CRC: 0x{p['crc_hex']}")
        print(f"    EOF: {p['eof']} ({p['eof_meaning']})")
        print(f"    有效: {'✅' if p['valid'] else '❌'}")


if __name__ == "__main__":
    main()