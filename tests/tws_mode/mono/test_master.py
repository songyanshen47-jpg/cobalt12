import pytest
import time
from appium.webdriver.common.appiumby import AppiumBy

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Master 页面之前，先点击底部导航栏进入 Master"""
    from conftest import enter_edit_page
    enter_edit_page(driver)
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_master").click()
    except Exception:
        pass
    time.sleep(1)

def drag_and_verify(page, drag_func, get_val_func, percentage, expected_val_str, desc):
    """通用的拖动并验证极值方法，带有越界尝试"""
    print(f"\n   👉 测试 {desc} 到 {percentage}%")
    
    # 第一次正常拖动，为了保证绝对拉满，加点余量
    target = -10 if percentage == 0 else 110
    drag_func(target)
    time.sleep(1)
    
    # 获取并做清理小写处理
    def check_match(val, expected):
        v = val.replace(' ', '').lower()
        e = expected.replace(' ', '').lower()
        return e in v or v == e
        
    val = get_val_func()
    # 允许重复尝试
    for _ in range(2):
        if check_match(val, expected_val_str):
            break
        drag_func(target)
        time.sleep(1)
        val = get_val_func()
        
    assert check_match(val, expected_val_str), f"{desc} 未达到预期值 {expected_val_str}，当前值为 {val}"
    
    # 尝试越界拖动
    print(f"   👉 尝试继续向同方向越界拖动...")
    drag_func(-30 if percentage == 0 else 130)
    time.sleep(1)
    val_after = get_val_func()
    assert check_match(val_after, expected_val_str), f"{desc} 越界拖动后值发生变化！预期保持 {expected_val_str}，实际变为 {val_after}"
    print(f"   ✅ {desc} 极值及防溢出测试通过 (保持在 {expected_val_str})")


def verify_volume_buttons(page, get_val_func, click_sub_func, click_add_func, min_val_str, max_val_str, desc, drag_func):
    """验证边界按钮控制是否有效防溢出"""
    print(f"\n   👉 验证 {desc} 增减按钮防溢出逻辑...")
    
    def check_match(val, expected):
        v = val.replace(' ', '').lower()
        e = expected.replace(' ', '').lower()
        return e in v or v == e
        
    # --- 验证下限按钮 ---
    drag_func(-10)
    time.sleep(1)
    if not check_match(get_val_func(), min_val_str):
        drag_func(-30)
        time.sleep(1)
    val = get_val_func()
    assert check_match(val, min_val_str), f"无法拉到最低值 {min_val_str}，当前值为 {val}"
    
    click_sub_func()
    time.sleep(0.5)
    val = get_val_func()
    assert check_match(val, min_val_str), f"{desc} 在最低值点击减号发生溢出，变为 {val}"
    
    click_add_func()
    time.sleep(0.5)
    val = get_val_func()
    assert not check_match(val, min_val_str), f"{desc} 在最低值点击加号未能增加，仍为 {val}"
    
    # --- 验证上限按钮 ---
    drag_func(110)
    time.sleep(1)
    if not check_match(get_val_func(), max_val_str):
        drag_func(130)
        time.sleep(1)
    val = get_val_func()
    assert check_match(val, max_val_str), f"无法拉到最高值 {max_val_str}，当前值为 {val}"
    
    click_add_func()
    time.sleep(0.5)
    val = get_val_func()
    assert check_match(val, max_val_str), f"{desc} 在最高值点击加号发生溢出，变为 {val}"
    
    click_sub_func()
    time.sleep(0.5)
    val = get_val_func()
    assert not check_match(val, max_val_str), f"{desc} 在最高值点击减号未能减少，仍为 {val}"
    print(f"   ✅ {desc} 边界按钮控制测试通过！")


import pytest

@pytest.fixture(scope="class", params=[

    ("Primary", "40"),
    ("Secondary", "41")

])
def master_params(request):
    return request.param

@pytest.mark.usefixtures("master_params")
class TestTwsMonoMasterPage:
    
    # === Location (放置模式) ===
    def test_01_location_modes(self, master_page, ble, master_params):
        tws_target, fc = master_params
        print(f"\n{'='*60}\n📱 测试 Master Location 模式切换\n{'='*60}")
        if tws_target == "Primary":
            master_page.click_tws_primary()
        else:
            master_page.click_tws_secondary()
        import time
        time.sleep(1)
        modes = [
            ("Pole", master_page.click_location_pole, "00"),
            ("Monitor", master_page.click_location_monitor, "01"),
            ("Bracket", master_page.click_location_bracket, "02")
        ]
        for mode_name, click_func, expected_data in modes:
            print(f"\n   👉 切换到 {mode_name}...")
            base_count = len(ble.get_all_packets())
            click_func()
            found, packet = ble.wait_for_packet(fc, "06", data_hex=expected_data, timeout=3.0, base_packet_count=base_count)
            assert found, f"未抓取到 Location {mode_name} (40 06 01 {expected_data}) 的数据包"
            print(f"   ✅ 成功抓取 {mode_name} 包: {packet}")

    # === Music Mode (音乐模式) ===
    def test_02_music_modes(self, master_page, ble, master_params):
        tws_target, fc = master_params
        print(f"\n{'='*60}\n📱 测试 Master 音乐模式切换\n{'='*60}")
        modes = [
            ("Normal", master_page.click_mode_normal, "00"),
            ("Live", master_page.click_mode_live, "01"),
            ("Club", master_page.click_mode_club, "02"),
            ("Speech", master_page.click_mode_speech, "03")
        ]
        for mode_name, click_func, expected_data in modes:
            print(f"\n   👉 切换到 {mode_name}...")
            base_count = len(ble.get_all_packets())
            click_func()
            found, packet = ble.wait_for_packet(fc, "02", data_hex=expected_data, timeout=3.0, base_packet_count=base_count)
            assert found, f"未抓取到 Mode {mode_name} (40 02 01 {expected_data}) 的数据包"
            print(f"   ✅ 成功抓取 {mode_name} 包: {packet}")

    # === Volume 滑块与按钮 ===
    def test_03_master_volume(self, master_page, ble, master_params):
        tws_target, fc = master_params
        print(f"\n{'='*60}\n📱 测试 Master Volume 极值与边界按钮\n{'='*60}")
        
        drag_and_verify(master_page, master_page.drag_volume_random, master_page.get_volume_value, 0, "-80dB", "Master Volume 下限")
        drag_and_verify(master_page, master_page.drag_volume_random, master_page.get_volume_value, 100, "10dB", "Master Volume 上限")
        
        verify_volume_buttons(
            master_page, 
            master_page.get_volume_value, 
            master_page.click_volume_sub, 
            master_page.click_volume_add, 
            "-80dB", "10dB", "Master Volume", master_page.drag_volume_random
        )

    # === Delay 滑块与按钮 ===
    def test_04_master_delay(self, master_page, ble, master_params):
        tws_target, fc = master_params
        print(f"\n{'='*60}\n📱 测试 Master Delay 极值与边界按钮\n{'='*60}")
        
        drag_and_verify(master_page, master_page.drag_delay_random, master_page.get_delay_value, 0, "0.0m/0.0ms", "Master Delay 下限")
        drag_and_verify(master_page, master_page.drag_delay_random, master_page.get_delay_value, 100, "100.0m/294.1ms", "Master Delay 上限")
        
        verify_volume_buttons(
            master_page, 
            master_page.get_delay_value, 
            master_page.click_delay_sub, 
            master_page.click_delay_add, 
            "0.0m/0.0ms", "100.0m/294.1ms", "Master Delay", master_page.drag_delay_random
        )

    # === HPF 滑块 ===
    def test_05_master_hpf(self, master_page, ble, master_params):
        tws_target, fc = master_params
        print(f"\n{'='*60}\n📱 测试 Master HPF 极值\n{'='*60}")
        
        # HPF 没有按钮，所以只测滑动边界
        drag_and_verify(master_page, master_page.drag_hpf_random, master_page.get_hpf_value, 0, "20Hz", "Master HPF 下限")
        drag_and_verify(master_page, master_page.drag_hpf_random, master_page.get_hpf_value, 100, "150Hz", "Master HPF 上限")

    # === Mute 开关 ===
    def test_06_master_mute(self, master_page, ble, master_params):
        tws_target, fc = master_params
        print(f"\n{'='*60}\n📱 测试 Master Volume Mute 翻转\n{'='*60}")
        
        # 连续点击 3-5 次随机次数
        import random
        clicks = random.randint(3, 5)
        for i in range(clicks):
            print(f"\n   👉 第 {i+1} 次点击 Mute...")
            base_count = len(ble.get_all_packets())
            master_page.click_volume_mute()
            
            # MUTE -> Func 0x40, Addr 0x04, Data 0x00(UNMUTE) or 0xFF(MUTE)
            # 等待收到 00 或者 FF 任意一个
            start_time = time.time()
            found_data = None
            while time.time() - start_time < 3.0:
                packets = ble.get_all_packets()[base_count:]
                for p in reversed(packets):
                    # p is a string like "44400401009B59"
                    if len(p) >= 12 and p.startswith("44") and p.endswith("59"):
                        pkt_fc = p[2:4]
                        pkt_ac = p[4:6]
                        pkt_len = int(p[6:8], 16)
                        pkt_data = p[8:8 + (pkt_len * 2)]
                        
                        if pkt_fc == fc and pkt_ac == "04":
                            if pkt_data in ["00", "FF"]:
                                found_data = pkt_data
                                break
                if found_data:
                    break
                time.sleep(0.1)
                
            assert found_data, "未抓取到 Mute 状态翻转数据包 (40 04 00 / 40 04 FF)！"
            state_str = "静音 (MUTE)" if found_data == "FF" else "取消静音 (UNMUTE)"
            print(f"   ✅ 成功抓取 Mute 状态: {state_str} (Data: {found_data})")
