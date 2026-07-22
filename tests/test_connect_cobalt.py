# tests/test_connect_cobalt.py
"""独立测试 - 连接COBALT12蓝牙设备"""

import pytest
import time
import os
from appium.webdriver.common.appiumby import AppiumBy
from pages.bluetooth_page import BluetoothPage
from utils.driver_manager import DriverManager
from utils.logger import log


class TestConnectCobalt:
    """连接COBALT12蓝牙设备测试"""

    @pytest.fixture(autouse=True)
    def setup(self):
        os.makedirs("reports/screenshots", exist_ok=True)
        log.info("=" * 60)
        log.info("开始连接COBALT12测试")
        log.info("=" * 60)
        self.driver = DriverManager().get_driver()
        self.bt_page = BluetoothPage(self.driver)
        yield
        DriverManager().quit_driver()

    def test_connect_cobalt12(self):
        """连接COBALT12设备"""
        target = "COBALT12"

        # 1. 打开设置
        self.driver.activate_app("com.android.settings")
        time.sleep(2)

        # 2. 进入蓝牙
        bt_item = self.driver.find_element(AppiumBy.XPATH, "//*[@text='蓝牙']")
        bt_item.click()
        time.sleep(3)

        # 3. 确保蓝牙开启
        if not self.bt_page.is_bluetooth_on():
            self.bt_page.toggle_bluetooth(True)
            time.sleep(3)

        # 4. 截图
        self.driver.save_screenshot("reports/screenshots/bt_page.png")
        log.info("📸 已截图蓝牙页面")

        # 5. 获取设备列表
        devices = self.bt_page.get_available_devices()
        log.info(f"找到 {len(devices)} 个设备")

        # 6. 查找COBALT12
        target_device = None
        for device in devices:
            if "COBALT" in device['name']:
                target_device = device
                log.info(f"🎯 找到目标设备: {device['name']}")
                break

        if not target_device:
            # 尝试滚动查找
            log.info("滚动查找COBALT12...")
            for i in range(3):
                self.bt_page.swipe_up()
                time.sleep(1)
                devices = self.bt_page.get_available_devices()
                for device in devices:
                    if "COBALT" in device['name']:
                        target_device = device
                        log.info(f"🎯 找到目标设备: {device['name']}")
                        break
                if target_device:
                    break

        if target_device:
            # 点击连接
            target_device['element'].click()
            log.info(f"✅ 已点击 {target_device['name']}")
            time.sleep(3)

            # 处理配对请求
            self._handle_pairing()

            # 验证连接
            self._verify_connection(target)
        else:
            log.error("❌ 未找到COBALT12设备")
            # 列出所有设备
            log.info("当前所有设备:")
            for d in devices:
                log.info(f"  - {d['name']}")

        self.driver.save_screenshot("reports/screenshots/final.png")
        log.info("✅ 测试完成")

    def _handle_pairing(self):
        """处理配对弹窗"""
        try:
            time.sleep(2)
            pair_btn = self.driver.find_element(AppiumBy.XPATH,
                                                "//*[@text='配对' or @text='确定' or @text='允许']")
            pair_btn.click()
            log.info("✅ 已确认配对")
            time.sleep(2)
        except:
            log.info("无需配对或已配对")

    def _verify_connection(self, device_name):
        """验证连接状态"""
        time.sleep(3)
        try:
            status = self.driver.find_element(AppiumBy.XPATH,
                                              f"//*[contains(@text, '{device_name}')]/following-sibling::*[contains(@text, '已连接')]")
            log.info(f"✅ {device_name} 已连接!")
            return True
        except:
            # 检查设备状态
            devices = self.bt_page.get_available_devices()
            for d in devices:
                if "COBALT" in d['name']:
                    log.info(f"设备状态: {d.get('status', '未知')}")
                    if '已连接' in d.get('status', ''):
                        log.info(f"✅ {device_name} 已连接!")
                        return True
            log.warning(f"⚠️ {device_name} 可能未连接")
            return False