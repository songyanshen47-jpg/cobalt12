# pages/master_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class MasterPage(BasePage):
    """底部导航栏 Master 对应的控制页面"""

    def __init__(self, driver):
        super().__init__(driver)

    # === 放置模式 (Location) 操作 ===
    def click_location_pole(self):
        """选择放置模式: Pole"""
        log.info("选择放置模式: Pole")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_location_pole"))

    def click_location_monitor(self):
        """选择放置模式: Monitor"""
        log.info("选择放置模式: Monitor")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_location_monitor"))

    def click_location_bracket(self):
        """选择放置模式: Bracket"""
        log.info("选择放置模式: Bracket")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_location_bracket"))

    # === TWS Mono Tabs ===
    def click_tws_primary(self):
        """点击 Master TWS: Primary"""
        log.info("点击 Master TWS: Primary")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_primary"))

    def click_tws_secondary(self):
        """点击 Master TWS: Secondary"""
        log.info("点击 Master TWS: Secondary")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_secondary"))

    # === 音乐风格模式 (Mode) 操作 ===
    def click_mode_normal(self):
        """选择音乐模式: Normal"""
        log.info("选择音乐模式: Normal")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_normal_mode"))

    def click_mode_live(self):
        """选择音乐模式: Live"""
        log.info("选择音乐模式: Live")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_live_mode"))

    def click_mode_club(self):
        """选择音乐模式: Club"""
        log.info("选择音乐模式: Club")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_club_mode"))

    def click_mode_speech(self):
        """选择音乐模式: Speech"""
        log.info("选择音乐模式: Speech")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_speech_mode"))

    # === 通用滑块拖动方法 ===
    def _get_slider_and_thumb(self, slider_id):
        """通用方法：动态获取指定 ID 的进度条全长和滑块小白点"""
        # 首先确保该滑块在屏幕上可见（如果不可见，自动滑动寻找）
        self.swipe_find_element((AppiumBy.ID, slider_id))
        
        image_views = self.driver.find_elements(AppiumBy.XPATH, f"//*[@resource-id='{slider_id}']/android.widget.ImageView")
        if not image_views:
            raise Exception(f"无法在 {slider_id} 中找到 ImageView")
            
        # 记录日志，供调试排查
        log_str = f"🔍 {slider_id} 找到 {len(image_views)} 个 ImageView:"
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

    def _drag_slider(self, slider_id, percentage, duration=800):
        """通用拖动滑块逻辑"""
        if percentage < -30: percentage = -30
        if percentage > 130: percentage = 130
        
        slider, thumb = self._get_slider_and_thumb(slider_id)
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        
        end_x = int(slider.location['x'] + slider.size['width'] * (percentage / 100.0))
        
        # 确保不会拖动到屏幕外面导致 Appium 报错
        screen_width = self.driver.get_window_size()['width']
        end_x = max(10, min(end_x, screen_width - 10))
        
        log.info(f"📏 准备拖动 {slider_id}: 从 ({start_x}, {start_y}) 到 ({end_x}, {start_y}), target {percentage}%")
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

    # === Volume (主音量) 操作 ===
    def click_volume_mute(self):
        """点击音量静音/取消静音按钮"""
        log.info("点击主音量 Mute 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_volume_mute"))

    def click_volume_sub(self):
        """点击音量减小按钮 (-)"""
        log.info("点击音量减小按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_volume_sub"))

    def click_volume_add(self):
        """点击音量增大按钮 (+)"""
        log.info("点击音量增大按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_volume_add"))

    def get_volume_value(self):
        """读取音量值文本"""
        log.info("读取 Master 页面 Volume 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_master_volume_value"))

    def drag_volume_random(self, percentage, duration=800):
        """拖动 Volume 音量条到指定百分比"""
        log.info(f"将 Volume 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_volume", percentage, duration)

    # === Delay (延迟) 操作 ===
    def click_delay_sub(self):
        """点击延迟减小按钮 (-)"""
        log.info("点击延迟减小按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_delay_sub"))

    def click_delay_add(self):
        """点击延迟增大按钮 (+)"""
        log.info("点击延迟增大按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_master_delay_add"))

    def get_delay_value(self):
        """读取延迟值文本 (例如: '0.0m/0.0ms')"""
        log.info("读取 Master 页面 Delay 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_master_delay_value"))

    def drag_delay_random(self, percentage, duration=500):
        """拖动 Delay 音量条到指定百分比"""
        log.info(f"将 Delay 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_delay", percentage, duration)

    def drag_delay_to_max(self, duration=500):
        """拖动 Delay 音量条到最大"""
        log.info("将 Delay 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_delay", 100, duration)

    def drag_delay_to_min(self, duration=500):
        """拖动 Delay 音量条到最小"""
        log.info("将 Delay 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_delay", 0, duration)

    # === HPF 操作 ===
    def get_hpf_value(self):
        """读取 HPF 值文本 (例如: '20 Hz')"""
        log.info("读取 Master 页面 HPF 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_master_hpf_value"))

    def drag_hpf_random(self, percentage, duration=500):
        """拖动 HPF 条到指定百分比"""
        log.info(f"将 HPF 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_hpf", percentage, duration)

    def drag_hpf_to_max(self, duration=500):
        """拖动 HPF 条到最大"""
        log.info("将 HPF 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_hpf", 100, duration)

    def drag_hpf_to_min(self, duration=500):
        """拖动 HPF 条到最小"""
        log.info("将 HPF 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_master_hpf", 0, duration)

    # === Ducking 操作 ===
    def click_ducking_entrance(self):
        """点击进入 Ducking 页面"""
        log.info("点击 Ducking 区域，进入 Ducking 页面")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/layout_cobalt_master_ducking"))
