import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy
from conftest import enter_edit_page

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Setting 页面之前，先点击底部导航栏进入 Setting"""
    enter_edit_page(driver)
    # 假设底部导航栏有一个统一的 Setting 按钮 ID
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_setting").click()
    except Exception:
        pass
    time.sleep(1)

class TestSettingPage:
    
    def test_auto_dim_toggle(self, setting_page, ble):
        """测试 Auto Dim 切换并验证底层蓝牙发包"""
        base_count = len(ble.get_all_packets())
        setting_page.click_auto_dim_switch()
        
        # 协议表: Func: 0x10, Addr: 0x06, Data: 0x00(Enable) or 0x01(Disable)
        # 我们不知道它是从开到关还是从关到开，所以只要抓到符合 10 06 的包即认为触发成功
        found, packet = ble.wait_for_packet("10", "06", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Auto Dim (10 06) 的蓝牙数据包"
        
    def test_front_led_on(self, setting_page, ble):
        """测试 Front LED -> On"""
        base_count = len(ble.get_all_packets())
        setting_page.click_front_led_on()
        
        # 协议表: Func: 0x10, Addr: 0x04, Data: 0x00 (ON)
        found, packet = ble.wait_for_packet("10", "04", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Front LED ON (10 04 01 00) 的数据包"

    def test_front_led_off(self, setting_page, ble):
        """测试 Front LED -> Off"""
        base_count = len(ble.get_all_packets())
        setting_page.click_front_led_off()
        
        # 协议表: Func: 0x10, Addr: 0x04, Data: 0x01 (OFF)
        found, packet = ble.wait_for_packet("10", "04", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Front LED OFF (10 04 01 01) 的数据包"

    def test_front_led_limit(self, setting_page, ble):
        """测试 Front LED -> Limit"""
        base_count = len(ble.get_all_packets())
        setting_page.click_front_led_limit()
        
        # 协议表: Func: 0x10, Addr: 0x04, Data: 0x02 (LIMIT)
        found, packet = ble.wait_for_packet("10", "04", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Front LED LIMIT (10 04 01 02) 的数据包"

    def test_output_mode_mixout(self, setting_page, ble):
        """测试 Output Mode -> Mixout"""
        base_count = len(ble.get_all_packets())
        setting_page.click_output_mode_mixout()
        
        # 协议表: Func: 0x10, Addr: 0x05, Data: 0x00
        found, packet = ble.wait_for_packet("10", "05", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Output Mode Mixout (10 05 01 00) 的数据包"

    def test_output_mode_linkout(self, setting_page, ble):
        """测试 Output Mode -> Linkout"""
        base_count = len(ble.get_all_packets())
        setting_page.click_output_mode_linkout()
        
        # 协议表: Func: 0x10, Addr: 0x05, Data: 0xFF
        found, packet = ble.wait_for_packet("10", "05", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Output Mode Linkout (10 05 01 01) 的数据包"

    def test_firmware_version_read(self, setting_page):
        """测试固件版本读取 (UI)"""
        ver = setting_page.get_firmware_version_msg()
        assert ver and "Ver" in ver, f"固件版本读取异常: {ver}"
