import pytest
import time
import random
from appium.webdriver.common.appiumby import AppiumBy

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver):
    """确保在测试 Channel 页面之前，先点击底部导航栏进入 Channel"""
    from conftest import enter_edit_page
    enter_edit_page(driver)
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel").click()
        time.sleep(1)
    except Exception:
        pass

def drag_and_verify(page, drag_func, get_val_func, percentage, expected_val_str, desc):
    """通用的拖动并验证极值方法，带有越界尝试"""
    print(f"\n   👉 测试 {desc} 到 {percentage}%")
    
    # 第一次正常拖动，为了保证绝对拉满，我们加点余量
    target = -10 if percentage == 0 else 110
    drag_func(target)
    time.sleep(1)
    
    # 如果没拉到（可能因为滑动距离太长被截断），再拉一次
    if get_val_func() != expected_val_str:
        drag_func(target)
        time.sleep(1)
        
    val = get_val_func()
    assert val.replace(' ', '').lower() == expected_val_str.replace(' ', '').lower(), f"{desc} 未达到预期值 {expected_val_str}，当前值为 {val}"
    
    # 尝试越界拖动
    print(f"   👉 尝试继续向同方向越界拖动...")
    if percentage == 0:
        drag_func(-30) # 用负数保证必定是向左划
    else:
        drag_func(130) # 用超过 100 的数保证必定是向右划
    time.sleep(1)
    val_after = get_val_func()
    assert val_after.replace(' ', '').lower() == expected_val_str.replace(' ', '').lower(), f"{desc} 越界拖动后值发生变化！预期保持 {expected_val_str}，实际变为 {val_after}"
    print(f"   ✅ {desc} 极值及防溢出测试通过 (保持在 {expected_val_str})")

def verify_volume_buttons(page, get_val_func, click_sub_func, click_add_func, min_val, max_val, desc):
    """验证边界按钮控制是否有效防溢出"""
    print(f"\n   👉 验证 {desc} 增减按钮防溢出逻辑...")
    
    # --- 验证下限按钮 ---
    # 先确保拖到了最底
    page.drag_channel_volume_random(-10)
    time.sleep(1)
    if get_val_func() != min_val:
        page.drag_channel_volume_random(-20)
        time.sleep(1)
    assert get_val_func() == min_val, f"无法拉到最低值 {min_val}，当前值为 {get_val_func()}"
    
    click_sub_func()
    time.sleep(0.5)
    assert get_val_func() == min_val, f"{desc} 在最低值点击减号发生溢出"
    click_add_func()
    time.sleep(0.5)
    assert get_val_func() != min_val, f"{desc} 在最低值点击加号未能增加"
    
    # --- 验证上限按钮 ---
    # 先确保拖到了最高
    page.drag_channel_volume_random(110)
    time.sleep(1)
    if get_val_func() != max_val:
        page.drag_channel_volume_random(120)
        time.sleep(1)
    if get_val_func() != max_val:
        page.drag_channel_volume_random(130) # 如果因为距离太远没划到底，再补刀一次
        time.sleep(1)
    assert get_val_func() == max_val, f"无法拉到最高值 {max_val}，当前值为 {get_val_func()}"
    
    click_add_func()
    time.sleep(0.5)
    assert get_val_func() == max_val, f"{desc} 在最高值点击加号发生溢出"
    click_sub_func()
    time.sleep(0.5)
    assert get_val_func() != max_val, f"{desc} 在最高值点击减号未能减少"
    print(f"   ✅ {desc} 边界按钮控制测试通过！")


@pytest.fixture(scope="class", params=[
    ("Primary", "CH1", "40"),
    ("Primary", "CH2", "41"),
    ("Secondary", "CH1", "43"),
    ("Secondary", "CH2", "44")
])
def channel_params(request):
    return request.param

@pytest.mark.usefixtures("channel_params")
class TestTwsMonoChannelPage:

    def _switch_tab(self, ch1_page, tws_target, channel_name):
        if tws_target == "Primary":
            ch1_page.click_tws_primary()
        else:
            ch1_page.click_tws_secondary()
        import time
        time.sleep(1)
            
        if channel_name == "CH1":
            ch1_page.click_ch1()
        elif channel_name == "CH2":
            ch1_page.click_ch2()
        elif channel_name == "BT":
            ch1_page.click_bt()
        time.sleep(1)

    def test_01_volume_and_mute(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试音量极值与静音随机点击"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} 音量滑动条极值及静音键\n{'='*60}")
        self._switch_tab(ch1_page, tws_target, channel_name)
        max_vol = "10dB" if channel_name == "BT" else "40dB"


        # 1. 验证音量极值 (-80dB ~ 40dB)
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 0, "-80dB", "音量下限")
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 100, max_vol, "音量上限")

        # 验证音量增加/减少按钮的极值保护
        verify_volume_buttons(
            ch1_page,
            ch1_page.get_channel_volume_value,
            ch1_page.click_channel_volume_sub,
            ch1_page.click_channel_volume_add,
            "-80dB", max_vol, "主音量"
        )

        # 2. 验证静音随机点击
        clicks = random.randint(5, 10)
        print(f"\n🎉 准备随机点击静音键 {clicks} 次...")
        for i in range(clicks):
            base_count = len(ble.get_all_packets())
            ch1_page.click_channel_volume_mute()

            # AC=02, 抓取数据包看是 00 还是 FF
            found, packet = ble.wait_for_packet(fc, "02", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"第 {i+1} 次点击，未抓取到 Mute 数据包"
            data_val = packet[8:10]
            status = "静音" if data_val == "FF" else "解除静音"
            print(f"   ✅ 第 {i+1} 次点击: [{status}] (抓取到 {packet})")

    def test_02_eq_on_off(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 EQ ON/OFF 随机点击"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} EQ ON/OFF 开关\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)

        clicks = random.randint(5, 10)
        print(f"\n🎉 准备随机点击 EQ ON/OFF {clicks} 次...")
        for i in range(clicks):
            base_count = len(ble.get_all_packets())
            ch1_page.click_eq_on_off()

            # AC=03, 抓取数据包
            found, packet = ble.wait_for_packet(fc, "03", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"第 {i+1} 次点击，未抓取到 EQ ON/OFF 数据包"
            data_val = packet[8:10]
            status = "ON" if data_val == "FF" else "OFF"
            print(f"   ✅ 第 {i+1} 次点击: [{status}] (抓取到 {packet})")

    def test_03_eq_presets(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试预设模式切换 (Custom, Vocal, Line)"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} 预设模式切换\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)

        modes = [
            ("Custom", ch1_page.click_eq_mode_custom, "00"),
            ("Line", ch1_page.click_eq_mode_line, "01"),
            ("Vocal", ch1_page.click_eq_mode_vocal, "02")
        ]

        for mode_name, click_func, expected_data in modes:
            print(f"\n   👉 切换到 {mode_name} 模式...")
            base_count = len(ble.get_all_packets())
            click_func()
            found, packet = ble.wait_for_packet(fc, "04", data_hex=expected_data, timeout=3.0, base_packet_count=base_count)
            assert found, f"切换 {mode_name} 模式，未抓取到预期数据包 {fc} 04 01 {expected_data}"
            print(f"   ✅ 成功抓取 {mode_name} 包: {packet}")

    def test_04_point_lc(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 LC 点的功能 (Sel开关、UI展示、极值测试)"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} Point: LC\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)

        # 1. Sel 开关测试
        clicks = random.randint(5, 10)
        print(f"\n🎉 随机点击 LC Sel 开关 {clicks} 次...")
        for i in range(clicks):
            base_count = len(ble.get_all_packets())
            ch1_page.click_eq_point_lc_toggle()
            found, packet = ble.wait_for_packet(fc, "08", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"未抓取到 LC Sel 数据包"
            print(f"   ✅ LC Sel 点击 {i+1} -> 抓取到: {packet}")

        # 2. 点击点，检查 UI
        print("\n   👉 选中 LC 点并检查 UI...")
        ch1_page.click_eq_point_lc_select()
        time.sleep(1)
        params = ch1_page.get_available_eq_parameters()
        assert 'Hz' in params and 'Treble' in params and 'Bass' in params, f"LC 缺少基础元素: {params}"
        assert 'Gain' not in params, "LC 不该出现 GAIN 元素"
        assert 'Q' not in params, "LC 不该出现 Q 元素"

        # 3. 极值测试
        print("\n   👉 测试 LC Freq 极值 (20Hz - 400Hz)...")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 0, "20 Hz", "LC Freq 下限")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 100, "400 Hz", "LC Freq 上限")

    def test_05_point_1(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 Point 1 (Sel开关、UI展示、极值测试)"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} Point: 1\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)
        
        # 1. Sel 开关
        clicks = random.randint(5, 10)
        print(f"\n🎉 随机点击 Point 1 Sel 开关 {clicks} 次...")
        for i in range(clicks):
            base_count = len(ble.get_all_packets())
            ch1_page.click_eq_point_1_toggle()
            found, packet = ble.wait_for_packet(fc, "0B", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"未抓取到 Point 1 Sel 数据包"
            
        # 2. UI 检查
        ch1_page.click_eq_point_1_select()
        time.sleep(1)
        params = ch1_page.get_available_eq_parameters()
        assert 'Hz' in params and 'Gain' in params and 'Treble' in params and 'Bass' in params, f"Point 1 缺少元素: {params}"
        assert 'Q' not in params, "Point 1 不该出现 Q 元素"
        
        # 3. 极值测试
        print("\n   👉 测试 Point 1 Freq 极值 (20Hz - 20000Hz)...")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 0, "20 Hz", "Point 1 Freq 下限")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 100, "20000 Hz", "Point 1 Freq 上限")
        
        print("\n   👉 测试 Point 1 Gain 极值 (-12dB - 12dB)...")
        drag_and_verify(ch1_page, ch1_page.drag_gain_slider, ch1_page.get_gain_value, 0, "-12 dB", "Point 1 Gain 下限")
        drag_and_verify(ch1_page, ch1_page.drag_gain_slider, ch1_page.get_gain_value, 100, "12 dB", "Point 1 Gain 上限")

    def test_06_point_2_and_3(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 Point 2 (含 Q Factor)"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} Point: 2\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)
        
        # 1. Sel 开关
        clicks = random.randint(5, 10)
        print(f"\n🎉 随机点击 Point 2 Sel 开关 {clicks} 次...")
        for i in range(clicks):
            base_count = len(ble.get_all_packets())
            ch1_page.click_eq_point_2_toggle()
            found, packet = ble.wait_for_packet(fc, "0F", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"未抓取到 Point 2 Sel 数据包"
            
        # 2. UI 检查
        ch1_page.click_eq_point_2_select()
        time.sleep(1)
        params = ch1_page.get_available_eq_parameters()
        assert 'Hz' in params and 'Gain' in params and 'Q' in params and 'Treble' in params and 'Bass' in params, f"Point 2 缺少元素: {params}"
        
        # 3. 极值测试
        print("\n   👉 测试 Point 2 Freq 极值 (20Hz - 20000Hz)...")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 0, "20 Hz", "Point 2 Freq 下限")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 100, "20000 Hz", "Point 2 Freq 上限")
        
        print("\n   👉 测试 Point 2 Gain 极值 (-12dB - 12dB)...")
        drag_and_verify(ch1_page, ch1_page.drag_gain_slider, ch1_page.get_gain_value, 0, "-12 dB", "Point 2 Gain 下限")
        drag_and_verify(ch1_page, ch1_page.drag_gain_slider, ch1_page.get_gain_value, 100, "12 dB", "Point 2 Gain 上限")

        print("\n   👉 测试 Point 2 Q Factor 极值 (0.2 - 20)...") 
        drag_and_verify(ch1_page, ch1_page.drag_q_factor_slider, ch1_page.get_q_factor_value, 0, "0.2", "Point 2 Q 下限")
        drag_and_verify(ch1_page, ch1_page.drag_q_factor_slider, ch1_page.get_q_factor_value, 100, "20.0", "Point 2 Q 上限")

    def test_07_point_4(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 Point 4 (与 Point 1 类似，无 Q)"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} Point: 4\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)
        
        # 1. Sel 开关
        clicks = random.randint(5, 10)
        print(f"\n🎉 随机点击 Point 4 Sel 开关 {clicks} 次...")
        for i in range(clicks):
            base_count = len(ble.get_all_packets())
            ch1_page.click_eq_point_4_toggle()
            found, packet = ble.wait_for_packet(fc, "16", data_hex=None, timeout=2.0, base_packet_count=base_count)
            assert found, f"未抓取到 Point 4 Sel 数据包"
            
        # 2. UI 检查
        ch1_page.click_eq_point_4_select()
        time.sleep(1)
        params = ch1_page.get_available_eq_parameters()
        assert 'Hz' in params and 'Gain' in params and 'Treble' in params and 'Bass' in params, f"Point 4 缺少元素: {params}"
        assert 'Q' not in params, "Point 4 不该出现 Q 元素"
        
        # 3. 极值测试
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 0, "20 Hz", "Point 4 Freq 下限")
        drag_and_verify(ch1_page, ch1_page.drag_hz_slider, ch1_page.get_hz_value, 100, "20000 Hz", "Point 4 Freq 上限")
        drag_and_verify(ch1_page, ch1_page.drag_gain_slider, ch1_page.get_gain_value, 0, "-12 dB", "Point 4 Gain 下限")
        drag_and_verify(ch1_page, ch1_page.drag_gain_slider, ch1_page.get_gain_value, 100, "12 dB", "Point 4 Gain 上限")


    def test_08_preset_auto_switch(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试在 Vocal/Line 模式下，修改非共享参数会自动切回 Custom，而修改共享参数不会"""
        print(f"\n{'='*60}\n📱 测试 {channel_name} 预设自动降级 (Vocal -> Custom)\n{'='*60}")
        if channel_name == "BT":
            pytest.skip("BT channel does not have this feature")
        self._switch_tab(ch1_page, tws_target, channel_name)
        
        print("\n   👉 步骤 1: 切换到 Vocal 模式...")
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_mode_vocal()
        found, packet = ble.wait_for_packet(fc, "04", data_hex="02", timeout=3.0, base_packet_count=base_count)
        assert found, "未能切换到 Vocal 模式"
        time.sleep(1)
        
        print("\n   👉 步骤 2: 验证点击点标签(Point 1 Select)不会切回 Custom...")
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_point_1_select()
        time.sleep(1)
        found, _ = ble.wait_for_packet(fc, "04", data_hex="00", timeout=2.0, base_packet_count=base_count)
        assert not found, "点击 Point 1 Select 导致错误地切回了 Custom 模式！"
        
        print("\n   👉 步骤 3: 验证拖动共享参数 (Treble) 不会切回 Custom...")
        base_count = len(ble.get_all_packets())
        ch1_page.drag_treble_slider(50)
        time.sleep(1)
        found, _ = ble.wait_for_packet(fc, "04", data_hex="00", timeout=2.0, base_packet_count=base_count)
        assert not found, "拖动 Treble 导致错误地切回了 Custom 模式！"
        
        print("\n   👉 步骤 4: 验证点击专属参数 SEL 开关 (Point 1 Sel) 会自动切回 Custom...")
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_point_1_toggle()
        found, packet = ble.wait_for_packet(fc, "04", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "点击 Point 1 Sel 未能自动触发切回 Custom 模式！"
        time.sleep(1)
        
        print("\n   👉 步骤 5: 再次切换回 Vocal 模式...")
        base_count = len(ble.get_all_packets())
        ch1_page.click_eq_mode_vocal()
        ble.wait_for_packet(fc, "04", data_hex="02", timeout=3.0, base_packet_count=base_count)
        time.sleep(1)
        
        print("\n   👉 步骤 6: 验证拖动专属参数 (Point 1 Hz) 会自动切回 Custom...")
        base_count = len(ble.get_all_packets())
        ch1_page.drag_hz_slider(30)
        found, packet = ble.wait_for_packet(fc, "04", data_hex="00", timeout=3.0, base_packet_count=base_count)
        assert found, "拖动 Point 1 Hz 未能自动触发切回 Custom 模式！"
        time.sleep(1)
        
        print("\n   ✅ 预设自动降级逻辑验证通过！")



    def test_09_bt_volume_and_eq(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 BT 通道专属 Volume, Treble, Bass 极值及抓包"""
        if channel_name != "BT":
            pytest.skip("Only applicable for BT channel")
            
        print(f"\n{'='*60}\n📱 测试 {tws_target} {channel_name} 音量及 EQ 极值\n{'='*60}")
        self._switch_tab(ch1_page, tws_target, channel_name)
        
        # BT Volume (0x01)
        base_count = len(ble.get_all_packets())
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 0, "-80dB", "BT 音量下限")
        found, _ = ble.wait_for_packet(fc, "01", data_hex=None, timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 {tws_target} BT Volume (FC={fc}, Addr=01) 数据包"
        
        # BT Mute (0x02)
        base_count = len(ble.get_all_packets())
        ch1_page.click_channel_volume_mute()
        found, _ = ble.wait_for_packet(fc, "02", data_hex=None, timeout=2.0, base_packet_count=base_count)
        assert found, f"未抓取到 {tws_target} BT Mute (FC={fc}, Addr=02) 数据包"
        
        # BT Treble (0x03)
        base_count = len(ble.get_all_packets())
        drag_and_verify(ch1_page, ch1_page.drag_treble_slider, ch1_page.get_treble_value, 100, "12 dB", "BT Treble 上限")
        found, _ = ble.wait_for_packet(fc, "03", data_hex=None, timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 {tws_target} BT Treble (FC={fc}, Addr=03) 数据包"
        
        # BT Bass (0x04)
        base_count = len(ble.get_all_packets())
        drag_and_verify(ch1_page, ch1_page.drag_bass_slider, ch1_page.get_bass_value, 0, "-12 dB", "BT Bass 下限")
        found, _ = ble.wait_for_packet(fc, "04", data_hex=None, timeout=3.0, base_packet_count=base_count)
        assert found, f"未抓取到 {tws_target} BT Bass (FC={fc}, Addr=04) 数据包"
