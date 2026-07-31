# conftest.py
import pytest
import os
import sys
import io
import time
import subprocess
from appium import webdriver
from appium.options.android import UiAutomator2Options

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))
# Import our custom classes
from utils.ble_verifier import BLEVerifier
from pages.setting_page import SettingPage
from pages.master_page import MasterPage
from pages.channel_figure_page import ChannelFirstPage
from pages.channel_bt_page import ChannelBtPage
from pages.ducking_page import DuckingPage
from pages.scene_page import ScenePage
from pages.tws_page import TWSPage

def pytest_configure(config):
    report_dir = os.path.abspath("reports/html")
    log_dir = os.path.abspath("reports/logs")
    os.makedirs(report_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)
    html_path = os.path.join(report_dir, "test_report.html")
    config.option.htmlpath = html_path

def get_device_id():
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            return line.split('\t')[0].strip()
    return None

@pytest.fixture(scope="module")
def driver():
    """模块级 Appium Driver Fixture"""
    device_id = get_device_id()
    if not device_id:
        pytest.fail("未检测到连接的 Android 设备，请插入 USB 或连接 Wi-Fi ADB。")
    
    # 清理残留
    subprocess.run(f"adb -s {device_id} shell am force-stop io.appium.uiautomator2.server", shell=True, capture_output=True)
    time.sleep(1)
    
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = device_id
    options.udid = device_id
    options.automation_name = "UiAutomator2"
    options.no_reset = True
    options.auto_grant_permissions = True
    options.new_command_timeout = 180
    options.system_port = 0
    
    try:
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        driver.activate_app("com.tonwel.cobalt")
        time.sleep(3)  # 等待应用加载
        yield driver
    finally:
        if 'driver' in locals():
            driver.quit()

@pytest.fixture(scope="session")
def ble():
    """提供 BLE 验证工具"""
    return BLEVerifier()

# ================= PAGE OBJECT FIXTURES =================
@pytest.fixture(scope="module")
def setting_page(driver):
    return SettingPage(driver)

@pytest.fixture(scope="module")
def master_page(driver):
    return MasterPage(driver)

@pytest.fixture(scope="module")
def ch1_page(driver):
    return ChannelFirstPage(driver)

@pytest.fixture(scope="module")
def bt_page(driver):
    return ChannelBtPage(driver)

@pytest.fixture(scope="module")
def ducking_page(driver):
    return DuckingPage(driver)

@pytest.fixture(scope="module")
def scene_page(driver):
    return ScenePage(driver)

@pytest.fixture(scope="module")
def tws_page(driver):
    return TWSPage(driver)

def enter_edit_page(driver):
    """
    通用的快速进入 Edit 页面的辅助函数。
    用于在每次模块重启 APP 后，自动跳过 Scan/Connect 页面，直达 Edit 参数主页。
    """
    import time
    from appium.webdriver.common.appiumby import AppiumBy
    
    print("\n🚀 正在自动进入 Edit 参数主页...")
    start_time = time.time()
    while time.time() - start_time < 20:
        try:
            # 如果已经看到底部导航栏，说明已经在 Edit 页面内了
            if driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel"):
                print("   ✅ 已在参数主页")
                return True
            # 尝试找 Scan 按钮并点击
            scan_btns = driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/tv_available_device_scan")
            if scan_btns:
                print("   🖱️ 找到 Scan 按钮，点击扫描...")
                scan_btns[0].click()
                time.sleep(2)
                continue
            # 尝试找 Connect 按钮并点击
            connect_btns = driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/tv_available_device_connect")
            if connect_btns:
                print("   🖱️ 找到 Connect 按钮，点击连接...")
                connect_btns[0].click()
                time.sleep(2)
                continue
                
            # 尝试找 Edit 按钮并点击
            edit_btns = driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/btn_edit")
            if edit_btns:
                print("   🖱️ 找到 Edit 按钮，点击进入...")
                edit_btns[0].click()
                time.sleep(5)
                continue
                
        except Exception as e:
            pass
        time.sleep(1)
        
    print("   ❌ 自动进入 Edit 页面超时！")
    return False