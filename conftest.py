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

@pytest.fixture(scope="session")
def driver():
    """全局 Appium Driver Fixture"""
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
@pytest.fixture(scope="session")
def setting_page(driver):
    return SettingPage(driver)

@pytest.fixture(scope="session")
def master_page(driver):
    return MasterPage(driver)

@pytest.fixture(scope="session")
def ch1_page(driver):
    return ChannelFirstPage(driver)

@pytest.fixture(scope="session")
def bt_page(driver):
    return ChannelBtPage(driver)

@pytest.fixture(scope="session")
def ducking_page(driver):
    return DuckingPage(driver)

@pytest.fixture(scope="session")
def scene_page(driver):
    return ScenePage(driver)