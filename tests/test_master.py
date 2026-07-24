import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Master 页面之前，先点击底部导航栏进入 Master"""
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master").click()
    except Exception:
        pass
    time.sleep(1)

class TestMasterPage:
    
    # === Location (放置模式) ===
    def test_location_pole(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_location_pole()
        # 协议表: Location -> Func 0x10, Addr 0x06, Data 0x00
        found, packet = ble.wait_for_packet("40", "06", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Location Pole (40 06 01 00) 的数据包"

    def test_location_monitor(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_location_monitor()
        # 协议表: Location -> Func 0x10, Addr 0x06, Data 0x01
        found, packet = ble.wait_for_packet("40", "06", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Location Monitor (40 06 01 01) 的数据包"

    def test_location_bracket(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_location_bracket()
        # 协议表: Location -> Func 0x10, Addr 0x06, Data 0x02
        found, packet = ble.wait_for_packet("40", "06", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Location Bracket (40 06 01 02) 的数据包"

    # === Music Mode (音乐模式) ===
    def test_mode_normal(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_mode_normal()
        # 协议表: MODE -> Func 0x10, Addr 0x02, Data 0x00
        found, packet = ble.wait_for_packet("40", "02", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Mode Normal (40 02 01 00) 的数据包"

    def test_mode_live(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_mode_live()
        # 协议表: MODE -> Func 0x10, Addr 0x02, Data 0x01
        found, packet = ble.wait_for_packet("40", "02", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Mode Live (40 02 01 01) 的数据包"

    def test_mode_club(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_mode_club()
        # 协议表: MODE -> Func 0x10, Addr 0x02, Data 0x02
        found, packet = ble.wait_for_packet("40", "02", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Mode Club (40 02 01 02) 的数据包"

    def test_mode_speech(self, master_page, ble):
        base_count = len(ble.get_all_packets())
        master_page.click_mode_speech()
        # 协议表: MODE -> Func 0x10, Addr 0x02, Data 0x03
        found, packet = ble.wait_for_packet("40", "02", data_hex="03", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Mode Speech (40 02 01 03) 的数据包"

    # === Delay 滑块 ===
    @pytest.mark.parametrize("percentage", [0, 50, 100])
    def test_master_delay_slider(self, master_page, ble, percentage):
        base_count = len(ble.get_all_packets())
        # 拖动滑块
        master_page.drag_delay_random(percentage)
        time.sleep(1) # 等待UI刷新和发包
        
        # 读取UI上的Delay值 (e.g., '5.5m/x.xms')
        ui_val_str = master_page.get_delay_value()
        
        # 使用协议换算成期望的 Hex (Func 0x40, Addr 0x03)
        expected_data = ble.calculate_delay_hex(ui_val_str)
        
        found, packet = ble.wait_for_packet("40", "03", data_hex=expected_data, timeout=3.0, base_packet_count=base_count)
        assert found, f"UI值为 {ui_val_str}, 期望发出数据 {expected_data}，但未抓到匹配的包 (40 03)"

    # === HPF 滑块 ===
    @pytest.mark.parametrize("percentage", [0, 100])
    def test_master_hpf_slider(self, master_page, ble, percentage):
        base_count = len(ble.get_all_packets())
        master_page.drag_hpf_random(percentage)
        time.sleep(1)
        
        ui_val_str = master_page.get_hpf_value() # e.g., '20 Hz'
        try:
            hpf_val = int(ui_val_str.replace("Hz", "").strip())
            expected_data = f"{hpf_val:02X}" # 1 Byte
        except Exception:
            expected_data = None
            
        # 协议表: HPF -> Func 0x10, Addr 0x05
        found, packet = ble.wait_for_packet("40", "05", data_hex=expected_data, timeout=3.0, base_packet_count=base_count)
        assert found, f"UI值为 {ui_val_str}, 未抓到匹配的 HPF (40 05) 报文"
