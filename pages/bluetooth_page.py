# pages/bluetooth_page.py
"""蓝牙设置页面对象 - 华为/荣耀手机适配版"""

from base.base_page import BasePage
from appium.webdriver.common.appiumby import AppiumBy
from utils.logger import log
import time


class BluetoothPage(BasePage):
    """蓝牙设置页面"""

    # ===== 华为/荣耀手机通用定位器 =====

    # 蓝牙开关 - 华为/荣耀
    BT_SWITCH = (AppiumBy.ID, "com.android.settings:id/switch_widget")
    BT_SWITCH_ALT = (AppiumBy.XPATH, "//android.widget.Switch")

    # 蓝牙页面标题
    BT_TITLE = (AppiumBy.XPATH, "//*[@text='蓝牙']")

    # 设备列表 - 华为/荣耀
    DEVICE_ITEM = (AppiumBy.ID, "com.android.settings:id/device_item")
    DEVICE_NAME_TEXT = (AppiumBy.ID, "com.android.settings:id/device_name")
    DEVICE_STATUS_TEXT = (AppiumBy.ID, "com.android.settings:id/device_status")

    # 已配对设备区域
    PAIRED_DEVICES = (AppiumBy.XPATH,
                      "//*[@text='已配对设备']/following-sibling::*[1]//*[contains(@resource-id, 'device')]")

    # 可用设备区域
    AVAILABLE_DEVICES = (AppiumBy.XPATH,
                         "//*[@text='可用设备']/following-sibling::*[1]//*[contains(@resource-id, 'device')]")

    # 扫描按钮
    SCAN_BUTTON = (AppiumBy.XPATH, "//*[@text='扫描' or @text='刷新']")

    # ===== 连接状态 =====
    CONNECTED_STATUS = "已连接"
    CONNECTING_STATUS = "连接中"
    PAIRED_STATUS = "已配对"

    # ===== 动态定位器 =====
    @staticmethod
    def device_by_name(name):
        """根据设备名称定位"""
        return (AppiumBy.XPATH, f"//*[@text='{name}']")

    @staticmethod
    def device_by_name_contains(name):
        """根据设备名称部分匹配"""
        return (AppiumBy.XPATH, f"//*[contains(@text, '{name}')]")

    @staticmethod
    def device_status_by_name(name):
        """获取设备状态"""
        return (AppiumBy.XPATH,
                f"//*[@text='{name}']/following-sibling::*[contains(@text, '已连接') or contains(@text, '已配对')]")

    def __init__(self, driver):
        super().__init__(driver)
        self._current_device_name = None

    # ========== 页面验证 ==========

    def is_bluetooth_page(self):
        """判断是否在蓝牙页面"""
        return self.is_element_present(self.BT_TITLE, timeout=5)

    def wait_for_bluetooth_page(self, timeout=10):
        """等待蓝牙页面加载"""
        self.wait.until(lambda d: self.is_bluetooth_page())
        log.info("✅ 已进入蓝牙设置页面")
        return self

    # ========== 蓝牙开关 ==========

    def toggle_bluetooth(self, enable=True):
        """开关蓝牙"""
        log.info(f"设置蓝牙状态: {'开启' if enable else '关闭'}")
        try:
            # 获取当前状态
            switch = self.find_element(self.BT_SWITCH, timeout=5)
            current_state = switch.get_attribute("checked")

            if (enable and current_state == "false") or (not enable and current_state == "true"):
                switch.click()
                log.info(f"✅ 蓝牙已{'开启' if enable else '关闭'}")
                time.sleep(3)
                return True
            else:
                log.info(f"蓝牙已是目标状态: {'开启' if enable else '关闭'}")
                return True

        except Exception as e:
            log.error(f"切换蓝牙失败: {e}")
            return False

    def is_bluetooth_on(self):
        """检查蓝牙是否开启"""
        try:
            # 方法1：通过UI开关
            switch = self.find_element(self.BT_SWITCH, timeout=5)
            return switch.get_attribute("checked") == "true"
        except:
            try:
                # 方法2：通过ADB
                import subprocess
                result = subprocess.run(
                    f"adb -s 8KE0219604011442 shell settings get global bluetooth_on",
                    shell=True, capture_output=True, text=True
                )
                return result.stdout.strip() == "1"
            except:
                return False

    # ========== 设备扫描 ==========

    def scan_devices(self, wait_seconds=5):
        """扫描蓝牙设备"""
        log.info("开始扫描蓝牙设备...")
        try:
            # 尝试点击扫描按钮
            if self.is_element_present(self.SCAN_BUTTON, timeout=3):
                self.click(self.SCAN_BUTTON)
                log.info("✅ 点击扫描按钮")
            else:
                # 某些手机下拉刷新
                self.swipe_down(duration=300)
                log.info("✅ 下拉刷新扫描")

            log.info(f"等待 {wait_seconds} 秒完成扫描...")
            time.sleep(wait_seconds)
            return self.get_available_devices()

        except Exception as e:
            log.error(f"扫描失败: {e}")
            return []

        # pages/bluetooth_page.py - 更新设备定位部分

        # pages/bluetooth_page.py - 替换 get_available_devices 方法

    def get_available_devices(self):
        """获取可用设备列表 - 简化版，避免复杂XPath"""
        devices = []
        try:
            # 方法1：通过resource-id定位（最快）
            device_xpaths = [
                "//*[contains(@resource-id, 'device_name')]",
                "//*[contains(@resource-id, 'bt_device_name')]",
                "//*[contains(@resource-id, 'name') and @clickable='true']",
            ]

            found_elements = []
            for xpath in device_xpaths:
                try:
                    elements = self.driver.find_elements(AppiumBy.XPATH, xpath)
                    if elements:
                        found_elements = elements
                        log.info(f"通过XPath找到 {len(elements)} 个元素: {xpath}")
                        break
                except Exception as e:
                    log.debug(f"XPath尝试失败: {xpath}, {e}")
                    continue

            # 方法2：如果方法1没找到，用CLASS_NAME
            if not found_elements:
                try:
                    found_elements = self.driver.find_elements(
                        AppiumBy.CLASS_NAME, "android.widget.TextView"
                    )
                    log.info(f"通过CLASS_NAME找到 {len(found_elements)} 个元素")
                except:
                    pass

            # 方法3：如果还没找到，尝试获取所有可点击元素（限制数量）
            if not found_elements:
                try:
                    # 只取前30个，避免超时
                    all_elements = self.driver.find_elements(
                        AppiumBy.XPATH, "//*[@clickable='true']"
                    )[:30]
                    found_elements = all_elements
                    log.info(f"通过可点击元素找到 {len(found_elements)} 个元素")
                except:
                    pass

            # 解析设备名称
            for elem in found_elements:
                try:
                    name = elem.text or elem.get_attribute("text") or elem.get_attribute("content-desc")
                    if not name or len(name) < 2:
                        continue

                    # 过滤掉常见的非设备名称
                    skip_words = ['蓝牙', '可用设备', '已配对的设备', '扫描', '刷新', '设置', '返回', '搜索']
                    if name in skip_words:
                        continue

                    # 获取状态
                    status = ""
                    try:
                        # 检查同级元素是否有状态
                        parent = elem.find_element(AppiumBy.XPATH, "./..")
                        status_elems = parent.find_elements(AppiumBy.XPATH,
                                                            ".//*[contains(@text, '已连接') or contains(@text, '已配对') or contains(@text, '连接中')]")
                        if status_elems:
                            status = status_elems[0].text
                    except:
                        pass

                    devices.append({
                        'name': name,
                        'status': status,
                        'element': elem
                    })
                except:
                    continue

            log.info(f"找到 {len(devices)} 个蓝牙设备")
            for d in devices[:10]:  # 只打印前10个
                log.info(f"  - {d['name']} ({d.get('status', '未配对')})")

            return devices

        except Exception as e:
            log.error(f"获取设备列表失败: {e}")
            return []

    def find_device(self, device_name):
        """查找指定设备"""
        log.info(f"查找设备: {device_name}")

        # 获取所有设备
        devices = self.get_available_devices()

        # 精确匹配
        for device in devices:
            if device['name'] == device_name or device_name in device['name']:
                log.info(f"✅ 找到设备: {device['name']}")
                return device

        log.warning(f"❌ 未找到设备: {device_name}")
        return None

    # ========== 设备连接 ==========

    def connect_device(self, device_name):
        """连接指定蓝牙设备"""
        log.info(f"🔵 正在连接蓝牙设备: {device_name}")

        try:
            # 查找设备
            device = self.find_device(device_name)
            if not device:
                log.warning(f"设备 {device_name} 不在列表中，尝试扫描...")
                self.scan_devices(wait_seconds=5)
                device = self.find_device(device_name)
                if not device:
                    log.error(f"❌ 未找到设备: {device_name}")
                    return False

            # 点击设备
            log.info(f"点击设备: {device['name']}")
            device['element'].click()
            time.sleep(2)

            # 处理配对请求
            self._handle_pairing_request()

            # 等待连接完成
            time.sleep(3)

            # 验证连接
            if self._verify_connection(device_name):
                log.info(f"✅ 成功连接到: {device_name}")
                self._current_device_name = device_name
                return True

            log.warning(f"⚠️ 设备 {device_name} 可能未连接成功")
            return False

        except Exception as e:
            log.error(f"连接设备失败: {e}")
            return False

    def _handle_pairing_request(self):
        """处理配对请求弹窗"""
        try:
            time.sleep(1)

            # 查找配对相关按钮
            pair_buttons = [
                (AppiumBy.XPATH, "//*[@text='配对' or @text='确定' or @text='允许' or @text='是']"),
                (AppiumBy.ID, "android:id/button1"),
                (AppiumBy.XPATH, "//android.widget.Button[@text='配对']"),
                (AppiumBy.XPATH, "//android.widget.Button[@text='确定']"),
            ]

            for by, value in pair_buttons:
                try:
                    btn = self.driver.find_element(by, value)
                    if btn.is_displayed():
                        btn.click()
                        log.info("✅ 已确认配对请求")
                        time.sleep(2)
                        return True
                except:
                    continue

            # 检查PIN码输入
            try:
                pin_inputs = [
                    (AppiumBy.ID, "android:id/pin_entry"),
                    (AppiumBy.ID, "android:id/passwordEntry"),
                    (AppiumBy.CLASS_NAME, "android.widget.EditText"),
                ]
                for by, value in pin_inputs:
                    try:
                        pin_input = self.driver.find_element(by, value)
                        if pin_input.is_displayed():
                            pin_input.send_keys("0000")
                            log.info("✅ 已输入PIN码: 0000")

                            # 点击确认
                            confirm = self.driver.find_element(AppiumBy.ID, "android:id/button1")
                            confirm.click()
                            time.sleep(2)
                            return True
                    except:
                        continue
            except:
                pass

            return False

        except Exception as e:
            log.warning(f"处理配对请求时出错: {e}")
            return False

    def _verify_connection(self, device_name):
        """验证是否已连接"""
        try:
            time.sleep(2)

            # 方法1：检查设备状态
            devices = self.get_available_devices()
            for device in devices:
                if device['name'] == device_name or device_name in device['name']:
                    if '已连接' in device['status']:
                        log.info(f"✅ 设备 {device_name} 状态: {device['status']}")
                        return True

            # 方法2：检查UI上的连接状态
            status_xpath = f"//*[contains(@text, '{device_name}')]/following-sibling::*[contains(@text, '已连接')]"
            if self.is_element_present((AppiumBy.XPATH, status_xpath), timeout=3):
                return True

            # 方法3：通过ADB检查
            import subprocess
            result = subprocess.run(
                f"adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr Connected",
                shell=True, capture_output=True, text=True
            )
            if device_name in result.stdout:
                log.info(f"✅ ADB确认设备已连接")
                return True

            return False

        except Exception as e:
            log.error(f"验证连接失败: {e}")
            return False

    def get_connected_device(self):
        """获取已连接的设备名称"""
        try:
            # 通过UI
            devices = self.get_available_devices()
            for device in devices:
                if '已连接' in device.get('status', ''):
                    return device['name']

            # 通过ADB
            import subprocess
            result = subprocess.run(
                f"adb -s 8KE0219604011442 shell dumpsys bluetooth_manager | findstr Connected",
                shell=True, capture_output=True, text=True
            )
            if result.stdout:
                import re
                match = re.search(r'name:\s*(\S+)', result.stdout)
                if match:
                    return match.group(1)

            return None

        except Exception as e:
            log.error(f"获取已连接设备失败: {e}")
            return None

    # ========== 断开连接 ==========

    def disconnect_device(self, device_name=None):
        """断开蓝牙设备"""
        if not device_name:
            device_name = self.get_connected_device()

        if not device_name:
            log.warning("没有已连接的设备")
            return False

        log.info(f"断开蓝牙设备: {device_name}")

        try:
            # 点击设备进入详情
            device = self.find_device(device_name)
            if device:
                device['element'].click()
                time.sleep(1)

            # 查找断开连接按钮
            disconnect_buttons = [
                (AppiumBy.XPATH, "//*[@text='断开连接' or @text='断开']"),
                (AppiumBy.ID, "android:id/button2"),
                (AppiumBy.XPATH, "//*[contains(@text, '取消配对')]"),
                (AppiumBy.XPATH, "//android.widget.Button[@text='断开']"),
            ]

            for by, value in disconnect_buttons:
                try:
                    btn = self.driver.find_element(by, value)
                    if btn.is_displayed():
                        btn.click()
                        log.info("✅ 已断开连接")
                        time.sleep(2)
                        return True
                except:
                    continue

            log.warning("未找到断开连接按钮")
            return False

        except Exception as e:
            log.error(f"断开连接失败: {e}")
            return False