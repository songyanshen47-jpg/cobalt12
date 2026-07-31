import pytest
import time
import random
from appium.webdriver.common.appiumby import AppiumBy
from tests.normal_flow.test_channel import drag_and_verify, verify_volume_buttons

@pytest.fixture(scope="module", autouse=True)
def setup_module(driver, tws_page):
    """确保在测试前，先进入 TWS 组网，然后点击底部导航栏进入 Channel"""
    from conftest import enter_edit_page
    enter_edit_page(driver)
    
    # 1. 进入 TWS 页面尝试组网
    try:
        tws_page.click_navbar_tws()
        time.sleep(1)
        if tws_page.get_link_button_text() != "Unlink":
            tws_page.click_link_button()
            print("\n⏳ 正在等待 TWS 组网成功 (出现 Unlink)...")
            for _ in range(30):
                if tws_page.get_link_button_text() == "Unlink":
                    print("✅ TWS 组网成功！")
                    break
                time.sleep(1)
            else:
                pytest.fail("TWS 组网超时失败！")
        else:
            print("\n✅ TWS 已经处于组网状态！")
    except Exception as e:
        print(f"⚠️ 进入 TWS 页面失败: {e}")
        
    # 2. 回到 Channel 页面
    try:
        driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel").click()
        time.sleep(1)
    except Exception:
        pass


@pytest.fixture(scope="class", params=[
    ("Primary", "CH1", "20"),
    ("Primary", "CH2", "21"),
    ("Secondary", "CH1", "23"),
    ("Secondary", "CH2", "24")
])
def channel_params(request):
    return request.param

@pytest.mark.usefixtures("channel_params")
class TestTwsStereoChannel:

    def _switch_tab(self, ch1_page, tws_target, channel_name):
        # 切换 TWS 目标 (Primary / Secondary)
        if tws_target == "Primary":
            ch1_page.click_tws_primary()
        elif tws_target == "Secondary":
            ch1_page.click_tws_secondary()
        time.sleep(1)
        
        # 切换通道 (CH1 / CH2)
        if channel_name == "CH1":
            ch1_page.click_ch1()
        elif channel_name == "CH2":
            ch1_page.click_ch2()
        time.sleep(1)

    def test_01_volume_and_mute(self, ch1_page, ble, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试音量极值与静音随机点击"""
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] 音量滑动条极值及静音键\n{'='*60}")
        self._switch_tab(ch1_page, tws_target, channel_name)
        max_vol = "10dB" if channel_name == "BT" else "40dB"


        # 1. 验证音量极值 (-80dB ~ 40dB)
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 0, "-80dB", "音量下限")
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 100, "10dB", "音量上限")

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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] EQ ON/OFF 开关\n{'='*60}")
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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] 预设模式切换\n{'='*60}")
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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] Point: LC\n{'='*60}")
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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] Point: 1\n{'='*60}")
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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] Point: 2\n{'='*60}")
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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] Point: 4\n{'='*60}")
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
        print(f"\n{'='*60}\n📱 测试 TWS [{tws_target}] - [{channel_name}] 预设自动降级 (Vocal -> Custom)\n{'='*60}")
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


class TestTwsStereoBothChannel:
    """TWS 模式下 Both (相当于 BT) 通道专属测试"""
    
    def test_01_both_volume_and_eq(self, ch1_page, channel_params):
        tws_target, channel_name, fc = channel_params
        """测试 Both 通道的 Volume, Treble, Bass 极值 (与单机模式 BT 一致)"""
        print(f"\n{'='*60}\n📱 测试 TWS Both (BT) 通道极值\n{'='*60}")
        
        # 切换到 Both 标签
        ch1_page.click_tws_both()
        time.sleep(1)
        
        # Both (BT) 的音量极值是 -80dB ~ 10dB (或 40dB，以 UI 为准)
        print("\n   👉 测试 Both 音量极值...")
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 0, "-80dB", "Both 音量下限")
        drag_and_verify(ch1_page, ch1_page.drag_channel_volume_random, ch1_page.get_channel_volume_value, 100, "10dB", "Both 音量上限")
        
        # 验证 Both 音量增减按钮
        verify_volume_buttons(
            ch1_page, 
            ch1_page.get_channel_volume_value, 
            ch1_page.click_channel_volume_sub, 
            ch1_page.click_channel_volume_add, 
            "-80dB", "10dB", "Both 主音量"
        )
        
        # Treble 极值 -12dB ~ 12dB
        print("\n   👉 测试 Both Treble 极值 (-12dB - 12dB)...")
        drag_and_verify(ch1_page, ch1_page.drag_treble_slider, ch1_page.get_treble_value, 0, "-12 dB", "Both Treble 下限")
        drag_and_verify(ch1_page, ch1_page.drag_treble_slider, ch1_page.get_treble_value, 100, "12 dB", "Both Treble 上限")
        
        # Bass 极值 -12dB ~ 12dB
        print("\n   👉 测试 Both Bass 极值 (-12dB - 12dB)...")
        drag_and_verify(ch1_page, ch1_page.drag_bass_slider, ch1_page.get_bass_value, 0, "-12 dB", "Both Bass 下限")
        drag_and_verify(ch1_page, ch1_page.drag_bass_slider, ch1_page.get_bass_value, 100, "12 dB", "Both Bass 上限")
