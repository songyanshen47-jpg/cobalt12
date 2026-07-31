import pytest
import time
import random
from appium.webdriver.common.appiumby import AppiumBy

from pages.master_page import MasterPage
from pages.ducking_page import DuckingPage
from tests.normal_flow.test_00_scan import wait_for_element_safe


@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试前，先点击底部导航栏进入 Ducking"""
    from conftest import enter_edit_page
    enter_edit_page(driver)
    try:
        # 如果能找到 Ducking 标题，说明已经在该页面，直接返回
        if driver.find_elements(AppiumBy.ID, "com.tonwel.cobalt:id/tv_ducking"):
            print("\n   ✅ 检测到已经在 Ducking 页面，无需重复进入。")
            return
            
        master_page = MasterPage(driver)
        # 1. 切换到 Master 页面
        master_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master"))
        time.sleep(1)
        
        # 2. 智能滑动并点击 Ducking 菜单
        master_page.click_ducking_entrance()
    except Exception as e:
        print(f"进入 Ducking 页面失败: {e}")
    time.sleep(1)

def drag_and_verify(page, drag_func, get_val_func, percentage, expected_val_str, desc):
    """通用的拖动并验证极值方法，带有越界尝试"""
    print(f"\n   👉 测试 {desc} 到 {percentage}%")
    
    target = -10 if percentage == 0 else 110
    drag_func(target)
    time.sleep(1)
    
    def check_match(val, expected):
        v = val.replace(' ', '').lower()
        e = expected.replace(' ', '').lower()
        return e in v or v == e
        
    val = get_val_func()
    for _ in range(2):
        if check_match(val, expected_val_str):
            break
        drag_func(target)
        time.sleep(1)
        val = get_val_func()
        
    assert check_match(val, expected_val_str), f"{desc} 未达到预期值 {expected_val_str}，当前值为 {val}"
    
    print(f"   👉 尝试继续向同方向越界拖动...")
    drag_func(-30 if percentage == 0 else 130)
    time.sleep(1)
    val_after = get_val_func()
    assert check_match(val_after, expected_val_str), f"{desc} 越界拖动后值发生变化！预期保持 {expected_val_str}，实际变为 {val_after}"
    print(f"   ✅ {desc} 极值及防溢出测试通过 (保持在 {expected_val_str})")


class TestDuckingPage:
    
    def test_ducking_switch(self, ducking_page, ble):
        """测试 Ducking 总开关"""
        print(f"\n{'='*60}\n📱 测试 Ducking Switch 翻转\n{'='*60}")
        
        clicks = random.randint(3, 8)
        found_01 = False
        found_00 = False
        
        for i in range(clicks):
            print(f"\n   👉 第 {i+1} 次点击 Switch...")
            base_count = len(ble.get_all_packets())
            ducking_page.click_switch()
            
            # 协议表: Ducking Enable -> Func 0x40, Addr 0x07, Data 0x01(ON) or 0x00(OFF)
            start_time = time.time()
            found_data = None
            while time.time() - start_time < 3.0:
                packets = ble.get_all_packets()[base_count:]
                for p in reversed(packets):
                    # p is a string like "44400701019F59"
                    if len(p) >= 12 and p.startswith("44") and p.endswith("59"):
                        pkt_fc = p[2:4]
                        pkt_ac = p[4:6]
                        pkt_len = int(p[6:8], 16)
                        pkt_data = p[8:8 + (pkt_len * 2)]
                        
                        if pkt_fc == "40" and pkt_ac == "07":
                            if pkt_data in ["00", "01"]:
                                found_data = pkt_data
                                if pkt_data == "01": found_01 = True
                                if pkt_data == "00": found_00 = True
                                break
                if found_data:
                    break
                time.sleep(0.1)
                
            assert found_data, "未抓取到 Ducking Switch (40 07) 的数据包！"
            state_str = "开 (ON)" if found_data == "01" else "关 (OFF)"
            print(f"   ✅ 成功抓取 Switch 状态: {state_str} (Data: {found_data})")
            time.sleep(0.5)
            
        assert found_01 and found_00, "测试中未能完整覆盖 Switch 的【开】和【关】两种状态切换"

    def test_ducking_source_ch1(self, ducking_page, ble):
        """测试 Ducking Source -> CH1"""
        print(f"\n   👉 测试 Ducking Source -> CH1")
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch1()
        # 协议表: Ducking Source Select -> Func 0x40, Addr 0x08, Data 0x00
        found, packet = ble.wait_for_packet("40", "08", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Source CH1 (40 08 01 00) 的数据包"

    def test_ducking_source_ch2(self, ducking_page, ble):
        """测试 Ducking Source -> CH2"""
        print(f"\n   👉 测试 Ducking Source -> CH2")
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch2()
        # 协议表: Ducking Source Select -> Func 0x40, Addr 0x08, Data 0x01
        found, packet = ble.wait_for_packet("40", "08", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Source CH2 (40 08 01 01) 的数据包"

    def test_ducking_source_ch1_ch2(self, ducking_page, ble):
        """测试 Ducking Source -> CH1+CH2"""
        print(f"\n   👉 测试 Ducking Source -> CH1+CH2")
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch1_ch2()
        # 协议表: Ducking Source Select -> Func 0x40, Addr 0x08, Data 0x02
        found, packet = ble.wait_for_packet("40", "08", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未抓取到 Ducking Source CH1+CH2 (40 08 01 02) 的数据包"

    def test_ducking_threshold_slider(self, ducking_page, ble):
        """测试 Ducking Threshold 滑动"""
        print(f"\n{'='*60}\n📱 测试 Ducking Threshold 极值\n{'='*60}")
        drag_and_verify(ducking_page, ducking_page.drag_threshold_random, ducking_page.get_threshold_value, 0, "-70dB", "Threshold 下限")
        drag_and_verify(ducking_page, ducking_page.drag_threshold_random, ducking_page.get_threshold_value, 100, "0dB", "Threshold 上限")

    def test_ducking_range_slider(self, ducking_page, ble):
        """测试 Ducking Range 滑动"""
        print(f"\n{'='*60}\n📱 测试 Ducking Range 极值\n{'='*60}")
        drag_and_verify(ducking_page, ducking_page.drag_range_random, ducking_page.get_range_value, 0, "-70dB", "Range 下限")
        drag_and_verify(ducking_page, ducking_page.drag_range_random, ducking_page.get_range_value, 100, "0dB", "Range 上限")

    def test_ducking_release_slider(self, ducking_page, ble):
        """测试 Ducking Release 滑动"""
        print(f"\n{'='*60}\n📱 测试 Ducking Release 极值\n{'='*60}")
        drag_and_verify(ducking_page, ducking_page.drag_release_random, ducking_page.get_release_value, 0, "10ms", "Release 下限")
        drag_and_verify(ducking_page, ducking_page.drag_release_random, ducking_page.get_release_value, 100, "1000ms", "Release 上限")
        time.sleep(3)
        # 退出参数调节页面，返回设备列表，为 Disconnect 测试做准备
        print("🔙 点击左上角返回按钮，退出参数调节页面...")
        back_btn = wait_for_element_safe(ducking_page.driver, AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back", timeout=5)
        if back_btn:
            back_btn.click()
            print("✅ 成功返回主页面")
        else:
            print("⚠️ 未找到返回按钮 btn_cobalt_ducking_nav_back")
        time.sleep(2)
