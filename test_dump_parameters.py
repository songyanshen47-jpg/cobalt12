import pytest
import time
import json
from appium.webdriver.common.appiumby import AppiumBy

from pages.channel_figure_page import ChannelFirstPage
from pages.master_page import MasterPage
from pages.ducking_page import DuckingPage
from pages.setting_page import SettingPage
from utils.ble_verifier import BLEVerifier

class TestDumpParameters:

    @pytest.fixture(autouse=True)
    def setup_class(self, driver):
        self.driver = driver
        self.ble = BLEVerifier()
        self.dump_data = {}

    def get_switch_status_from_packet(self, fc, ac, default_val="Unknown"):
        """通过分析最新抓包数据，判断开关状态"""
        data = self.ble.get_latest_packet_data(fc, ac)
        if data:
            if data == "FF" or data == "01": return "ON"
            if data == "00": return "OFF"
            return f"Unknown({data})"
        return default_val

    def get_mode_from_packet(self, fc, ac, mapping, default_val="Unknown"):
        """根据 mapping 字典解析数据包代表的模式"""
        data = self.ble.get_latest_packet_data(fc, ac)
        if data:
            # data 比如 "00", "01" 等，先转为 int 再去 mapping 里找
            try:
                val = int(data, 16)
                return mapping.get(val, f"Unknown({data})")
            except:
                return f"Unknown({data})"
        return default_val

    def read_eq_point(self, ch_page, point_name, fc):
        """读取指定 EQ 点的参数，并根据点不同，限制读取的内容"""
        point_data = {}
        
        # 各个点的开关对应的 AC 码
        ac_map = {
            "LC": "08",
            "1": "0B",
            "2": "0F",
            "3": "13",
            "4": "16"
        }
        
        # 点击切换到该点
        try:
            if point_name == "LC": ch_page.click_eq_point_lc_select()
            elif point_name == "1": ch_page.click_eq_point_1_select()
            elif point_name == "2": ch_page.click_eq_point_2_select()
            elif point_name == "3": ch_page.click_eq_point_3_select()
            elif point_name == "4": ch_page.click_eq_point_4_select()
            time.sleep(1) # 等待参数刷新
        except Exception:
            return None
        
        # 统一从抓包读取该点的开关状态
        ac = ac_map.get(point_name)
        if ac:
            point_data["Switch"] = self.get_switch_status_from_packet(fc, ac)
        
        # 无论哪个点，都有频率 (Hz)
        if ch_page.is_hz_visible():
            point_data["Hz"] = ch_page.get_hz_value()
            
        # 点 1, 2, 3, 4 有 Gain
        if point_name in ["1", "2", "3", "4"]:
            if ch_page.is_gain_visible():
                point_data["Gain"] = ch_page.get_gain_value()
                
        # 点 2, 3 有 Q 值
        if point_name in ["2", "3"]:
            if ch_page.is_q_visible():
                point_data["Q"] = ch_page.get_q_factor_value()
            
        return point_data

    def test_dump_all_parameters(self):
        print("\n" + "="*60 + "\n📸 开始全量参数转储扫描\n" + "="*60)
        
        ch_page = ChannelFirstPage(self.driver)
        # 确保在 Channel 页面
        ch_page.click_navbar_channel()
        time.sleep(1)
        
        # === 1. 遍历 Channel 页 ===
        for ch in ["CH1", "CH2", "BT"]:
            print(f"\n👉 正在扫描 {ch}...")
            self.dump_data[ch] = {}
            
            if ch == "CH1":
                ch_page.click_ch1()
                fc = "20"
            elif ch == "CH2":
                ch_page.click_ch2()
                fc = "21"
            elif ch == "BT":
                ch_page.click_bt()
                fc = None
            time.sleep(1)
            
            # 通用通道参数
            self.dump_data[ch]["Volume"] = ch_page.get_channel_volume_value()
            
            # 如果是 BT，按照要求只找 Volume, Treble, Bass
            if ch == "BT":
                # 滑动以确保能看到底部参数
                for _ in range(2): ch_page.swipe_up(duration=300)
                time.sleep(1)
                
                if ch_page.is_treble_visible(): self.dump_data[ch]["Treble"] = ch_page.get_treble_value()
                if ch_page.is_bass_visible(): self.dump_data[ch]["Bass"] = ch_page.get_bass_value()
                
                # 恢复顶部
                for _ in range(2): ch_page.swipe_down(duration=300)
                continue
            
            # 下面是 CH1 / CH2 的逻辑
            # EQ 总开关状态
            self.dump_data[ch]["EQ Switch"] = self.get_switch_status_from_packet(fc, "03")
                
            # EQ 模式 (Custom/Vocal/Line)
            preset_map = {0: "Custom", 1: "Line", 2: "Vocal"}
            self.dump_data[ch]["EQ Mode"] = self.get_mode_from_packet(fc, "04", preset_map)

            # 遍历各 EQ 点
            points = ["LC", "1", "2", "3", "4"]
            for pt in points:
                pt_data = self.read_eq_point(ch_page, pt, fc)
                if pt_data:
                    self.dump_data[ch][f"Point_{pt}"] = pt_data
                
            # 读取底部的 Treble 和 Bass (需要下滑)
            if ch_page.is_treble_visible():
                self.dump_data[ch]["Treble"] = ch_page.get_treble_value()
            if ch_page.is_bass_visible():
                self.dump_data[ch]["Bass"] = ch_page.get_bass_value()
            
            # 滚回顶部，防止下一个通道受影响
            for _ in range(2):
                ch_page.swipe_down(duration=300)

        # === 2. 遍历 Master 页 ===
        print("\n👉 正在扫描 Master...")
        ch_page.click_navbar_channel() # 点击底部导航重置
        time.sleep(1)
        master_page = MasterPage(self.driver)
        master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master"))
        time.sleep(1)
        
        # Mode 和 Location 根据抓包读取
        mode_map = {0: "Normal", 1: "Live", 2: "Club", 3: "Speech"}
        location_map = {0: "Pole", 1: "Monitor", 2: "Bracket"}

        self.dump_data["Master"] = {
            "Volume": master_page.get_volume_value(),
            "Mute": self.get_switch_status_from_packet("40", "04"), # Mute / Unmute
            "Mode": self.get_mode_from_packet("40", "02", mode_map),
            "Location": self.get_mode_from_packet("40", "06", location_map),
            "Delay": master_page.get_delay_value(),
            "HPF": master_page.get_hpf_value()
        }
        
        # 将 Mute 中 00 映射为 UNMUTE
        mute_val = self.dump_data["Master"]["Mute"]
        if mute_val == "OFF": 
            self.dump_data["Master"]["Mute"] = "UNMUTE"
        elif mute_val == "ON":
            self.dump_data["Master"]["Mute"] = "MUTE"
        
        # === 3. 遍历 Ducking 页 ===
        print("\n👉 正在扫描 Ducking...")
        master_page.click_ducking_entrance()
        time.sleep(1)
        ducking_page = DuckingPage(self.driver)
        
        source_map = {0: "CH1", 1: "CH2", 2: "CH1+CH2"}
        
        self.dump_data["Ducking"] = {
            "Switch": self.get_switch_status_from_packet("40", "07"),
            "Source": self.get_mode_from_packet("40", "08", source_map),
            "Threshold": ducking_page.get_threshold_value(),
            "Range": ducking_page.get_range_value(),
            "Release": ducking_page.get_release_value()
        }
        
        ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back"))
        time.sleep(1)
        
        # === 4. 遍历 Setting 页 ===
        print("\n👉 正在扫描 Setting...")
        master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_setting"))
        time.sleep(1)
        setting_page = SettingPage(self.driver)
        
        # Setting 页的 UI 属性判定保留一部分，Auto Dim 改用抓包
        auto_dim_map = {0: "ON", 1: "OFF"} # 0x00: Enable, 0x01: Disable
        auto_dim_status = self.get_mode_from_packet("10", "06", auto_dim_map)
        
        front_led = "Unknown"
        try:
            if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_on").get_attribute("selected") == "true": front_led = "On"
            elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_off").get_attribute("selected") == "true": front_led = "Off"
            elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_limit").get_attribute("selected") == "true": front_led = "Limit"
        except: pass
        
        output_mode = "Unknown"
        try:
            if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_output_mixout").get_attribute("selected") == "true": output_mode = "Mixout"
            elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_output_linkOut").get_attribute("selected") == "true": output_mode = "Linkout"
        except: pass

        self.dump_data["Setting"] = {
            "Auto Dim": auto_dim_status,
            "Front LED": front_led,
            "Output Mode": output_mode
        }
        
        # === 最终输出 ===
        print("\n" + "="*60 + "\n✅ 扫描完成！参数转储结果如下：\n" + "="*60)
        formatted_json = json.dumps(self.dump_data, indent=4, ensure_ascii=False)
        print(formatted_json)
        
        # 写入文件
        with open("parameter_dump_result.json", "w", encoding="utf-8") as f:
            f.write(formatted_json)
        print("\n💾 结果已保存至 parameter_dump_result.json")
