import time
# pages/channel_figure_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class ChannelFirstPage(BasePage):
    """Channel 页面 (Edit 进入后的主界面)"""

    def __init__(self, driver):
        super().__init__(driver)
        
        # 页面元素定位器
        self.btn_back = (AppiumBy.ID, "com.tonwel.cobalt:id/btn_edit_nav_back")
        self.tv_title = (AppiumBy.ID, "com.tonwel.cobalt:id/tv_edit_nav_title")

    def click_back_button(self):
        """点击左上角的返回按钮"""
        log.info("点击 Channel 页面的返回按钮 (btn_edit_nav_back)")
        return self.click(self.btn_back)

    def get_title_text(self):
        """
        读取顶部导航栏的标题文本
        :return: 标题字符串 (例如: 'COBALT 12')
        """
        log.info("读取 Channel 页面的标题文本 (tv_edit_nav_title)")
        return self.get_text(self.tv_title)

    # === TWS 顶部选项 (Primary, Secondary, Both) ===
    def click_tws_primary(self):
        """点击 TWS: Primary (主机)"""
        log.info("点击 TWS: Primary (主机)")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_primary"))

    def click_tws_secondary(self):
        """点击 TWS: Secondary (副机)"""
        log.info("点击 TWS: Secondary (副机)")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_secondary"))

    def click_tws_both(self):
        """点击 TWS: Both (同时控制)"""
        log.info("点击 TWS: Both (同时控制)")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_both"))

    # === 顶部 Tab (CH1, CH2, BT) 操作 ===
    def click_ch1(self):
        """点击 CH1 标签"""
        log.info("点击 CH1 标签")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ch1"))

    def is_ch1_selected(self):
        """检查 CH1 光标是否显示"""
        log.info("检查 CH1 光标是否显示")
        return self.is_element_visible((AppiumBy.ID, "com.tonwel.cobalt:id/line_cobalt_ch1"))

    def click_ch2(self):
        """点击 CH2 标签"""
        log.info("点击 CH2 标签")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ch2"))

    def is_ch2_selected(self):
        """检查 CH2 光标是否显示"""
        log.info("检查 CH2 光标是否显示")
        return self.is_element_visible((AppiumBy.ID, "com.tonwel.cobalt:id/line_cobalt_ch2"))

    def click_bt(self):
        """点击 BT 标签"""
        log.info("点击 BT 标签")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_chAux"))

    def is_bt_selected(self):
        """检查 BT 光标是否显示"""
        log.info("检查 BT 光标是否显示")
        return self.is_element_visible((AppiumBy.ID, "com.tonwel.cobalt:id/line_cobalt_chAux"))

    # === 通道音量调节操作 ===
    def click_channel_volume_mute(self):
        """点击 Channel 静音按钮"""
        log.info("点击 Channel 静音按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_mute"))

    def click_channel_volume_sub(self):
        """点击 Channel 音量减按钮"""
        log.info("点击 Channel 音量减按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_sub"))

    def click_channel_volume_add(self):
        """点击 Channel 音量加按钮"""
        log.info("点击 Channel 音量加按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_channel_add"))

    def get_channel_volume_value(self):
        """读取 Channel 音量值"""
        log.info("读取 Channel 音量值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_channel_volume_value"))

    def _get_slider_and_thumb(self, slider_container_id):
        """获取指定滑块的进度条和滑块小白点"""
        # 首先确保该滑块在屏幕上可见
        self.swipe_find_element((AppiumBy.ID, slider_container_id))
        
        image_views = self.driver.find_elements(AppiumBy.XPATH, f"//*[@resource-id='{slider_container_id}']//android.widget.ImageView")
        
        if not image_views:
            raise Exception(f"无法在 {slider_container_id} 中找到 ImageView")
            
        # 记录日志，供调试排查
        log_str = f"🔍 {slider_container_id} 找到 {len(image_views)} 个 ImageView:"
        for i, iv in enumerate(image_views):
            log_str += f"\n   [{i}] size={iv.size}, loc={iv.location}"
        log.info(log_str)
        
        # 绝对真理：无论顺序如何，Thumb（按钮）永远是高度(height)最大的元素！
        thumb = max(image_views, key=lambda iv: iv.size['height'])
        
        # 绝对真理：剩下的元素中，总轨道(Slider)永远是宽度(width)最大的元素！
        remaining = [iv for iv in image_views if iv != thumb]
        slider = max(remaining, key=lambda iv: iv.size['width']) if remaining else thumb
        
        log.info(f"👉 智能锁定: Slider={slider.size}, Thumb={thumb.size} loc={thumb.location}")
            
        return slider, thumb

    def _drag_slider(self, slider_container_id, percentage, duration=800):
        """
        将指定滑块拖动到对应的物理比例。
        允许 percentage < 0 或 > 100 来进行越界拖动（比如保证拉满或测试防溢出）。
        """
        slider, thumb = self._get_slider_and_thumb(slider_container_id)
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        
        end_x = int(slider.location['x'] + slider.size['width'] * (percentage / 100.0))
        
        # 确保不会拖动到屏幕外面导致 Appium 报错
        screen_width = self.driver.get_window_size()['width']
        end_x = max(10, min(end_x, screen_width - 10))
        
        log.info(f"📏 准备拖动 {slider_container_id}: 从 ({start_x}, {start_y}) 到 ({end_x}, {start_y}), target {percentage}%")
        
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

    def drag_channel_volume_to_max(self, duration=500):
        """将 Channel 音量条滑块拖动到最大位置 (最右侧)"""
        log.info("将 Channel 音量条拖动到最大位置")
        self._drag_slider("com.tonwel.cobalt:id/slider_channel_volume", 100, duration)

    def drag_channel_volume_to_min(self, duration=500):
        """将 Channel 音量条滑块拖动到最小位置 (最左侧)"""
        log.info("将 Channel 音量条拖动到最小位置")
        self._drag_slider("com.tonwel.cobalt:id/slider_channel_volume", 0, duration)

    def drag_channel_volume_random(self, percentage, duration=500):
        """将 Channel 音量条滑块拖动到指定的物理位置比例"""
        log.info(f"将 Channel 音量条拖动到 {percentage}% 的物理位置")
        self._drag_slider("com.tonwel.cobalt:id/slider_channel_volume", percentage, duration)
        
    def _check_and_wait_mode_transition(self, action_func, *args, **kwargs):
        """检查如果当前在 Vocal 或 Line 模式下调节了 EQ 点参数，则在操作后静默等待 5 秒"""
        is_transitioning = False
        try:
            vocal_btn = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_vocal")
            line_btn = self.driver.find_element(AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_line")
            if vocal_btn.get_attribute("selected") == "true" or line_btn.get_attribute("selected") == "true":
                is_transitioning = True
        except:
            pass
            
        result = action_func(*args, **kwargs)
        
        if is_transitioning:
            log.info("⚠️ 检测到在 Vocal/Line 模式下调节了 EQ 点，触发模式自动转换为 Custom，静默等待 5 秒...")
            time.sleep(5)
            
        return result

    def drag_hz_slider(self, percentage, duration=500):
        """拖动 HZ (频率) 滑块"""
        log.info(f"拖动 HZ 滑块到 {percentage}%")
        self._check_and_wait_mode_transition(self._drag_slider, "com.tonwel.cobalt:id/slider_hz", percentage, duration)
        
    def drag_gain_slider(self, percentage, duration=500):
        """拖动 GAIN (增益) 滑块"""
        log.info(f"拖动 GAIN 滑块到 {percentage}%")
        self._check_and_wait_mode_transition(self._drag_slider, "com.tonwel.cobalt:id/slider_gain", percentage, duration)
        
    def drag_q_factor_slider(self, percentage, duration=500):
        """拖动 Q Factor 滑块"""
        log.info(f"拖动 Q Factor 滑块到 {percentage}%")
        self._check_and_wait_mode_transition(self._drag_slider, "com.tonwel.cobalt:id/slider_q", percentage, duration)
        
    def drag_treble_slider(self, percentage, duration=500):
        """拖动 Treble 滑块"""
        log.info(f"拖动 Treble 滑块到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_treble", percentage, duration)
        
    def drag_bass_slider(self, percentage, duration=500):
        """拖动 Bass 滑块"""
        log.info(f"拖动 Bass 滑块到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_bass", percentage, duration)

    # === EQ 模式及开关 ===
    def click_eq_on_off(self):
        """点击 EQ ON/OFF 开关"""
        log.info("点击 EQ ON/OFF 开关")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_switcher"))

    def click_eq_mode_custom(self):
        """选择 EQ 模式: Custom"""
        log.info("选择 EQ 模式: Custom")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_custom"))

    def click_eq_mode_vocal(self):
        """选择 EQ 模式: Vocal"""
        log.info("选择 EQ 模式: Vocal")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_vocal"))

    def click_eq_mode_line(self):
        """选择 EQ 模式: Line"""
        log.info("选择 EQ 模式: Line")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_input_eq_line"))

    # === EQ 频段开关 (√ 按钮) ===
    def click_eq_point_lc_toggle(self):
        """点击开启/关闭 LC (Low Cut) EQ效果"""
        log.info("点击开启/关闭 LC (Low Cut) EQ效果")
        return self._check_and_wait_mode_transition(self.click, (AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_lc_sel"))

    def click_eq_point_1_toggle(self):
        """点击开启/关闭 EQ 频段 1 效果"""
        log.info("点击开启/关闭 EQ 频段 1 效果")
        return self._check_and_wait_mode_transition(self.click, (AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_1_sel"))

    def click_eq_point_2_toggle(self):
        """点击开启/关闭 EQ 频段 2 效果"""
        log.info("点击开启/关闭 EQ 频段 2 效果")
        return self._check_and_wait_mode_transition(self.click, (AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_2_sel"))

    def click_eq_point_3_toggle(self):
        """点击开启/关闭 EQ 频段 3 效果"""
        log.info("点击开启/关闭 EQ 频段 3 效果")
        return self._check_and_wait_mode_transition(self.click, (AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_3_sel"))

    def click_eq_point_4_toggle(self):
        """点击开启/关闭 EQ 频段 4 效果"""
        log.info("点击开启/关闭 EQ 频段 4 效果")
        return self._check_and_wait_mode_transition(self.click, (AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_4_sel"))

    # === EQ 频段选择 (进入对应频段调节) ===
    def click_eq_point_lc_select(self):
        """选择 LC 频段进行参数调节"""
        log.info("选择 LC 频段进行参数调节")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_lc"))

    def click_eq_point_1_select(self):
        """选择频段 1 进行参数调节"""
        log.info("选择频段 1 进行参数调节")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_1"))

    def click_eq_point_2_select(self):
        """选择频段 2 进行参数调节"""
        log.info("选择频段 2 进行参数调节")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_2"))

    def click_eq_point_3_select(self):
        """选择频段 3 进行参数调节"""
        log.info("选择频段 3 进行参数调节")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_3"))

    def click_eq_point_4_select(self):
        """选择频段 4 进行参数调节"""
        log.info("选择频段 4 进行参数调节")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_4"))

    # === 获取各类参数值 ===
    def get_available_eq_parameters(self):
        """一次性扫描当前频段所有可见的 EQ 参数控件 (Hz, Gain, Q, Treble, Bass)"""
        found_params = set()
        
        # 扫描 3 次，每次扫描后向下滚动，确保覆盖长页面
        for i in range(3):
            source = self.driver.page_source
            if "com.tonwel.cobalt:id/tv_hz_value" in source: found_params.add("Hz")
            if "com.tonwel.cobalt:id/tv_gain_value" in source: found_params.add("Gain")
            if "com.tonwel.cobalt:id/tv_q_value" in source: found_params.add("Q")
            if "com.tonwel.cobalt:id/tv_treble_value" in source: found_params.add("Treble")
            if "com.tonwel.cobalt:id/tv_bass_value" in source: found_params.add("Bass")
            
            # 如果是第一次或者第二次，则向上滑动手指（将页面向下滚动，露出底部的元素）
            if i < 2:
                self.swipe_up(duration=400)
                time.sleep(0.5)
                
        # 扫描完后，向下滑动手指（将页面滚回最上面），以免影响后续滑块操作
        for _ in range(2):
            self.swipe_down(duration=400)
            
        return found_params

    def check_visible_with_scroll(self, locator):
        """带滑动的可见性检查"""
        try:
            el = self.swipe_find_element(locator, timeout=2, max_swipes=1, raise_error=False)
            return el is not None
        except:
            return False

    def get_hz_value(self):
        """读取当前选中频段的 Hz 频率值"""
        log.info("读取当前选中频段的 Hz 频率值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_hz_value"))
        
    def is_hz_visible(self):
        return self.check_visible_with_scroll((AppiumBy.ID, "com.tonwel.cobalt:id/tv_hz_value"))

    def get_treble_value(self):
        """读取 Treble (高音) 增益值"""
        log.info("读取 Treble (高音) 增益值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_treble_value"))
        
    def is_treble_visible(self):
        return self.check_visible_with_scroll((AppiumBy.ID, "com.tonwel.cobalt:id/tv_treble_value"))

    def get_bass_value(self):
        """读取 Bass (低音) 增益值"""
        log.info("读取 Bass (低音) 增益值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_bass_value"))
        
    def is_bass_visible(self):
        return self.check_visible_with_scroll((AppiumBy.ID, "com.tonwel.cobalt:id/tv_bass_value"))

    def get_gain_value(self):
        """读取当前选中频段的 GAIN (增益) 值"""
        log.info("读取当前选中频段的 GAIN (增益) 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_gain_value"))
        
    def is_gain_visible(self):
        return self.check_visible_with_scroll((AppiumBy.ID, "com.tonwel.cobalt:id/tv_gain_value"))

    def get_q_factor_value(self):
        """读取当前选中频段的 Q factor 值"""
        log.info("读取当前选中频段的 Q factor 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_q_value"))
        
    def is_q_visible(self):
        return self.check_visible_with_scroll((AppiumBy.ID, "com.tonwel.cobalt:id/tv_q_value"))

    # === 底部导航栏 ===
    def click_navbar_channel(self):
        """点击底部导航栏: Channel"""
        log.info("点击底部导航栏: Channel")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel"))

    def is_navbar_channel_selected(self):
        """检查底部导航栏 Channel 光标是否显示"""
        log.info("检查底部导航栏 Channel 光标是否显示")
        return self.is_element_visible((AppiumBy.ID, "com.tonwel.cobalt:id/line_view_channel"))
