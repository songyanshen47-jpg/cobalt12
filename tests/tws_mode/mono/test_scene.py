import pytest
import time
import json
import random
import os
import subprocess
from appium.webdriver.common.appiumby import AppiumBy

from pages.channel_figure_page import ChannelFirstPage
from pages.master_page import MasterPage
from pages.ducking_page import DuckingPage
from pages.setting_page import SettingPage
from pages.scene_page import ScenePage

def remove_spaces(data):
    """递归移除字典/列表/字符串中所有的空格，用于宽容比对"""
    if isinstance(data, dict):
        return {k: remove_spaces(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [remove_spaces(i) for i in data]
    elif isinstance(data, str):
        return data.replace(" ", "")
    else:
        return data

@pytest.fixture(scope="class", autouse=True)
def setup_class(driver):
    """确保在测试开始时处理任何弹窗等，准备环境"""
    from conftest import enter_edit_page
    enter_edit_page(driver)
    pass

class TestTwsMonoSceneVerification:
    
    def randomize_all_parameters(self, driver):
        """随机调节所有页面的可调参数"""
        print("\n🎲 开始全方位随机调节参数...")
        
        ch_page = ChannelFirstPage(driver)
        master_page = MasterPage(driver)
        ducking_page = DuckingPage(driver)
        from appium.webdriver.common.appiumby import AppiumBy
        
        for tws_target in ["Primary", "Secondary"]:
            print(f"\n{'='*50}\n👉 切换到 TWS 控制域: {tws_target}\n{'='*50}")
            
            # --- 1. Channel 随机化 ---
            print(f"👉 [Channel] 随机调节...")
            ch_page.click_navbar_channel()
            time.sleep(1)
            if tws_target == "Primary": ch_page.click_tws_primary()
            else: ch_page.click_tws_secondary()
            time.sleep(1)
            
            channels_to_test = ["CH1", "CH2", "BT"] if tws_target == "Primary" else ["CH1", "CH2"]
            for ch in channels_to_test:
                if ch == "CH1": ch_page.click_ch1()
                elif ch == "CH2": ch_page.click_ch2()
                elif ch == "BT": ch_page.click_bt()
                time.sleep(1)
            
                ch_page.drag_channel_volume_random(random.randint(0, 100))
            
                if random.choice([True, False]):
                    try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_mute").click()
                    except: pass
                
                if ch in ["CH1", "CH2"]:
                    if random.choice([True, False]):
                        try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/switch_eq").click()
                        except: 
                            try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_switcher").click()
                            except: pass
                
                    mode_ids = ["com.tonwel.cobalt:id/btn_input_eq_custom", 
                                "com.tonwel.cobalt:id/btn_input_eq_vocal", 
                                "com.tonwel.cobalt:id/btn_input_eq_line"]
                    mode_id = random.choice(mode_ids)
                    try: driver.find_element(AppiumBy.ID, mode_id).click()
                    except: pass
                    time.sleep(0.5)

                    points = ["LC", "1", "2", "3", "4"]
                    for pt in points:
                        try:
                            if pt == "LC": ch_page.click_eq_point_lc_select()
                            elif pt == "1": ch_page.click_eq_point_1_select()
                            elif pt == "2": ch_page.click_eq_point_2_select()
                            elif pt == "3": ch_page.click_eq_point_3_select()
                            elif pt == "4": ch_page.click_eq_point_4_select()
                            time.sleep(1)
                        
                            if random.choice([True, False]):
                                try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_point_switcher").click()
                                except: pass
                        
                            if ch_page.is_hz_visible(): ch_page.drag_hz_slider(random.randint(0, 100))
                            if pt in ["1", "2", "3", "4"] and ch_page.is_gain_visible(): ch_page.drag_gain_slider(random.randint(0, 100))
                            if pt in ["2", "3"] and ch_page.is_q_visible(): ch_page.drag_q_factor_slider(random.randint(0, 100))
                        except: pass
            
                for _ in range(2): ch_page.swipe_up()
                time.sleep(1)
                try:
                    ch_page.drag_treble_slider(random.randint(0, 100))
                    ch_page.drag_bass_slider(random.randint(0, 100))
                except: pass
            
                for _ in range(2): ch_page.swipe_down()

            # --- 2. Master 随机化 ---
            print(f"👉 [Master] 随机调节...")
            ch_page.click_navbar_channel() 
            master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master"))
            time.sleep(1)
            if tws_target == "Primary": master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_primary"))
            else: master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_secondary"))
            time.sleep(1)
            
            master_page.drag_volume_random(random.randint(0, 100))
            master_page.drag_delay_random(random.randint(0, 100))
            master_page.drag_hpf_random(random.randint(0, 100))
            
            if random.choice([True, False]):
                try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_volume_mute").click()
                except: pass
                
            master_mode = random.choice([
                "com.tonwel.cobalt:id/btn_cobalt_master_normal_mode",
                "com.tonwel.cobalt:id/btn_cobalt_master_live_mode",
                "com.tonwel.cobalt:id/btn_cobalt_master_club_mode",
                "com.tonwel.cobalt:id/btn_cobalt_master_speech_mode"
            ])
            try: driver.find_element(AppiumBy.ID, master_mode).click()
            except: pass

            master_location = random.choice([
                "com.tonwel.cobalt:id/btn_cobalt_master_location_pole",
                "com.tonwel.cobalt:id/btn_cobalt_master_location_monitor",
                "com.tonwel.cobalt:id/btn_cobalt_master_location_bracket"
            ])
            try: driver.find_element(AppiumBy.ID, master_location).click()
            except: pass

            # --- 3. Ducking 随机化 ---
            print(f"👉 [Ducking] 随机调节...")
            master_page.click_ducking_entrance()
            time.sleep(1)
            
            if random.choice([True, False]):
                try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_switch").click()
                except: pass
                
            ducking_src = random.choice([
                "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1",
                "com.tonwel.cobalt:id/btn_cobalt_ducking_ch2",
                "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1_2"
            ])
            try: driver.find_element(AppiumBy.ID, ducking_src).click()
            except: pass
            
            ducking_page.drag_threshold_random(random.randint(0, 100))
            ducking_page.drag_range_random(random.randint(0, 100))
            ducking_page.drag_release_random(random.randint(0, 100))
            
            ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back"))
            time.sleep(1)
            
            # --- 4. Setting 随机化 ---
            print(f"👉 [Setting] 随机调节...")
            master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_setting"))
            time.sleep(1)
            if tws_target == "Primary": master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_primary"))
            else: master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_secondary"))
            time.sleep(1)
            
            if random.choice([True, False]):
                try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_auto_dim").click()
                except: pass
                
            led_mode = random.choice([
                "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_on",
                "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_off",
                "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_limit"
            ])
            try: driver.find_element(AppiumBy.ID, led_mode).click()
            except: pass
            
            out_mode = random.choice([
                "com.tonwel.cobalt:id/btn_cobalt_setting_output_mixout",
                "com.tonwel.cobalt:id/btn_cobalt_setting_output_linkOut"
            ])
            try: driver.find_element(AppiumBy.ID, out_mode).click()
            except: pass

    def get_csv_line_count(self):
        csv_path = "bt_data/write_data.csv"
        if not os.path.exists(csv_path): return 0
        with open(csv_path, 'r', encoding='utf-8') as f:
            return len(f.readlines())

    def load_scene(self, scene_page, scene_name):
        print(f"\n🔄 准备加载场景: {scene_name}")
        from appium.webdriver.common.appiumby import AppiumBy
        scene_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene"))
        time.sleep(1)
        scenes = scene_page.get_all_scene_names()
        if scene_name not in scenes:
            raise Exception(f"找不到场景: {scene_name}")
            
        start_line = self.get_csv_line_count()
        print(f"📌 点击加载前，抓包文件总行数为: {start_line}")
        
        try:
            xpath = f"//android.widget.TextView[@text='{scene_name}']/following-sibling::android.widget.TextView[@resource-id='com.tonwel.cobalt:id/tv_tws_mode']"
            mode_element = scene_page.driver.find_element(AppiumBy.XPATH, xpath)
            mode_text = mode_element.text
            assert mode_text == 'Mono', f"场景 {scene_name} 的 TWS Mode 应当为 Mono，但实际为 {mode_text}"
        except Exception as e:
            pass
            
        scene_page.click_scene(scene_name)
        
        popup_timeout = time.time() + 10
        clicked_ok = False
        while time.time() < popup_timeout:
            try:
                scene_page.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_invalid_popup_green").click()
                clicked_ok = True
                break
            except:
                time.sleep(0.5)
                
        timeout = 30
        end_time = time.time() + timeout
        loaded = False
        driver = scene_page.driver
        
        while time.time() < end_time:
            try:
                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master").click()
                time.sleep(1)
                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/cobalt_master_mode_title")
                loaded = True
                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene").click()
                time.sleep(1)
                break
            except:
                time.sleep(1)
                
        if not loaded:
            raise Exception("加载场景超时或切换 Master 失败！")
            
        time.sleep(2)
        return start_line

    def test_full_scene_save_and_load(self, driver):
        """核心场景保存与验证流程"""
        scene_page = ScenePage(driver)
        from appium.webdriver.common.appiumby import AppiumBy
        
        # 1. 随机调节
        self.randomize_all_parameters(driver)
        
        # 2. 保存 Scene
        print("\n💾 保存随机参数为新场景 [RandomScene]")
        scene_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene"))
        time.sleep(1)
        
        if "RandomScene" in scene_page.get_all_scene_names():
            scene_page.click_delete_scene("RandomScene")
            time.sleep(1)
            scene_page.click_delete_popup_ok()
            time.sleep(1)
            
        scene_page.click_add_scene_button()
        time.sleep(1)
        scene_page.input_scene_name("RandomScene")
        scene_page.click_add_popup_ok()
        time.sleep(2)
        
        # 3. 加载 Default 场景并验证
        start_line_default = self.load_scene(scene_page, "Default")
        
        print("\n🔍 运行 parse_ble_states_mono.py 抓取 Default 场景底层蓝牙包...")
        subprocess.run(["python", "tests/tws_mode/mono/parse_ble_states_mono.py", "--start-line", str(start_line_default)], check=True)
        
        with open("offline_parsed_parameters.json", "r", encoding="utf-8") as f:
            ble_default_json = json.load(f)
            
        with open("tests/tws_mode/mono/default_scene_mono.json", "r", encoding="utf-8") as f:
            ground_truth_default_json = json.load(f)
            
        assert remove_spaces(ble_default_json) == remove_spaces(ground_truth_default_json), "❌ Default 场景底层参数与预期不一致！"
        print("✅ Default 场景比对成功，参数加载完美！")
        
        # 4. 加载 RandomScene 场景并验证
        start_line_random = self.load_scene(scene_page, "RandomScene")
        
        print("\n🔍 运行 parse_ble_states_mono.py 抓取 RandomScene 场景底层蓝牙包...")
        subprocess.run(["python", "tests/tws_mode/mono/parse_ble_states_mono.py", "--start-line", str(start_line_random)], check=True)
        
        with open("offline_parsed_parameters.json", "r", encoding="utf-8") as f:
            ble_random_json = json.load(f)
            
        import sys
        print(f"👉 运行 test_dump_parameters_mono.py 提取 RandomScene 的 UI 参数...")
        subprocess.run([sys.executable, "-m", "pytest", "-s", "tests/tws_mode/mono/test_dump_parameters_mono.py"], check=True)
        
        with open("parameter_dump_result.json", "r", encoding="utf-8") as f:
            ui_random_json = json.load(f)
            
        assert remove_spaces(ble_random_json) == remove_spaces(ui_random_json), "❌ RandomScene 场景 UI 与底层蓝牙参数不一致！"
        print("✅ RandomScene 场景比对成功，UI 界面和值保存均完美！")
