import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy

def drag_and_verify(page, drag_func, get_val_func, target, max_val, desc):
    """
    通用拖动与验证逻辑
    """
    print(f"\n   👉 将 {desc} 拖动到 {target}% 的物理位置")
    drag_func(target)
    time.sleep(2)
    
    # 因为存在跳字，只取最后一次读取的值
    for _ in range(3):
        print("   读取值...")
        time.sleep(0.5)
        
    assert get_val_func() == max_val, f"{desc} 未达到预期极值 {max_val}"

@pytest.fixture(scope="class", params=[
    ("Primary", "40"),
    ("Secondary", "41")
])
def ducking_params(request):
    return request.param

@pytest.mark.usefixtures("ducking_params")
class TestTwsMonoDuckingPage:
    
    def test_ducking_all_parameters(self, ducking_page, ble, ducking_params):
        """测试 Ducking 页面内的所有参数"""
        tws_target, fc = ducking_params
        
        print(f"\n{'='*60}\n📱 开始测试 Ducking 所有参数 ({tws_target})\n{'='*60}")
        
        # 1. 切换到对应的 Master 标签，然后进入 Ducking
        if tws_target == "Primary":
            ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_primary"))
        else:
            ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_secondary"))
        time.sleep(1)
        
        # 点击进入 Ducking 页面
        ducking_page.click((AppiumBy.ID, "com.tonwel.cobalt:id/layout_cobalt_master_ducking"))
        time.sleep(2)
        
        # ---------------------------------------------------------
        # 测试 Switch
        # ---------------------------------------------------------
        print(f"\n   👉 测试 Ducking Switch 翻转")
        import random
        clicks = random.randint(3, 5)
        found_01 = False
        found_00 = False
        
        for i in range(clicks):
            print(f"      第 {i+1} 次点击 Switch...")
            base_count = len(ble.get_all_packets())
            ducking_page.click_switch()
            
            # 协议：Ducking Enable -> Func 0x40, Addr 0x07, Data 0x01(ON) or 0x00(OFF)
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
                        
                        if pkt_fc == fc and pkt_ac == "07":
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
            print(f"      成功抓取 Switch 状态: {state_str} (Data: {found_data})")
            time.sleep(0.5)
            
        assert found_01 and found_00, "测试中未能完整覆盖 Switch 的【开】和【关】两种状态切换"

        # ---------------------------------------------------------
        # 测试 Source
        # ---------------------------------------------------------
        print(f"\n   👉 测试 Ducking Source -> CH1")
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch1()
        found, packet = ble.wait_for_packet(fc, "08", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Ducking Source CH1 ({fc} 08 01 00) 的数据包"

        print(f"\n   👉 测试 Ducking Source -> CH2")
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch2()
        found, packet = ble.wait_for_packet(fc, "08", data_hex="01", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Ducking Source CH2 ({fc} 08 01 01) 的数据包"

        print(f"\n   👉 测试 Ducking Source -> CH1+CH2")
        base_count = len(ble.get_all_packets())
        ducking_page.click_source_ch1_ch2()
        found, packet = ble.wait_for_packet(fc, "08", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 Ducking Source CH1+CH2 ({fc} 08 01 02) 的数据包"

        # ---------------------------------------------------------
        # 测试 滑动条 (Threshold, Range, Release)
        # ---------------------------------------------------------
        print(f"\n   👉 测试 Ducking Threshold 极值")
        drag_and_verify(ducking_page, ducking_page.drag_threshold_random, ducking_page.get_threshold_value, 0, "-70 dB", "Threshold 下限")
        drag_and_verify(ducking_page, ducking_page.drag_threshold_random, ducking_page.get_threshold_value, 100, "0 dB", "Threshold 上限")

        print(f"\n   👉 测试 Ducking Range 极值")
        drag_and_verify(ducking_page, ducking_page.drag_range_random, ducking_page.get_range_value, 0, "-70 dB", "Range 下限")
        drag_and_verify(ducking_page, ducking_page.drag_range_random, ducking_page.get_range_value, 100, "0 dB", "Range 上限")

        print(f"\n   👉 测试 Ducking Release 极值")
        drag_and_verify(ducking_page, ducking_page.drag_release_random, ducking_page.get_release_value, 0, "10 ms", "Release 下限")
        drag_and_verify(ducking_page, ducking_page.drag_release_random, ducking_page.get_release_value, 100, "1000 ms", "Release 上限")

        # 测试完毕，退出 Ducking 返回 Master
        print(f"\n   👉 退出 Ducking 返回 Master")
        ducking_page.click_back_button()
        time.sleep(1)
