import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy

from pages.master_page import MasterPage

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Ducking 页面之前，先点击底部导航栏进入 Master，再滑动并点击 Ducking 入口"""
    try:
        master_page = MasterPage(driver)
        
        # 1. 切换到 Master 页面 (此处使用底层的智能查找和点击)
        master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master"))
        time.sleep(1)
        
        # 2. 智能滑动并点击 Ducking 菜单
        master_page.click_ducking_entrance()
    except Exception as e:
        print(f"进入 Ducking 页面失败: {e}")
    time.sleep(1)

class TestDuckingPage:
    
    def test_ducking_switch(self, ducking_page, ble):
        """测试 Ducking 总开关"""
        base_count = len(ble.get_all_packets())
        ducking_page.click_switch()
        # 协议表: Ducking Enable -> Func 0x40, Addr 0x07, Data 0x00(Enable)/0xFF(Disable)
        found, packet = ble.wait_for_packet("40", "07", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Enable (40 07) 的数据包"

    def test_ducking_source_ch1(self, ducking_page, ble):
        """测试 Ducking Source -> CH1"""
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch1()
        # 协议表: Ducking Source Select -> Func 0x40, Addr 0x08, Data 0x00
        found, packet = ble.wait_for_packet("40", "08", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Source CH1 (40 08 01 00) 的数据包"

    def test_ducking_source_ch2(self, ducking_page, ble):
        """测试 Ducking Source -> CH2"""
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch2()
        # 协议表: Ducking Source Select -> Func 0x40, Addr 0x08, Data 0x01
        found, packet = ble.wait_for_packet("40", "08", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Source CH2 (40 08 01 01) 的数据包"

    def test_ducking_source_ch1_ch2(self, ducking_page, ble):
        """测试 Ducking Source -> CH1+CH2"""
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch1_ch2()
        # 协议表: Ducking Source Select -> Func 0x40, Addr 0x08, Data 0x02
        found, packet = ble.wait_for_packet("40", "08", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Source CH1+CH2 (40 08 01 02) 的数据包"

    @pytest.mark.parametrize("percentage", [0, 100])
    def test_ducking_threshold_slider(self, ducking_page, ble, percentage):
        """测试 Ducking Threshold 滑动"""
        base_count = len(ble.get_all_packets())
        ducking_page.drag_threshold_random(percentage)
        time.sleep(1)
        
        ui_val = ducking_page.get_threshold_value()
        expected_hex = ble.calculate_db_hex(ui_val)
        
        # 协议表: Ducking Threshold -> Func 0x40, Addr 0x09
        found, packet = ble.wait_for_packet("40", "09", data_hex=expected_hex, timeout=3.0, base_packet_count=base_count)
        assert found, f"UI Threshold 为 {ui_val}, 期望数据 {expected_hex}，未抓取到 (40 09) 的数据包"

    @pytest.mark.parametrize("percentage", [0, 100])
    def test_ducking_range_slider(self, ducking_page, ble, percentage):
        """测试 Ducking Range 滑动"""
        base_count = len(ble.get_all_packets())
        ducking_page.drag_range_random(percentage)
        time.sleep(1)
        
        ui_val = ducking_page.get_range_value()
        expected_hex = ble.calculate_db_hex(ui_val)
        
        # 协议表: Ducking Range -> Func 0x40, Addr 0x0A
        found, packet = ble.wait_for_packet("40", "0A", data_hex=expected_hex, timeout=3.0, base_packet_count=base_count)
        assert found, f"UI Range 为 {ui_val}, 期望数据 {expected_hex}，未抓取到 (40 0A) 的数据包"

    @pytest.mark.parametrize("percentage", [0, 100])
    def test_ducking_release_slider(self, ducking_page, ble, percentage):
        """测试 Ducking Release 滑动"""
        base_count = len(ble.get_all_packets())
        ducking_page.drag_release_random(percentage)
        time.sleep(1)
        
        ui_val = ducking_page.get_release_value() # e.g., '200 ms'
        try:
            ms_val = int(ui_val.replace("ms", "").strip())
            # Release 取值范围 10-1000，单位 ms。直接转换为 16 进制 (2 bytes)
            expected_hex = f"{ms_val:04X}"
        except Exception:
            expected_hex = None
            
        # 协议表: Ducking Release -> Func 0x40, Addr 0x0B
        found, packet = ble.wait_for_packet("40", "0B", data_hex=expected_hex, timeout=3.0, base_packet_count=base_count)
        assert found, f"UI Release 为 {ui_val}, 期望数据 {expected_hex}，未抓取到 (40 0B) 的数据包"
