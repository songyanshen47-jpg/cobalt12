import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time
import subprocess
import os
import re
import sys
from datetime import datetime


def get_connected_devices() -> list:
    """获取所有已连接的设备"""
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    devices = []
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            device_id = line.split('\t')[0].strip()
            devices.append(device_id)
    return devices


def safe_find_element(driver, by, value, timeout=5, default=None):
    """安全查找元素"""
    try:
        return driver.find_element(by, value)
    except:
        return default


def wait_for_element(driver, by, value, timeout=10):
    """等待元素出现"""
    for i in range(timeout):
        elem = safe_find_element(driver, by, value)
        if elem:
            return elem
        time.sleep(1)
    return None


def auto_connect_wifi(usb_device_id: str = "8KE0219604011442", ip: str = None, port: int = 5555) -> str:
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
                print("   ❌ 无法获取 IP")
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


def get_device_id(device_id=None):
    """获取可用的设备 ID"""
    if device_id:
        result = subprocess.run(
            f"adb -s {device_id} shell echo 'test'",
            shell=True, capture_output=True, text=True, timeout=3
        )
        if result.returncode == 0 and 'test' in result.stdout:
            return device_id

    devices = get_connected_devices()
    if devices:
        print(f"📱 使用设备: {devices[0]}")
        return devices[0]

    print("📱 未检测到设备，尝试 WiFi 连接...")
    wifi_device = auto_connect_wifi()
    if wifi_device:
        return wifi_device

    return None


def cleanup(device_id=None):
    """清理残留进程"""
    if device_id:
        subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True,
                       capture_output=True)
        subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server.test", shell=True,
                       capture_output=True)
    time.sleep(2)


def restart_uiautomator(device_id):
    """重启 UiAutomator2 服务"""
    print("   🔄 重启 UiAutomator2...")
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True, capture_output=True)
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server.test", shell=True, capture_output=True)
    time.sleep(3)

    subprocess.run(f"adb -s {device_id} shell am start -n com.tonwel.cobalt/.MainActivity", shell=True, capture_output=True)
    time.sleep(2)
    print("   ✅ UiAutomator2 已重启")


def find_element_with_timeout(driver, by, value, timeout=5):
    """带超时的元素查找，不会卡死"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            element = driver.find_element(by, value)
            if element:
                return element
        except:
            pass

        try:
            driver.current_activity
        except:
            return None

        time.sleep(0.3)
    return None


def find_elements_with_timeout(driver, by, value, timeout=5):
    """带超时的元素列表查找"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            elements = driver.find_elements(by, value)
            if elements:
                return elements
        except:
            pass

        try:
            driver.current_activity
        except:
            return []

        time.sleep(0.3)
    return []


def wait_for_element_safe(driver, by, value, timeout=10, device_id=None):
    """安全等待元素出现，不会卡死"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            element = find_element_with_timeout(driver, by, value, timeout=2)
            if element:
                return element
        except:
            pass

        try:
            driver.current_activity
        except Exception as e:
            print(f"   ⚠️ UiAutomator2 可能已崩溃，正在重启...")
            if device_id:
                restart_uiautomator(device_id)
            time.sleep(2)
            continue

        time.sleep(0.5)

    return None


def wait_for_any_element_safe(driver, locators, timeout=120, device_id=None):
    """安全等待多个定位器中的任意一个出现"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        for desc, by, value in locators:
            try:
                element = find_element_with_timeout(driver, by, value, timeout=1)
                if element:
                    return element, desc
            except:
                pass

        try:
            driver.current_activity
        except Exception as e:
            print(f"   ⚠️ UiAutomator2 可能已崩溃，正在重启...")
            if device_id:
                restart_uiautomator(device_id)
            time.sleep(2)
            continue

        time.sleep(0.5)
    return None, None


def verify_cobalt_title(driver, timeout=5):
    """
    验证当前页面标题是否为 "Cobalt"
    返回: True/False
    """
    print("\n🔍 验证页面标题...")
    try:
        title_elem = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_nav_title")
        if title_elem:
            title_text = title_elem.text or ""
            print(f"   📌 标题文本: '{title_text}'")
            if "Cobalt" in title_text:
                print("   ✅ 标题验证通过 (Cobalt)")
                return True
            else:
                print(f"   ⚠️ 标题不是 Cobalt: '{title_text}'")
                return False
    except Exception as e:
        print(f"   ❌ 获取标题失败: {e}")
        return False


def check_and_output_app_info(driver):
    """
    点击顶部栏左侧按钮，检查并输出 App Version 和 Change Language 信息
    返回: True/False
    """
    print("\n" + "=" * 60)
    print("📱 检查 App 信息")
    print("=" * 60)

    try:
        # 步骤1: 查找并点击顶部栏左侧按钮
        print("\n🔍 查找顶部栏左侧按钮...")
        left_btn = driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_nav_left")
        if not left_btn:
            print("❌ 找不到左侧按钮")
            return False

        print("🖱️ 点击左侧按钮...")
        left_btn.click()
        time.sleep(2)
        print("✅ 已点击左侧按钮")

        def get_text_safe(by, value):
            for _ in range(3):
                try:
                    elem = driver.find_element(by, value)
                    if elem: return elem.text or ""
                except Exception:
                    time.sleep(1)
            return ""

        # 步骤2: 查找 App Version 信息
        print("\n🔍 查找 App Version 信息...")
        version_text = get_text_safe(AppiumBy.ID, "com.tonwel.cobalt:id/tv_version_msg")
        if version_text:
            print(f"   📌 App Version: {version_text}")
        else:
            print("   ⚠️ 未找到版本信息")

        # 步骤3: 查找 Change Language 信息
        print("\n🔍 查找 Change Language 信息...")
        lang_text = get_text_safe(AppiumBy.ID, "com.tonwel.cobalt:id/tv_change_language")
        if lang_text:
            print(f"   📌 Change Language: {lang_text}")
        else:
            print("   ⚠️ 未找到语言信息")

        # 步骤4: 查找当前语言
        lang_value = get_text_safe(AppiumBy.ID, "com.tonwel.cobalt:id/tv_language")
        if lang_value:
            print(f"   📌 Current Language: {lang_value}")

        # 步骤5: 使用物理返回键关闭弹窗 (避免再次点击按钮导致二次打开)
        print("\n🖱️ 触发返回操作以关闭弹窗...")
        driver.back()
        time.sleep(2)
        print("✅ 弹窗已尝试关闭")

        print("\n" + "=" * 60)
        print("✅ App 信息检查完成")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"❌ 检查 App 信息失败: {e}")
        return False


def find_device_card_and_connect(driver, device_name="COBALT 12", timeout=30, device_id=None):
    """
    查找设备卡片，然后点击该卡片内的 Connect 按钮
    """
    print(f"\n🔍 查找设备卡片: {device_name}...")

    start_time = time.time()

    while time.time() - start_time < timeout:
        try:
            # 查找所有设备卡片
            cards = driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/layout_available_device")

            if not cards:
                cards = driver.find_elements(AppiumBy.XPATH,
                    "//android.widget.RelativeLayout[@resource-id='com.tonwel.cobalt:id/layout_available_device']")

            if not cards:
                print(f"   ⏳ 未找到设备卡片，等待中...")
                time.sleep(1)
                continue

            print(f"   📋 找到 {len(cards)} 个设备卡片")

            # 遍历卡片查找目标设备
            for i, card in enumerate(cards):
                try:
                    text_elements = card.find_elements(AppiumBy.CLASS_NAME, "android.widget.TextView")
                    card_texts = []
                    for te in text_elements:
                        try:
                            text = te.text or ""
                            if text:
                                card_texts.append(text)
                        except:
                            pass

                    if device_name in ' '.join(card_texts):
                        print(f"   ✅ 找到设备卡片 [{i+1}]: {card_texts}")

                        # 在卡片内查找 Connect 按钮
                        connect_btn = card.find_elements(
                            AppiumBy.ID,
                            "com.tonwel.cobalt:id/tv_available_device_connect"
                        )

                        if not connect_btn:
                            connect_btn = card.find_elements(
                                AppiumBy.XPATH,
                                ".//*[@text='Connect']"
                            )

                        if connect_btn:
                            print(f"   ✅ 找到 Connect 按钮，准备点击...")
                            connect_btn[0].click()
                            print("   ✅ Connect 按钮已点击")
                            return True
                        else:
                            print(f"   ⚠️ 卡片内未找到 Connect 按钮")
                            try:
                                card.click()
                                print("   ⚠️ 尝试点击卡片本身")
                                return True
                            except:
                                pass

                except Exception as e:
                    print(f"   ⚠️ 处理卡片时出错: {e}")
                    continue

            print(f"   ⏳ 未找到包含 '{device_name}' 的卡片，等待中...")
            time.sleep(1)

        except Exception as e:
            print(f"   ⚠️ 查找卡片时出错: {e}")
            time.sleep(1)
            continue

    print(f"❌ 超时 {timeout} 秒，未找到设备卡片或 Connect 按钮")
    return False


def is_connect_success_packet(data: str) -> bool:
    """判断是否为连接成功的数据包 (TWS 需要兼容主机 67 和从机 68)"""
    data = data.upper().replace(' ', '')
    success_patterns = [r'44670201FF', r'44680201FF']
    for pattern in success_patterns:
        if pattern in data:
            return True
    return False


def monitor_logcat_for_connection(device_id: str, timeout: int = 30) -> bool:
    """监听 bt_data 目录等待连接成功信号 (需提前运行 start_monitor.py)"""
    import os
    import json
    
    print(f"\n📡 开始读取 bt_data 目录，等待连接成功信号（超时 {timeout} 秒）...")
    print("   预期数据包: 44670201FF...")
    print("   ⚠️ 提示: 请确保你已经在后台运行了 start_monitor.py！")

    start_time = time.time()
    last_detected_count = 0
    
    csv_files = [
        os.path.join(os.getcwd(), "bt_data", "notify_data.csv"),
        os.path.join(os.getcwd(), "bt_data", "write_data.csv")
    ]

    try:
        while (time.time() - start_time) < timeout:
            current_detected_count = 0
            
            for csv_path in csv_files:
                if os.path.exists(csv_path):
                    try:
                        with open(csv_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            for line in lines:
                                raw = str(line).upper()
                                if is_connect_success_packet(raw):
                                    current_detected_count += 1
                    except Exception:
                        # 文件可能正在被 start_monitor 写入，忽略错误
                        pass
            
            # 如果抓到了新的包，打印提示
            if current_detected_count > last_detected_count:
                new_found = current_detected_count - last_detected_count
                for _ in range(new_found):
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"   ✅ [{timestamp}] 在 bt_data 中检测到连接成功信号")
                last_detected_count = current_detected_count
            
            # 只要检测到 1 个预期包，立刻断言成功
            if last_detected_count >= 1:
                print(f"\n🎉 在 bt_data 中检测到了预期的连接成功数据包，确认连接成功！")
                return True
                
            time.sleep(0.5)

        if last_detected_count > 0:
            print(f"\n⚠️ 检测到 {last_detected_count} 个数据包，但不足以确认连接成功")
        else:
            print(f"\n❌ 超时 {timeout} 秒，未在 bt_data 中检测到连接成功数据包。")
            print("   👉 请检查: 1. 设备是否真的发出了暗号 2. start_monitor.py 是否正在后台运行")

        return False

    except Exception as e:
        print(f"   ❌ 读取 bt_data 时发生致命错误: {e}")
        return False

    except KeyboardInterrupt:
        print("\n⏹️ 监听被用户中断")
        return False
    except Exception as e:
        print(f"❌ 监听异常: {e}")
        return False



class TestTwsMonoScan:

    @pytest.fixture(autouse=True)
    def setup_pages(self, driver):
        self.driver = driver
        from pages.equipment_list_page import EquipmentListPage
        from pages.master_page import MasterPage
        from utils.ble_verifier import BLEVerifier
        from base.base_page import BasePage
        import random
        self.eq_page = EquipmentListPage(driver, "COBALT 12")
        self.master_page = MasterPage(driver)
        self.base_page = BasePage(driver)
        self.ble = BLEVerifier()
        self.random = random

    def test_01_scan_and_connect(self, scan_timeout=120, connect_timeout=30):
        """点击 Scan 按钮，等待扫描结果，自动连接"""
        device_id = self.driver.capabilities.get("udid")
        print(f"\n📱 使用设备: {device_id}")

        print("=" * 60)
        print("🔍 Cobalt 设备扫描与连接")
        print("=" * 60)

        try:
            # ========== 1. 清理并启动 Cobalt 应用 ==========
            print("\n📱 检查 App 是否在后台运行...")
            app_state = self.driver.query_app_state("com.tonwel.cobalt")
            # app_state: 1=未运行, 3=后台运行, 4=前台运行
            if app_state >= 3:
                print(f"   🧹 检测到 App 正在运行 (状态码 {app_state})，正在结束进程以保证纯净启动...")
                self.driver.terminate_app("com.tonwel.cobalt")
                time.sleep(2)
            else:
                print("   ✨ App 未在运行，准备启动...")

            print("📱 启动 Cobalt 应用...")
            self.driver.activate_app("com.tonwel.cobalt")
            time.sleep(3)
            print("✅ 应用已启动")

            # ========== 2. 检查蓝牙 ==========
            print("\n🔍 检查蓝牙状态...")
            try:
                # 跳转到系统蓝牙设置页面
                self.driver.activate_app("com.android.settings")
                time.sleep(3)
                
                # 等待蓝牙设置出现
                bt_item = wait_for_element(self.driver, AppiumBy.XPATH, "//*[@text='蓝牙']", timeout=10)
                if not bt_item:
                    self.driver.activate_app("com.android.settings")
                    time.sleep(3)
                    bt_item = wait_for_element(self.driver, AppiumBy.XPATH, "//*[@text='蓝牙']", timeout=5)
                    
                if bt_item:
                    bt_item.click()
                    time.sleep(3)
                    
                    # 检查蓝牙是否开启
                    switch = safe_find_element(self.driver, AppiumBy.ID, "com.android.settings:id/switch_widget")
                    if switch:
                        checked = switch.get_attribute("checked")
                        if checked == "false":
                            print("   ⚠️ 蓝牙未开启，正在开启...")
                            switch.click()
                            time.sleep(3)
                            print("   ✅ 蓝牙已开启")
                        else:
                            print("   ✅ 蓝牙已开启")
                    else:
                        print("   ⚠️ 找不到蓝牙开关组件，跳过检查")
                else:
                    print("   ❌ 找不到蓝牙设置项，跳过检查")
                    
                # 切回被测应用
                print("   🔙 返回 Cobalt 应用...")
                self.driver.activate_app("com.tonwel.cobalt")
                time.sleep(3)
            except Exception as e:
                print(f"   ❌ 检查蓝牙时发生错误: {e}")
                self.driver.activate_app("com.tonwel.cobalt")
                time.sleep(3)
            print("\n⏳ 等待页面加载...")
            time.sleep(2)

            # ========== 4. 查找 Scan 按钮 ==========
            print("\n🔍 查找 Scan 按钮...")
            scan_locators = [
                ("Scan按钮框", AppiumBy.ID, "com.tonwel.cobalt:id/btn_scan"),
                ("Scan文本", AppiumBy.ID, "com.tonwel.cobalt:id/tv_scan"),
                ("Scan文本(XPath)", AppiumBy.XPATH, "//*[@text='Scan']"),
            ]
            scan_btn, found_desc = wait_for_any_element_safe(self.driver, scan_locators, timeout=30, device_id=device_id)
            assert scan_btn, "找不到 Scan 按钮"
            print(f"   ✅ 找到 Scan 按钮 ({found_desc})")

            # ========== 5. 点击 Scan ==========
            print("🖱️ 点击 Scan 按钮...")
            scan_btn.click()
            print("✅ Scan 按钮已点击，开始扫描...")

            # ========== 6. 等待扫描结果 ==========
            print(f"\n⏳ 等待扫描结果（最长 {scan_timeout} 秒）...")
            wait_locators = [
                ("COBALT 设备", AppiumBy.XPATH, "//*[@text='COBALT 12']"),
                ("设备卡片", AppiumBy.ID, "com.tonwel.cobalt:id/layout_available_device"),
            ]
            found_element, found_desc = wait_for_any_element_safe(self.driver, wait_locators, timeout=scan_timeout, device_id=device_id)
            assert found_element, "扫描超时：未发现可用设备"
            print(f"\n✅ 扫描成功！找到元素: {found_desc}")

            # ========== 7. 下划刷新页面并显示等待元素再次出现 ==========
            print("\n🔄 尝试下拉刷新页面...")
            self.base_page.swipe_down()
            time.sleep(2)
            print("⏳ 等待元素再次出现...")
            found_element, found_desc = wait_for_any_element_safe(self.driver, wait_locators, timeout=10, device_id=device_id)
            assert found_element, "刷新后元素消失"
            print("✅ 刷新后元素依然存在，页面稳定")

            # ========== 8. 检查 App 信息 ==========
            app_info_success = check_and_output_app_info(self.driver)
            time.sleep(2)


            # ========== 9. 查找设备卡片并点击 Connect ==========
            print("\n" + "=" * 60)
            print("🔗 开始连接设备...")
            print("=" * 60)
            connect_success = find_device_card_and_connect(self.driver, device_name="COBALT 12", timeout=30, device_id=device_id)
            assert connect_success, "无法找到 COBALT 12 的 Connect 按钮"

            # ========== 10. 验证连接 ==========
            time.sleep(2)
            connected = monitor_logcat_for_connection(device_id, timeout=connect_timeout)
            assert connected, "未检测到连接成功信号"
            
            # ========== 11. 连接后再次下拉刷新页面并验证 ==========
            print("\n🔄 连接成功，尝试下拉刷新页面...")
            self.base_page.swipe_down()
            time.sleep(2)
            print("⏳ 等待已连接设备卡片元素再次出现...")
            connected_locators = [
                ("Disconnect按钮", AppiumBy.ID, "com.tonwel.cobalt:id/btn_disconnect"),
                ("已连接设备标题", AppiumBy.XPATH, "//*[@text='COBALT 12']"),
            ]
            found_element, found_desc = wait_for_any_element_safe(self.driver, connected_locators, timeout=10, device_id=device_id)
            assert found_element, "连接后刷新页面元素消失"
            print("✅ 连接后刷新，设备卡片依然存在，页面稳定")

        except Exception as e:
            pytest.fail(f"Scan & Connect 执行失败: {e}")

    def test_02_location(self):
        """测试定位按钮，验证下发数据包 44670101FFBA59"""
        print("\n" + "=" * 60)
        print("📍 测试 Location 按钮")
        print("=" * 60)
        base_count = len(self.ble.get_all_packets())
        self.eq_page.click_location()
        
        # FC=67, AC=01, DATA=FF
        found, packet = self.ble.wait_for_packet("67", "01", data_hex="FF", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Location (67 01 FF) 的数据包"
        print(f"✅ Location 按钮测试通过，抓取到数据包: {packet}")

    @pytest.mark.parametrize('is_secondary, fc', [(False, '40'), (True, '41')])
    def test_03_volume_buttons(self, is_secondary, fc):
        """测试音量加减按钮，多次随机点击并验证数据包"""
        print("\n" + "=" * 60)
        print("🔊 测试音量加减按钮 (含边界值)")
        print("=" * 60)
        
        # 1. 获取初始音量
        initial_vol_str = self.eq_page.get_volume_value(is_secondary=is_secondary) # e.g. "4dB"
        initial_vol = float(initial_vol_str.replace("dB", "").strip())
        print(f"📊 初始音量: {initial_vol}dB")
        
        # 2. 随机点击 5-10 次，步进计算预期音量
        clicks = self.random.randint(5, 10)
        add_clicks = 0
        sub_clicks = 0
        expected_vol = initial_vol
        
        for i in range(clicks):
            if self.random.choice([True, False]):
                self.eq_page.click_volume_add(is_secondary=is_secondary)
                add_clicks += 1
                expected_vol = min(10.0, expected_vol + 1.0)
                time.sleep(0.5)
            else:
                self.eq_page.click_volume_sub(is_secondary=is_secondary)
                sub_clicks += 1
                expected_vol = max(-80.0, expected_vol - 1.0)
                time.sleep(0.5)
        
        time.sleep(1)
        final_vol_str = self.eq_page.get_volume_value(is_secondary=is_secondary)
        final_vol = float(final_vol_str.replace("dB", "").strip())
        
        print(f"📊 经过 {add_clicks} 次加, {sub_clicks} 次减，预期音量: {expected_vol}dB, 实际UI显示: {final_vol}dB")
        assert expected_vol == final_vol, f"UI显示的音量 {final_vol}dB 与预期 {expected_vol}dB 不符"
        
        # 3. 验证最后的包
        base_count = len(self.ble.get_all_packets())
        # 点击一次加，获取最新的包
        print("\n🔔 测试边界或单次点击的数据包发送")
        # 如果当前是 10dB，继续点加号；如果当前是 -80dB，继续点减号，验证边界
        if final_vol >= 10:
            print("   (当前在最大音量 10dB，测试边界值点击 Add)")
            self.eq_page.click_volume_add(is_secondary=is_secondary)
            expected_vol = 10.0
        elif final_vol <= -80:
            print("   (当前在最小音量 -80dB，测试边界值点击 Sub)")
            self.eq_page.click_volume_sub(is_secondary=is_secondary)
            expected_vol = -80.0
        else:
            print("   (测试普通单次点击 Add)")
            self.eq_page.click_volume_add(is_secondary=is_secondary)
            expected_vol = final_vol + 1.0
            
        time.sleep(1)
        # 获取预期的十六进制 (FC=40, AC=01, DATA根据 calculate_db_hex)
        expected_hex = self.ble.calculate_db_hex(expected_vol)
        found, packet = self.ble.wait_for_packet(fc, "01", data_hex=expected_hex, timeout=3.0, base_packet_count=base_count)
        
        # 如果在边界值，允许不发送包
        if (final_vol >= 10 and expected_vol == 10.0) or (final_vol <= -80 and expected_vol == -80.0):
            if not found:
                print(f"✅ 边界值测试通过：没有发出冗余数据包")
            else:
                print(f"✅ 边界值测试通过：发出了边界值数据包 {packet}")
        else:
            assert found, f"未抓取到对应的音量数据包 ({fc} 01 {expected_hex})"
            print(f"✅ 音量测试通过，抓取到对应数据包: {packet}")

    @pytest.mark.parametrize('is_secondary, fc', [(False, '40'), (True, '41')])
    def test_04_volume_slider(self, is_secondary, fc):
        """测试音量滑动条及极值情况下的按钮配合"""
        print("\n" + "=" * 60)
        print("🎚️ 测试音量滑动条极值及边界按钮点击")
        print("=" * 60)
        
        # 1. 拖动到最低极值 0%
        print("\n👇 拖动音量条到最低 (0%)...")
        ui_val = ""
        for attempt in range(3):
            self.eq_page.drag_volume_random(0, is_secondary=is_secondary)
            time.sleep(1.5)
            ui_val = self.eq_page.get_volume_value(is_secondary=is_secondary)
            print(f"📊 第 {attempt + 1} 次拖动，当前音量UI显示: {ui_val}")
            if ui_val == "-80dB":
                break
            print("⚠️ 未达到极小值 -80dB，可能没拉到底，尝试再次向左补齐...")
            
        assert ui_val == "-80dB", f"尝试多次后最低音量仍未达到预期 -80dB，实际为 {ui_val}"
        
        print("🖱️ 在最低音量 (-80dB) 时，尝试点击音量减小(Sub)按钮...")
        self.eq_page.click_volume_sub(is_secondary=is_secondary)
        time.sleep(1)
        ui_val_after_sub = self.eq_page.get_volume_value(is_secondary=is_secondary)
        assert ui_val_after_sub == "-80dB", f"在-80dB点击减小后，音量值发生异常改变: {ui_val_after_sub}"
        print("✅ -80dB 极值边界点击测试通过 (音量未溢出)")
        
        # 2. 拖动到最高极值 100%
        print("\n👆 拖动音量条到最高 (100%)...")
        ui_val = ""
        for attempt in range(3):
            self.eq_page.drag_volume_random(100, is_secondary=is_secondary)
            time.sleep(1.5)
            ui_val = self.eq_page.get_volume_value(is_secondary=is_secondary)
            print(f"📊 第 {attempt + 1} 次拖动，当前音量UI显示: {ui_val}")
            if ui_val == "10dB":
                break
            print("⚠️ 未达到极大值 10dB，可能没拉到底，尝试再次向右补齐...")
            
        assert ui_val == "10dB", f"尝试多次后最高音量仍未达到预期 10dB，实际为 {ui_val}"
        
        print("🖱️ 在最高音量 (10dB) 时，尝试点击音量增加(Add)按钮...")
        self.eq_page.click_volume_add(is_secondary=is_secondary)
        time.sleep(1)
        ui_val_after_add = self.eq_page.get_volume_value(is_secondary=is_secondary)
        assert ui_val_after_add == "10dB", f"在10dB点击增加后，音量值发生异常改变: {ui_val_after_add}"
        print("✅ 10dB 极值边界点击测试通过 (音量未溢出)")

    @pytest.mark.parametrize('is_secondary, fc', [(False, '40'), (True, '41')])
    def test_05_mute_button(self, is_secondary, fc):
        """测试静音按钮，多次点击并验证状态转变及对应数据包"""
        print("\n" + "=" * 60)
        print("🔇 测试静音按钮 (Mute/Unmute)")
        print("=" * 60)
        
        import random
        clicks = random.randint(5, 10)
        print(f"🔄 准备随机点击 {clicks} 次...")
        
        for i in range(clicks):
            base_count = len(self.ble.get_all_packets())
            self.eq_page.click_mute(is_secondary=is_secondary)
            
            # 使用 data_hex=None，抓取任意 40 04 的数据包
            found, packet = self.ble.wait_for_packet(fc, "04", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"第 {i+1} 次点击 Mute 后，未抓取到对应的 ({fc} 04) 数据包"
            
            # 提取包中的数据位（第9、10个字符）
            # packet 格式类似于 "44400401FFD659"
            # 索引 8:10 是 "FF"
            data_val = packet[8:10]
            if data_val == "FF":
                print(f"✅ 第 {i+1} 次点击: [静音] (抓取到 {packet})")
            elif data_val == "00":
                print(f"✅ 第 {i+1} 次点击: [解除静音] (抓取到 {packet})")
            else:
                print(f"⚠️ 第 {i+1} 次点击: 未知状态 (抓取到 {packet})")
                
            time.sleep(0.5)

    def test_06_edit(self):
        """测试 Edit 按钮，验证下发数据包，并等待加载完成后返回"""
        print("\n" + "=" * 60)
        print("⚙️ 测试 Edit 按钮及加载状态")
        print("=" * 60)
        base_count = len(self.ble.get_all_packets())
        self.eq_page.click_edit()
        
        # FC=67, AC=03, DATA=FF
        found, packet = self.ble.wait_for_packet("67", "03", data_hex="FF", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Edit (67 03 FF) 的数据包"
        print(f"✅ Edit 按钮点击成功，抓取到数据包: {packet}")
        
        # 页面会进入加载状态。当底部 Master 按钮可以点击且进入后能看到 Location 文本，说明加载完成。
        print("⏳ 等待页面加载完成 (尝试进入 Master 页面验证)...")
        time.sleep(2)  # 给一个初始加载缓冲
        
        # 等待 btn_navbar_master 可见并点击
        master_btn = wait_for_element_safe(self.driver, AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master", timeout=15)
        assert master_btn, "加载超时，未能看到底部 Master 按钮"
        master_btn.click()
        time.sleep(1)
        
        # 验证 Master 页面上的特有元素 (例如 Location 区域文本)
        location_locators = [
            ("Location文本", AppiumBy.XPATH, "//*[@text='Location']"),
            ("Pole按钮", AppiumBy.XPATH, "//*[@text='Pole']"),
            ("Monitor按钮", AppiumBy.XPATH, "//*[@text='Monitor']"),
            ("Bracket按钮", AppiumBy.XPATH, "//*[@text='Bracket']"),
        ]
        found_loc, desc = wait_for_any_element_safe(self.driver, location_locators, timeout=5)
        assert found_loc, "未能在 Master 页面找到 Location 标识，数据可能仍未加载完成"
        print(f"✅ 数据加载完成，成功看到 Master 页面内容: {desc}")
        
        # 切换回 Channel 页面
        print("🔙 切换回 Channel 页面...")
        channel_btn = wait_for_element_safe(self.driver, AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel", timeout=5)
        if channel_btn: channel_btn.click()
        time.sleep(1)
        
        # 退出参数调节页面，返回设备列表，为 Disconnect 测试做准备
        print("🔙 点击左上角返回按钮，退出参数调节页面...")
        back_btn = wait_for_element_safe(self.driver, AppiumBy.ID, "com.tonwel.cobalt:id/btn_edit_nav_back", timeout=5)
        if back_btn:
            back_btn.click()
            print("✅ 成功返回设备列表页面")
        else:
            print("⚠️ 未找到返回按钮 btn_edit_nav_back")
        time.sleep(2)

    def test_07_disconnect_and_restore(self):
        """测试断开连接并完全恢复环境 (Scan -> Connect -> Edit)"""
        print("\n" + "=" * 60)
        print("🔌 测试 Disconnect 按钮与环境恢复")
        print("=" * 60)
        
        # 1. 断开前检查有几个已连接设备卡片
        cards = self.driver.find_elements(AppiumBy.XPATH, "//android.widget.RelativeLayout[contains(@resource-id, 'layout_paired')]")
        card_count = len(cards)
        print(f"📊 当前有 {card_count} 个已连接设备卡片")
        
        # 2. 点击 Disconnect
        self.eq_page.click_disconnect()
        print("⏳ 必须给 App 留出至少 4 秒的硬等待时间，防止页面动画期间底层 DOM 缓存卡死...")

        
        # 3. 验证断开成功
        if card_count <= 1:
            print("🔍 只有一个设备，断开后应回到初始页，验证是否存在 Scan 按钮...")
            scan_locators = [
                ("Scan按钮框", AppiumBy.ID, "com.tonwel.cobalt:id/btn_scan"),
                ("Scan文本", AppiumBy.XPATH, "//*[@text='Scan']"),
            ]
            scan_btn, desc = wait_for_any_element_safe(self.driver, scan_locators, timeout=15)
            assert scan_btn, "未能回到带有 Scan 按钮的初始页面"
            print(f"✅ 成功回到初始页面 (找到: {desc})")
        else:
            print("🔄 有多个设备，断开后下拉刷新，验证 COBALT 12 卡片是否变回 Connect 状态...")
            self.base_page.swipe_down()
            time.sleep(2)
            # 找到 COBALT 12 的卡片，验证里面有 Connect
            connect_btn = wait_for_element_safe(self.driver, AppiumBy.XPATH, "//*[@text='COBALT 12']/..//*[@text='Connect']", timeout=5)
            if not connect_btn:
                # 尝试更宽泛的 xpath
                connect_btn = wait_for_element_safe(self.driver, AppiumBy.ID, "com.tonwel.cobalt:id/tv_available_device_connect", timeout=5)
            assert connect_btn, "未能发现未连接状态的 COBALT 12 卡片"
            print("✅ 成功发现退回可用状态的 COBALT 12 设备卡片")
        time.sleep(4)
        # 4. 执行状态恢复 (Re-Scan, Re-Connect, Click Edit)
        print("\n" + "=" * 60)
        print("🔄 开始环境恢复：动态侦测 (Scan / Connect / Edit)")
        print("=" * 60)
        
        # 精确匹配 COBALT 12 的 Edit 按钮
        edit_xpath = '//android.widget.RelativeLayout[contains(@resource-id, "layout_paired")][.//android.widget.TextView[@resource-id="com.tonwel.cobalt:id/tv_paired_device_name" and @text="COBALT 12"]]//*[@resource-id="com.tonwel.cobalt:id/btn_edit"]'
        
        locators = [
            ("Edit按钮", AppiumBy.XPATH, edit_xpath),
            ("Connect按钮", AppiumBy.XPATH, "//*[@text='Connect']"),
            ("Connect文本框", AppiumBy.ID, "com.tonwel.cobalt:id/tv_available_device_connect"),
            ("Scan按钮框", AppiumBy.ID, "com.tonwel.cobalt:id/btn_scan"),
            ("Scan文本", AppiumBy.XPATH, "//*[@text='Scan']"),
        ]
        
        reached_edit = False
        for step in range(5):
            print(f"\n⏳ [第 {step+1}/5 步] 扫描当前所处的页面状态...")
            element, desc = wait_for_any_element_safe(self.driver, locators, timeout=6)
            
            if not element:
                print("⚠️ 未找到任何已知状态元素，重试...")
                self.base_page.swipe_down()
                time.sleep(1)
                continue
                
            print(f"📍 当前处于状态: {desc}")
            
            if "Edit" in desc:
                print("✅ 检测到 Edit 按钮，说明设备已连接！")
                print("🖱️ 点击 Edit 进入参数调节界面...")
                try:
                    element.click()
                except:
                    # 如果原元素过期，重新尝试点击
                    self.eq_page.click_edit()
                time.sleep(8) # 粗略等待加载
                print("✅ 环境恢复完成！已准备好执行后续测试脚本。")
                reached_edit = True
                break
                
            elif "Connect" in desc:
                print("✅ 检测到 Connect 状态，准备执行连接流程...")
                connect_success = find_device_card_and_connect(self.driver, device_name="COBALT 12", timeout=30)
                if connect_success:
                    connected = monitor_logcat_for_connection(self.driver.capabilities.get("udid"), timeout=30)
                    assert connected, "恢复环境失败：未收到连接成功信号"
                    print("⏳ 等待重连后的页面稳定...")
                    time.sleep(2)
                    self.base_page.swipe_down()
                    time.sleep(1)
                else:
                    print("⚠️ 点击 Connect 失败，将在下个循环重试...")
                    
            elif "Scan" in desc:
                print("✅ 检测到 Scan 状态，执行扫描...")
                try:
                    element.click()
                    print("✅ 已点击 Scan")
                except Exception as e:
                    print(f"⚠️ 点击 Scan 失败: {e}")
                time.sleep(3) # 给扫描留出时间
                
        assert reached_edit, "恢复环境超时，未能达到 Edit 状态"

