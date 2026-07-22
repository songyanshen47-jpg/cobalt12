# tests/test_bluetooth.py
"""蓝牙自动化连接测试"""

import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy  # ← 添加这个导入
from pages.bluetooth_page import BluetoothPage
from utils.adb_helper import ADBHelper
from utils.driver_manager import DriverManager
from utils.logger import log
from config.device_config import DeviceConfig
import os
import subprocess
# 在测试方法中添加截图前确保目录存在
def _ensure_screenshot_dir(self):
    os.makedirs("reports/screenshots", exist_ok=True)


class TestBluetooth:
    """蓝牙测试类"""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """每个测试前后执行"""
        # Setup
        log.info("=" * 60)
        log.info("开始蓝牙测试")
        log.info("=" * 60)

        # 先清理设备上的UiAutomator2残留
        self._cleanup_uiautomator()

        self.driver = DriverManager().get_driver()
        self.adb = ADBHelper()
        self.bt_page = BluetoothPage(self.driver)

        self.driver.activate_app("com.android.settings")
        time.sleep(2)

        yield  # 测试执行

        # Teardown
        self._cleanup_driver()

    def _cleanup_uiautomator(self):
        """清理UiAutomator2残留进程"""
        try:
            # 强制停止UiAutomator2服务
            subprocess.run(
                "adb -s 8KE0219604011442 shell am force-stop io.appium.uiautomator2.server",
                shell=True, capture_output=True
            )
            subprocess.run(
                "adb -s 8KE0219604011442 shell am force-stop io.appium.uiautomator2.server.test",
                shell=True, capture_output=True
            )
            log.info("✅ 已清理UiAutomator2残留")
        except Exception as e:
            log.warning(f"清理UiAutomator2失败: {e}")

    def _cleanup_driver(self):
        """安全关闭驱动"""
        try:
            if self.driver:
                self.driver.quit()
                log.info("✅ 驱动已关闭")
        except Exception as e:
            log.warning(f"关闭驱动时出错: {e}")
        finally:
            self.driver = None
            # 等待设备恢复
            time.sleep(3)

    def test_open_bluetooth_settings(self):
        """测试打开蓝牙设置"""
        log.info("=== 测试：打开蓝牙设置 ===")

        # 点击蓝牙
        bt_item = self.bt_page.wait.until(
            lambda d: d.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        )
        bt_item.click()
        time.sleep(2)

        assert self.bt_page.is_bluetooth_page(), "未进入蓝牙设置页面"
        log.info("✅ 成功进入蓝牙设置页面")
        self.driver.save_screenshot("reports/screenshots/bluetooth_settings.png")

    def test_toggle_bluetooth(self):
        """测试开关蓝牙"""
        log.info("=== 测试：开关蓝牙 ===")

        # 进入蓝牙设置
        self.driver.activate_app("com.android.settings")
        time.sleep(1)
        bt_item = self.driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        bt_item.click()
        time.sleep(2)

        # 关闭蓝牙
        result = self.bt_page.toggle_bluetooth(False)
        assert result, "关闭蓝牙失败"

        # 验证关闭
        assert not self.bt_page.is_bluetooth_on(), "蓝牙应该已关闭"
        log.info("✅ 蓝牙已关闭")

        # 开启蓝牙
        result = self.bt_page.toggle_bluetooth(True)
        assert result, "开启蓝牙失败"

        # 验证开启
        assert self.bt_page.is_bluetooth_on(), "蓝牙应该已开启"
        log.info("✅ 蓝牙已开启")

    def test_scan_bluetooth_devices(self):
        """测试扫描蓝牙设备"""
        log.info("=== 测试：扫描蓝牙设备 ===")

        # 进入蓝牙设置
        self.driver.activate_app("com.android.settings")
        time.sleep(1)
        bt_item = self.driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        bt_item.click()
        time.sleep(2)

        # 确保蓝牙已开启
        if not self.bt_page.is_bluetooth_on():
            self.bt_page.toggle_bluetooth(True)
            time.sleep(2)

        # 扫描设备
        devices = self.bt_page.scan_devices(wait_seconds=8)

        log.info(f"扫描到 {len(devices)} 个设备:")
        for device in devices:
            log.info(f"  - {device['name']} ({device.get('status', '未配对')})")

        # 查找COBALT12
        target_found = False
        for device in devices:
            if "COBALT12" in device['name'] or "COBALT" in device['name']:
                target_found = True
                log.info(f"🎯 找到目标设备: {device['name']}")
                break

        if target_found:
            log.info("✅ 目标设备 COBALT12 已在扫描列表中")
        else:
            log.warning("⚠️ 未找到 COBALT12，可能未开启或距离太远")

    def test_connect_cobalt12(self):
        """测试连接 COBALT12 蓝牙设备"""
        log.info("=== 测试：连接 COBALT12 ===")

        target_device = "COBALT12"

        # 进入蓝牙设置
        self.driver.activate_app("com.android.settings")
        time.sleep(1)
        bt_item = self.driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        bt_item.click()
        time.sleep(2)

        # 确保蓝牙已开启
        if not self.bt_page.is_bluetooth_on():
            self.bt_page.toggle_bluetooth(True)
            time.sleep(2)

        # 扫描设备
        log.info(f"扫描目标设备: {target_device}")
        self.bt_page.scan_devices(wait_seconds=5)

        # 连接设备
        result = self.bt_page.connect_device(target_device)

        if result:
            log.info(f"✅ 成功连接到 {target_device}")
            self.driver.save_screenshot("reports/screenshots/cobalt12_connected.png")
        else:
            log.warning(f"⚠️ 未能连接到 {target_device}")
            # 列出当前可用设备供调试
            devices = self.bt_page.get_available_devices()
            log.info("当前可用设备:")
            for d in devices:
                log.info(f"  - {d['name']} ({d.get('status', '未知')})")

        # 验证连接
        connected = self.bt_page.get_connected_device()
        log.info(f"当前连接设备: {connected or '无'}")

    def test_cobalt12_connection_status(self):
        """测试 COBALT12 连接状态验证"""
        log.info("=== 测试：COBALT12 连接状态 ===")

        # 进入蓝牙设置
        self.driver.activate_app("com.android.settings")
        time.sleep(1)
        bt_item = self.driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        bt_item.click()
        time.sleep(2)

        # 获取设备列表
        devices = self.bt_page.get_available_devices()

        # 查找COBALT12
        cobalt_found = False
        for device in devices:
            if "COBALT" in device['name']:
                cobalt_found = True
                log.info(f"设备: {device['name']}")
                log.info(f"状态: {device.get('status', '未知')}")

                if '已连接' in device.get('status', ''):
                    log.info("✅ COBALT12 已连接")
                elif '已配对' in device.get('status', ''):
                    log.info("📌 COBALT12 已配对但未连接")
                else:
                    log.info("📌 COBALT12 未配对")
                break

        if not cobalt_found:
            log.warning("❌ 未找到 COBALT12 设备")

        # 通过ADB验证
        connected = self.adb.get_connected_device()
        log.info(f"ADB连接状态: {connected or '无'}")

    def test_full_bluetooth_workflow(self):
        """完整的蓝牙测试工作流"""
        log.info("=== 测试：完整蓝牙工作流 ===")

        target_device = "COBALT12"

        # 1. 打开设置
        log.info("步骤1: 打开蓝牙设置")
        self.driver.activate_app("com.android.settings")
        time.sleep(1)
        bt_item = self.driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        bt_item.click()
        time.sleep(2)
        assert self.bt_page.is_bluetooth_page()
        log.info("✅ 已进入蓝牙设置")

        # 2. 开启蓝牙
        log.info("步骤2: 开启蓝牙")
        if not self.bt_page.is_bluetooth_on():
            self.bt_page.toggle_bluetooth(True)
            time.sleep(2)
        assert self.bt_page.is_bluetooth_on()
        log.info("✅ 蓝牙已开启")

        # 3. 扫描设备
        log.info("步骤3: 扫描设备")
        devices = self.bt_page.scan_devices(wait_seconds=5)
        log.info(f"✅ 扫描到 {len(devices)} 个设备")

        # 4. 连接COBALT12
        log.info(f"步骤4: 连接 {target_device}")
        result = self.bt_page.connect_device(target_device)

        if result:
            log.info(f"✅ 成功连接 {target_device}")
        else:
            log.warning(f"⚠️ 连接 {target_device} 失败")

        # 5. 验证连接
        log.info("步骤5: 验证连接")
        connected = self.bt_page.get_connected_device()
        log.info(f"当前连接: {connected or '无'}")

        # 6. 截图
        self.driver.save_screenshot("reports/screenshots/workflow_complete.png")
        log.info("✅ 工作流完成")