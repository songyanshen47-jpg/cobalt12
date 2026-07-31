import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy
from conftest import enter_edit_page

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Setting 页面之前，先点击底部导航栏进入 Setting"""
    enter_edit_page(driver)
    # 点击底部导航栏的 Setting 按钮
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_setting").click()
    except Exception:
        pass
    time.sleep(1)

@pytest.fixture(scope="class", params=[
    ("Primary", "10"),
    ("Secondary", "11")
])
def setting_params(request):
    return request.param

@pytest.mark.usefixtures("setting_params")
class TestTwsMonoSettingPage:
    
    def test_setting_all_parameters(self, setting_page, ble, setting_params):
        """测试 Setting 页面内的所有参数"""
        tws_target, fc = setting_params
        
        print(f"\n{'='*60}\n📱 开始测试 Setting 所有参数 ({tws_target})\n{'='*60}")
        
        # 1. 切换到对应的 Setting 标签 (Primary / Secondary)
        if tws_target == "Primary":
            setting_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_primary"))
        else:
            setting_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_secondary"))
        time.sleep(1)
        
        # ---------------------------------------------------------
        # 测试 Auto Dim
        # ---------------------------------------------------------
        print(f"\n   👉 测试 Auto Dim 切换")
        base_count = len(ble.get_all_packets())
        setting_page.click_auto_dim_switch()
        found, packet = ble.wait_for_packet(fc, "06", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Auto Dim ({fc} 06) 的蓝牙数据包"

        # ---------------------------------------------------------
        # 测试 Front LED
        # ---------------------------------------------------------
        print(f"\n   👉 测试 Front LED -> On")
        base_count = len(ble.get_all_packets())
        setting_page.click_front_led_on()
        found, packet = ble.wait_for_packet(fc, "04", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Front LED ON ({fc} 04 01 00) 的数据包"

        print(f"\n   👉 测试 Front LED -> Off")
        base_count = len(ble.get_all_packets())
        setting_page.click_front_led_off()
        found, packet = ble.wait_for_packet(fc, "04", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Front LED OFF ({fc} 04 01 01) 的数据包"

        print(f"\n   👉 测试 Front LED -> Limit")
        base_count = len(ble.get_all_packets())
        setting_page.click_front_led_limit()
        found, packet = ble.wait_for_packet(fc, "04", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Front LED LIMIT ({fc} 04 01 02) 的数据包"

        # ---------------------------------------------------------
        # 测试 Output Mode
        # ---------------------------------------------------------
        print(f"\n   👉 测试 Output Mode -> Mixout")
        base_count = len(ble.get_all_packets())
        setting_page.click_output_mode_mixout()
        found, packet = ble.wait_for_packet(fc, "05", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Output Mode Mixout ({fc} 05 01 00) 的数据包"

        print(f"\n   👉 测试 Output Mode -> Linkout")
        base_count = len(ble.get_all_packets())
        setting_page.click_output_mode_linkout()
        found, packet = ble.wait_for_packet(fc, "05", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Output Mode Linkout ({fc} 05 01 01) 的数据包"

        # ---------------------------------------------------------
        # 测试 固件版本读取
        # ---------------------------------------------------------
        print(f"\n   👉 测试固件版本读取 (UI)")
        ver = setting_page.get_firmware_version_msg()
        assert ver and "Ver" in ver, f"固件版本读取异常: {ver}"
        print(f"      成功读取版本: {ver}")
