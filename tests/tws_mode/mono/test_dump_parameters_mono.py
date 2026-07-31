import pytest
import time
import json
from appium.webdriver.common.appiumby import AppiumBy

from pages.channel_first_page import ChannelFirstPage
from pages.master_page import MasterPage
from pages.ducking_page import DuckingPage
from pages.setting_page import SettingPage
from conftest import enter_edit_page

class TestDumpMonoParameters:
    
    @pytest.fixture(autouse=True)
    def setup(self, driver):
        self.driver = driver
        enter_edit_page(driver)
        self.dump_data = {"Primary": {}, "Secondary": {}}
        
    def read_eq_point(self, ch_page, point_name):
        point_data = {}
        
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
        
        # 判断 Switch 状态（从 UI 的按钮选中状态读取）
        try:
            btn = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_point_switcher")
            point_data["Switch"] = "ON" if btn.get_attribute("checked") == "true" or btn.text == "On" else "OFF"
        except:
            point_data["Switch"] = "Unknown"
        
        if ch_page.is_hz_visible():
            point_data["Hz"] = ch_page.get_hz_value()
            
        if point_name in ["1", "2", "3", "4"]:
            if ch_page.is_gain_visible():
                point_data["Gain"] = ch_page.get_gain_value()
                
        if point_name in ["2", "3"]:
            if ch_page.is_q_visible():
                point_data["Q"] = ch_page.get_q_factor_value()
            
        return point_data

    def test_dump_mono_tws_parameters(self):
        print("\n" + "="*60 + "\n📸 开始全量参数转储扫描 (Mono TWS)\n" + "="*60)
        
        ch_page = ChannelFirstPage(self.driver)
        master_page = MasterPage(self.driver)
        
        for tws_target in ["Primary", "Secondary"]:
            print(f"\n👉 正在扫描 {tws_target} 控制域...")
            
            # === 1. Channel ===
            ch_page.click_navbar_channel()
            time.sleep(1)
            if tws_target == "Primary": ch_page.click_tws_primary()
            else: ch_page.click_tws_secondary()
            time.sleep(1)
            
            channels = ["CH1", "CH2", "BT"] if tws_target == "Primary" else ["CH1", "CH2"]
            for ch in channels:
                print(f"   扫描 {ch}...")
                self.dump_data[tws_target][ch] = {}
                
                if ch == "CH1": ch_page.click_ch1()
                elif ch == "CH2": ch_page.click_ch2()
                elif ch == "BT": ch_page.click_bt()
                time.sleep(1)
                
                self.dump_data[tws_target][ch]["Volume"] = ch_page.get_channel_volume_value()
                
                if ch == "BT":
                    for _ in range(2): ch_page.swipe_up(duration=300)
                    time.sleep(1)
                    if ch_page.is_treble_visible(): self.dump_data[tws_target][ch]["Treble"] = ch_page.get_treble_value()
                    if ch_page.is_bass_visible(): self.dump_data[tws_target][ch]["Bass"] = ch_page.get_bass_value()
                    for _ in range(2): ch_page.swipe_down(duration=300)
                    continue
                
                # UI EQ Switch
                try:
                    btn_eq = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/switch_eq")
                    self.dump_data[tws_target][ch]["EQ Switch"] = "ON" if btn_eq.get_attribute("checked") == "true" else "OFF"
                except:
                    try:
                        btn_eq = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_switcher")
                        self.dump_data[tws_target][ch]["EQ Switch"] = "ON" if btn_eq.text == "On" else "OFF"
                    except:
                        self.dump_data[tws_target][ch]["EQ Switch"] = "Unknown"
                    
                # UI EQ Mode
                eq_mode = "Unknown"
                try:
                    if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_custom").get_attribute("selected") == "true": eq_mode = "Custom"
                    elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_line").get_attribute("selected") == "true": eq_mode = "Line"
                    elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_vocal").get_attribute("selected") == "true": eq_mode = "Vocal"
                except: pass
                self.dump_data[tws_target][ch]["EQ Mode"] = eq_mode

                points = ["LC", "1", "2", "3", "4"]
                for pt in points:
                    pt_data = self.read_eq_point(ch_page, pt)
                    if pt_data:
                        self.dump_data[tws_target][ch][f"Point_{pt}"] = pt_data
                    
                if ch_page.is_treble_visible(): self.dump_data[tws_target][ch]["Treble"] = ch_page.get_treble_value()
                if ch_page.is_bass_visible(): self.dump_data[tws_target][ch]["Bass"] = ch_page.get_bass_value()
                
                for _ in range(2): ch_page.swipe_down(duration=300)

            # === 2. Master ===
            print("   扫描 Master...")
            ch_page.click_navbar_channel() 
            time.sleep(1)
            master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master"))
            time.sleep(1)
            if tws_target == "Primary": master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_primary"))
            else: master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_secondary"))
            time.sleep(1)
            
            master = {}
            master["Volume"] = master_page.get_volume_value()
            
            mute_val = "Unknown"
            try:
                mute_btn = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_volume_mute")
                # UI 上 MUTE 处于激活状态时为静音
                mute_val = "MUTE" if mute_btn.get_attribute("selected") == "true" else "UNMUTE"
            except: pass
            master["Mute"] = mute_val
            
            m_mode = "Unknown"
            try:
                if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_normal_mode").get_attribute("selected") == "true": m_mode = "Normal"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_live_mode").get_attribute("selected") == "true": m_mode = "Live"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_club_mode").get_attribute("selected") == "true": m_mode = "Club"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_speech_mode").get_attribute("selected") == "true": m_mode = "Speech"
            except: pass
            master["Mode"] = m_mode
            
            m_loc = "Unknown"
            try:
                if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_location_pole").get_attribute("selected") == "true": m_loc = "Pole"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_location_monitor").get_attribute("selected") == "true": m_loc = "Monitor"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_location_bracket").get_attribute("selected") == "true": m_loc = "Bracket"
            except: pass
            master["Location"] = m_loc
            
            master["Delay"] = master_page.get_delay_value()
            master["HPF"] = master_page.get_hpf_value()
            self.dump_data[tws_target]["Master"] = master
            
            # === 3. Ducking ===
            print("   扫描 Ducking...")
            master_page.click_ducking_entrance()
            time.sleep(1)
            ducking_page = DuckingPage(self.driver)
            
            ducking = {}
            try:
                switch_btn = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_switch")
                ducking["Switch"] = "ON" if switch_btn.get_attribute("checked") == "true" else "OFF"
            except: ducking["Switch"] = "Unknown"
            
            d_src = "Unknown"
            try:
                if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1").get_attribute("selected") == "true": d_src = "CH1"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch2").get_attribute("selected") == "true": d_src = "CH2"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1_2").get_attribute("selected") == "true": d_src = "CH1+CH2"
            except: pass
            ducking["Source"] = d_src
            
            ducking["Threshold"] = ducking_page.get_threshold_value()
            ducking["Range"] = ducking_page.get_range_value()
            ducking["Release"] = ducking_page.get_release_value()
            
            self.dump_data[tws_target]["Ducking"] = ducking
            
            ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back"))
            time.sleep(1)
            
            # === 4. Setting ===
            print("   扫描 Setting...")
            master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_setting"))
            time.sleep(1)
            if tws_target == "Primary": master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_primary"))
            else: master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_secondary"))
            time.sleep(1)
            
            setting = {}
            try:
                dim_btn = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_auto_dim")
                # 假设开关打开代表 ON
                setting["Auto Dim"] = "ON" if dim_btn.get_attribute("checked") == "true" else "OFF"
            except: setting["Auto Dim"] = "Unknown"
            
            front_led = "Unknown"
            try:
                if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_on").get_attribute("selected") == "true": front_led = "On"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_off").get_attribute("selected") == "true": front_led = "Off"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_limit").get_attribute("selected") == "true": front_led = "Limit"
            except: pass
            setting["Front LED"] = front_led
            
            output_mode = "Unknown"
            try:
                if self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_output_mixout").get_attribute("selected") == "true": output_mode = "Mixout"
                elif self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_output_linkOut").get_attribute("selected") == "true": output_mode = "Linkout"
            except: pass
            setting["Output Mode"] = output_mode
            
            self.dump_data[tws_target]["Setting"] = setting

        # === 最终输出 ===
        print("\n" + "="*60 + "\n✅ 扫描完成！参数转储结果如下：\n" + "="*60)
        formatted_json = json.dumps(self.dump_data, indent=4, ensure_ascii=False)
        print(formatted_json)
        
        with open("parameter_dump_result.json", "w", encoding="utf-8") as f:
            f.write(formatted_json)
        print("\n💾 结果已保存至 parameter_dump_result.json")
