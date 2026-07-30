import os
import csv
import time

class BLEVerifier:
    """蓝牙通信协议验证工具类"""

    def __init__(self, csv_path=None):
        if csv_path is None:
            # 默认指向项目根目录下的 bt_data/write_data.csv
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.csv_path = os.path.join(project_root, "bt_data", "write_data.csv")
        else:
            self.csv_path = csv_path
            
    def get_all_packets(self):
        """获取当前 CSV 文件里的所有数据包列表"""
        packets = []
        if not os.path.exists(self.csv_path):
            return packets

        try:
            with open(self.csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader, None)  # 跳过表头
                for row in reader:
                    if len(row) >= 2:
                        raw_data = row[1].strip()
                        packets.append(raw_data)
        except Exception:
            pass
        return packets

    def wait_for_packet(self, func_code_hex, addr_code_hex, data_hex=None, timeout=3.0, base_packet_count=0):
        """
        等待并验证是否发送了符合要求的蓝牙数据包。
        :param func_code_hex: 功能码，如 "20", "10", "40"
        :param addr_code_hex: 地址码，如 "01", "06"
        :param data_hex: 期望的数据区十六进制字符串，如 "03E8", "FF"。如果不指定，则只匹配功能码和地址码。
        :param timeout: 超时时间 (秒)
        :param base_packet_count: 操作前的基础数据包数量，只检查新增的数据包
        :return: (True/False, 捕获到的原始数据包)
        """
        start_time = time.time()
        func_code_hex = func_code_hex.upper().replace("0X", "")
        addr_code_hex = addr_code_hex.upper().replace("0X", "")
        if data_hex:
            data_hex = data_hex.upper().replace("0X", "")

        while time.time() - start_time < timeout:
            current_packets = self.get_all_packets()
            if len(current_packets) > base_packet_count:
                # 只遍历新增的数据包
                new_packets = current_packets[base_packet_count:]
                for packet in reversed(new_packets):  # 从最新的往回找
                    # 数据包格式: 44 [FC] [AC] [LEN] [DATA] [CRC] 59
                    # FC 起始索引 = 2, AC 起始索引 = 4, LEN = 6, DATA = 8
                    if packet.startswith("44") and packet.endswith("59") and len(packet) >= 12:
                        pkt_fc = packet[2:4]
                        pkt_ac = packet[4:6]
                        pkt_len_hex = packet[6:8]
                        pkt_len = int(pkt_len_hex, 16)
                        
                        # 提取实际的 DATA 区域
                        pkt_data = packet[8:8 + (pkt_len * 2)]
                        
                        if pkt_fc == func_code_hex and pkt_ac == addr_code_hex:
                            # 如果不需要匹配 data，或者 data 完全匹配
                            if not data_hex or pkt_data == data_hex:
                                return True, packet
            time.sleep(0.1)
        return False, None

    def get_latest_packet_data(self, func_code_hex, addr_code_hex):
        """
        从最新的数据包往回找，获取指定功能码和地址码的最新一条数据的 DATA 部分。
        这用于不主动发包的情况下，读取设备当前状态。
        """
        func_code_hex = func_code_hex.upper().replace("0X", "")
        addr_code_hex = addr_code_hex.upper().replace("0X", "")
        
        packets = self.get_all_packets()
        for packet in reversed(packets):
            if packet.startswith("44") and packet.endswith("59") and len(packet) >= 12:
                pkt_fc = packet[2:4]
                pkt_ac = packet[4:6]
                if pkt_fc == func_code_hex and pkt_ac == addr_code_hex:
                    pkt_len = int(packet[6:8], 16)
                    pkt_data = packet[8:8 + (pkt_len * 2)]
                    return pkt_data
        return None

    @staticmethod
    def calculate_db_hex(db_value):
        """
        将 dB 值转换为协议格式的十六进制 (2 Bytes)。
        公式: dB = CtrlVal / 10.0 - 100.0 => CtrlVal = (dB + 100) * 10
        :param db_value: 浮点数或字符串，如 -80.0 或 "-80.0dB"
        :return: 4位的大写十六进制字符串，如 "00C8"
        """
        if isinstance(db_value, str):
            db_value = float(db_value.replace("dB", "").strip())
            
        ctrl_val = int(round((db_value + 100.0) * 10))
        # 限制范围
        if ctrl_val < 0:
            ctrl_val = 0
            
        return f"{ctrl_val:04X}"
        
    @staticmethod
    def calculate_delay_hex(delay_m):
        """
        将 Delay 距离(m) 转换为十六进制 (2 Bytes)。
        公式: Delay = Val / 10.0 => Val = Delay * 10
        :param delay_m: 浮点数，如 5.5
        :return: 4位十六进制
        """
        if isinstance(delay_m, str):
            # 取出 "5.5m/..." 中的 5.5
            delay_str = delay_m.split("m")[0].strip()
            delay_m = float(delay_str)
            
        val = int(round(delay_m * 10))
        return f"{val:04X}"
