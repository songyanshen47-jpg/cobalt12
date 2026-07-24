import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Channel 页面之前，先点击底部导航栏进入 Channel，并选定 CH1"""
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel").click()
        time.sleep(1)
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ch1").click()
    except Exception:
        pass
    time.sleep(1)

class TestChannel1Page:
    
    def test_ch1_mute_toggle(self, ch1_page, ble):
        """测试 CH1 静音切换"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_channel_volume_mute()
        
        # 协议表: Func 0x20, Addr 0x02, Data 0xFF (Mute) 或 0x00 (Unmute)
        # 捕获任意一包即可
        found, packet = ble.wait_for_packet("20", "02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 Mute (20 02) 的数据包"

    @pytest.mark.parametrize("percentage", [0, 100])
    def test_ch1_volume_slider(self, ch1_page, ble, percentage):
        """测试 CH1 音量滑动"""
        base_count = len(ble.get_all_packets())
        ch1_page.drag_channel_volume_random(percentage)
        time.sleep(1)
        
        ui_val = ch1_page.get_channel_volume_value()
        expected_hex = ble.calculate_db_hex(ui_val)
        
        # 协议表: Func 0x20, Addr 0x01
        found, packet = ble.wait_for_packet("20", "01", data_hex=expected_hex, timeout=3.0, base_packet_count=base_count)
        assert found, f"UI音量为 {ui_val}, 期望数据 {expected_hex}，未抓取到 CH1 Volume (20 01) 的数据包"

    def test_ch1_eq_enable(self, ch1_page, ble):
        """测试 CH1 EQ 总开关"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_on_off()
        # Func 0x20, Addr 0x03
        found, packet = ble.wait_for_packet("20", "03", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 EQ Enable (20 03) 的数据包"

    def test_ch1_preset_custom(self, ch1_page, ble):
        """测试 CH1 预设模式: Custom"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_mode_custom()
        # Func 0x20, Addr 0x04, Data 0x00
        found, packet = ble.wait_for_packet("20", "04", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 Preset Custom (20 04 01 00) 的数据包"

    def test_ch1_preset_line(self, ch1_page, ble):
        """测试 CH1 预设模式: Line"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_mode_line()
        # Func 0x20, Addr 0x04, Data 0x01
        found, packet = ble.wait_for_packet("20", "04", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 Preset Line (20 04 01 01) 的数据包"

    def test_ch1_preset_vocal(self, ch1_page, ble):
        """测试 CH1 预设模式: Vocal"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_mode_vocal()
        # Func 0x20, Addr 0x04, Data 0x02
        found, packet = ble.wait_for_packet("20", "04", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 Preset Vocal (20 04 01 02) 的数据包"

    def test_ch1_lc_enable(self, ch1_page, ble):
        """测试 CH1 LC 开关"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_point_lc_toggle()
        # Func 0x20, Addr 0x08
        found, packet = ble.wait_for_packet("20", "08", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 LC Enable (20 08) 的数据包"

    def test_ch1_point_1_enable(self, ch1_page, ble):
        """测试 CH1 EQ频段1 开关"""
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_point_1_toggle()
        # Func 0x20, Addr 0x0B
        found, packet = ble.wait_for_packet("20", "0B", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 CH1 Point 1 Enable (20 0B) 的数据包"
