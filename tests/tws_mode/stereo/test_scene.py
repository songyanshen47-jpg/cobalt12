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
    """递归移除字典/列表/字符串中所有的空格，用于宽容比�?""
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

class TestTwsStereoSceneVerification:
    
    def randomize_all_parameters(self, driver):
        """随机调节所有页面的可调参数"""
        print("\n🎲 开始全方位随机调节参数...")
        
        # 1. 遍历 Channel �?
        ch_page = ChannelFirstPage(driver)
        ch_page.click_navbar_channel()
        time.sleep(1)
        
        for tws_target in ["Primary", "Secondary", "Both"]:
            print(f"\n👉 切换�?TWS 控制�? {tws_target}")
            if tws_target == "Primary":
                ch_page.click_tws_primary()
                channels = ["CH1", "CH2"]
            elif tws_target == "Secondary":
                ch_page.click_tws_secondary()
                channels = ["CH1", "CH2"]
            else:
                ch_page.click_tws_both()
                channels = ["Both"]
            time.sleep(1)
            
            for ch in channels:
                if ch == "CH1":
                    ch_page.click_ch1()
                elif ch == "CH2":
                    ch_page.click_ch2()
                time.sleep(1)
            
                # 随机调节 Volume
                ch_page.drag_channel_volume_random(random.randint(0, 100))
            
                # 随机点击 Channel Mute
                if random.choice([True, False]):
                    print(f"👉 [随机调节] {ch} Mute 开�?)
                    try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_mute").click()
                    except: pass
                
                if ch in ["CH1", "CH2"]:
                    # 随机点击 EQ 总开�?
                    if random.choice([True, False]):
                        print(f"👉 [随机调节] {ch} EQ 总开�?)
                        try:
                            driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/switch_eq").click()
                        except:
                            try:
                                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_switcher").click()
                            except: pass
                
                    # 随机选择 EQ Mode
                    mode_ids = ["com.tonwel.cobalt:id/btn_input_eq_custom", 
                                "com.tonwel.cobalt:id/btn_input_eq_vocal", 
                                "com.tonwel.cobalt:id/btn_input_eq_line"]
                    mode_id = random.choice(mode_ids)
                    print(f"👉 [随机调节] {ch} EQ Mode: {mode_id.split('_')[-1]}")
                    try:
                        driver.find_element(AppiumBy.ID, mode_id).click()
                    except: pass
                    time.sleep(0.5)

                    # 遍历�?EQ 点并随机调节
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
                                print(f"👉 [随机调节] {ch} EQ Point {pt} 开�?)
                                try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_point_switcher").click()
                                except: pass
                        
                            if ch_page.is_hz_visible(): ch_page.drag_hz_slider(random.randint(0, 100))
                            if pt in ["1", "2", "3", "4"] and ch_page.is_gain_visible(): ch_page.drag_gain_slider(random.randint(0, 100))
                            if pt in ["2", "3"] and ch_page.is_q_visible(): ch_page.drag_q_factor_slider(random.randint(0, 100))
                        except: pass
            
                # 随机调节底部�?Treble �?Bass (对于 Both 这个就是它的全部 EQ �?
                for _ in range(2): ch_page.swipe_up()
                time.sleep(1)
                try:
                    if ch_page.is_treble_visible(): ch_page.drag_treble_slider(random.randint(0, 100))
                    if ch_page.is_bass_visible(): ch_page.drag_bass_slider(random.randint(0, 100))
                except: pass
            
                for _ in range(2): ch_page.swipe_down()

        # 2. 随机调节 Master �?
        print("👉 随机调节 Master...")
        ch_page.click_navbar_channel() 
        master_page = MasterPage(driver)
        master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master"))
        time.sleep(1)
        
        master_page.drag_volume_random(random.randint(0, 100))
        master_page.drag_delay_random(random.randint(0, 100))
        master_page.drag_hpf_random(random.randint(0, 100))
        
        if random.choice([True, False]):
            print("👉 [随机调节] Master Mute 开�?)
            try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_volume_mute").click()
            except: pass
            
        master_mode = random.choice([
            "com.tonwel.cobalt:id/btn_cobalt_master_normal_mode",
            "com.tonwel.cobalt:id/btn_cobalt_master_live_mode",
            "com.tonwel.cobalt:id/btn_cobalt_master_club_mode",
            "com.tonwel.cobalt:id/btn_cobalt_master_speech_mode"
        ])
        print(f"👉 [随机调节] Master Mode: {master_mode.split('_')[-2]}")
        try: driver.find_element(AppiumBy.ID, master_mode).click()
        except: pass

        master_location = random.choice([
            "com.tonwel.cobalt:id/btn_cobalt_master_location_pole",
            "com.tonwel.cobalt:id/btn_cobalt_master_location_monitor",
            "com.tonwel.cobalt:id/btn_cobalt_master_location_bracket"
        ])
        print(f"👉 [随机调节] Master Location: {master_location.split('_')[-1]}")
        try: driver.find_element(AppiumBy.ID, master_location).click()
        except: pass

        # 3. 随机调节 Ducking �?
        print("👉 随机调节 Ducking...")
        master_page.click_ducking_entrance()
        time.sleep(1)
        ducking_page = DuckingPage(driver)
        
        if random.choice([True, False]):
            print("👉 [随机调节] Ducking Switch 开�?)
            try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_switch").click()
            except: pass
            
        ducking_src = random.choice([
            "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1",
            "com.tonwel.cobalt:id/btn_cobalt_ducking_ch2",
            "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1_2"
        ])
        print(f"👉 [随机调节] Ducking Source: {ducking_src.split('_')[-1]}")
        try: driver.find_element(AppiumBy.ID, ducking_src).click()
        except: pass
        
        ducking_page.drag_threshold_random(random.randint(0, 100))
        ducking_page.drag_range_random(random.randint(0, 100))
        ducking_page.drag_release_random(random.randint(0, 100))
        
        ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back"))
        time.sleep(1)
        
        # 4. 随机调节 Setting �?
        print("👉 随机调节 Setting...")
        master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_setting"))
        time.sleep(1)
        
        if random.choice([True, False]):
            print("👉 [随机调节] Setting Auto Dim 开�?)
            try: driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_auto_dim").click()
            except: pass
            
        led_mode = random.choice([
            "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_on",
            "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_off",
            "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_limit"
        ])
        print(f"👉 [随机调节] Setting Front LED: {led_mode.split('_')[-1]}")
        try: driver.find_element(AppiumBy.ID, led_mode).click()
        except: pass
        
        out_mode = random.choice([
            "com.tonwel.cobalt:id/btn_cobalt_setting_output_mixout",
            "com.tonwel.cobalt:id/btn_cobalt_setting_output_linkOut"
        ])
        print(f"👉 [随机调节] Setting Output Mode: {out_mode.split('_')[-1]}")
        try: driver.find_element(AppiumBy.ID, out_mode).click()
        except: pass

    def get_csv_line_count(self):
        csv_path = "bt_data/write_data.csv"
        if not os.path.exists(csv_path): return 0
        with open(csv_path, 'r', encoding='utf-8') as f:
            return len(f.readlines())

    def load_scene(self, scene_page, scene_name):
        print(f"\n🔄 准备加载场景: {scene_name}")
        scene_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene"))
        time.sleep(1)
        scenes = scene_page.get_all_scene_names()
        if scene_name not in scenes:
            raise Exception(f"找不到场�? {scene_name}")
            
        start_line = self.get_csv_line_count()
        print(f"📌 点击加载前，抓包文件总行数为: {start_line}")
        
        # 验证场景�?TWS Mode 标签
        from appium.webdriver.common.appiumby import AppiumBy
        try:
            xpath = f"//android.widget.TextView[@text='{scene_name}']/following-sibling::android.widget.TextView[@resource-id='com.tonwel.cobalt:id/tv_tws_mode']"
            mode_element = scene_page.driver.find_element(AppiumBy.XPATH, xpath)
            mode_text = mode_element.text
            assert mode_text == 'Stereo', f"场景 {scene_name} �?TWS Mode 应当�?Stereo，但实际�?{mode_text}"
            print(f"�?成功验证场景 {scene_name} �?TWS Mode 标识�?Stereo")
        except Exception as e:
            print(f"⚠️ 无法验证场景�?TWS Mode: {e}")
            
        scene_page.click_scene(scene_name)
        
        # 轮询等待加载确认弹窗并点�?OK 按钮
        print("�?[加载场景] 等待并点击确�?OK)弹窗...")
        popup_timeout = time.time() + 10
        clicked_ok = False
        while time.time() < popup_timeout:
            try:
                scene_page.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_invalid_popup_green").click()
                clicked_ok = True
                print("👉 [加载场景] 成功点击确认(OK)按钮")
                break
            except:
                time.sleep(0.5)
                
        if not clicked_ok:
            print("⚠️ [加载场景] 未能�?0秒内找到确认弹窗，将直接进入等待逻辑")
            
        print("�?等待场景加载完毕（尝试切换到 Master 验证�?..")
        
        timeout = 30
        end_time = time.time() + timeout
        loaded = False
        driver = scene_page.driver
        
        while time.time() < end_time:
            try:
                # 尝试点击 Master 导航�?
                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master").click()
                time.sleep(1)
                # 验证是否成功切换到了 Master 页面 (检�?Master �?Mode 标题是否存在)
                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/cobalt_master_mode_title")
                # 如果没抛出异常，说明切换成功，加载蒙层已消失
                loaded = True
                print("👉 [加载场景] 成功切换�?Master，加载已完成�?)
                # 切换�?Scene 页面
                driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene").click()
                time.sleep(1)
                break
            except:
                time.sleep(1)
                
        if not loaded:
            raise Exception("加载场景超时或切�?Master 失败�?)
            
        time.sleep(2)  # 给底层串口一点余量，确保全部数据包记录完�?
        print(f"�?场景 {scene_name} 加载并同步完�?)
        return start_line

    def test_full_scene_save_and_load(self, driver):
        """核心场景保存与验证流�?""
        scene_page = ScenePage(driver)
        
        # 1. 随机调节
        self.randomize_all_parameters(driver)
        
        # 2. 保存 Scene
        print("\n💾 保存随机参数为新场景 [RandomScene]")
        scene_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_scene"))
        time.sleep(1)
        
        # 先删除旧�?RandomScene
        if "RandomScene" in scene_page.get_all_scene_names():
            scene_page.click_delete_scene("RandomScene")
            time.sleep(1)
            scene_page.click_delete_popup_ok()
            time.sleep(1)
            
        scene_page.click_add_scene_button()
        time.sleep(1)
        # 名字长度限制 12 个字�?
        scene_page.input_scene_name("RandomScene")
        scene_page.click_add_popup_ok()
        time.sleep(2)
        
        # 3. 加载 Default 场景并验�?
        start_line_default = self.load_scene(scene_page, "Default")
        
        print("\n🔍 运行 parse_ble_states.py 抓取 Default 场景底层蓝牙�?..")
        subprocess.run(["python", "tests/tws_mode/stereo/parse_ble_states_stereo.py", "--start-line", str(start_line_default)], check=True)
        
        with open("offline_parsed_parameters.json", "r", encoding="utf-8") as f:
            ble_default_json = json.load(f)
            
        with open("default_scene_parameters.json", "r", encoding="utf-8") as f:
            ground_truth_default_json = json.load(f)
            
        assert remove_spaces(ble_default_json) == remove_spaces(ground_truth_default_json), "�?Default 场景底层参数与预期不一致！"
        print("�?Default 场景比太成功，参数加载完美！")
        
        # 4. 加载 RandomScene 场景并验�?
        start_line_random = self.load_scene(scene_page, "RandomScene")
        
        print("\n🔍 运行 parse_ble_states.py 抓取 RandomScene 场景底层蓝牙�?..")
        subprocess.run(["python", "tests/tws_mode/stereo/parse_ble_states_stereo.py", "--start-line", str(start_line_random)], check=True)
        
        with open("offline_parsed_parameters.json", "r", encoding="utf-8") as f:
            ble_random_json = json.load(f)
            
        # 跑一�?test_dump_parameters.py
        import sys
        print(f"👉 运行 {sys.executable} -m pytest -s test_dump_parameters.py 提取 RandomScene �?UI 参数...")
        subprocess.run([sys.executable, "-m", "pytest", "-s", "tests/tws_mode/stereo/test_dump_parameters.py"], check=True)
        
        # 5. 最终读取两�?JSON 文件，断言比较
        with open("parameter_dump_result.json", "r", encoding="utf-8") as f:
            ui_random_json = json.load(f)
            
        assert remove_spaces(ble_random_json) == remove_spaces(ui_random_json), "�?RandomScene 场景 UI 与底层蓝牙参数不一致！"
        print("�?RandomScene 场景比对成功，UI 界面和值保存均完美�?)
