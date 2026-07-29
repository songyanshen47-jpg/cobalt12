# pages/ducking_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class DuckingPage(BasePage):
    """Ducking (闪避功能) 控制页面"""

    def __init__(self, driver):
        super().__init__(driver)

    # === 导航栏操作 ===
    def get_title_text(self):
        """读取顶部导航栏的标题文本 (例如: 'Ducking')"""
        log.info("读取 Ducking 页面的标题文本")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_ducking"))

    def click_back_button(self):
        """点击左上角的返回按钮"""
        log.info("点击 Ducking 页面的返回按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_nav_back"))

    # === Switch 开关 ===
    def click_switch(self):
        """点击 Ducking 总开关"""
        log.info("点击 Ducking 总开关 (Switch)")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_switch"))

    # === Source 选择 ===
    def click_source_ch1(self):
        """选择 Source: CH1"""
        log.info("选择 Ducking Source 为 CH1")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1"))

    def click_source_ch2(self):
        """选择 Source: CH2"""
        log.info("选择 Ducking Source 为 CH2")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch2"))

    def click_source_ch1_ch2(self):
        """选择 Source: CH1+CH2"""
        log.info("选择 Ducking Source 为 CH1+CH2")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_ducking_ch1_2"))

    # === 通用滑块拖动方法 ===
    def _get_slider_and_thumb(self, slider_id):
        """通用方法：动态获取指定 ID 的进度条全长和滑块小白点"""
        # 首先确保该滑块在屏幕上可见
        self.swipe_find_element((AppiumBy.ID, slider_id))
        
        image_views = self.driver.find_elements(AppiumBy.XPATH, f"//*[@resource-id='{slider_id}']/android.widget.ImageView")
        if not image_views:
            raise Exception(f"无法在 {slider_id} 中找到 ImageView")
            
        log_str = f"🔍 {slider_id} 找到 {len(image_views)} 个 ImageView:"
        for i, iv in enumerate(image_views):
            log_str += f"\n   [{i}] size={iv.size}, loc={iv.location}"
        log.info(log_str)
        
        # 无论顺序如何，Thumb（按钮）永远是高度最大的元素
        thumb = max(image_views, key=lambda iv: iv.size['height'])
        
        # 剩下的元素中，总轨道(Slider)永远是宽度最大的元素
        remaining = [iv for iv in image_views if iv != thumb]
        slider = max(remaining, key=lambda iv: iv.size['width']) if remaining else thumb
        
        log.info(f"👉 智能锁定: Slider={slider.size}, Thumb={thumb.size} loc={thumb.location}")
            
        return slider, thumb

    def _drag_slider(self, slider_id, percentage, duration=800):
        """通用拖动滑块逻辑，支持越界保护"""
        if percentage < -30: percentage = -30
        if percentage > 130: percentage = 130
        
        slider, thumb = self._get_slider_and_thumb(slider_id)
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        
        end_x = int(slider.location['x'] + slider.size['width'] * (percentage / 100.0))
        
        screen_width = self.driver.get_window_size()['width']
        end_x = max(10, min(end_x, screen_width - 10))
        
        log.info(f"📏 准备拖动 {slider_id}: 从 ({start_x}, {start_y}) 到 ({end_x}, {start_y}), target {percentage}%")
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

    # === Threshold 操作 ===
    def get_threshold_value(self):
        """读取 Threshold 值文本 (例如: '-30 dB')"""
        log.info("读取 Ducking 页面 Threshold 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ducking_threshold_value"))

    def drag_threshold_random(self, percentage, duration=500):
        """拖动 Threshold 条到指定百分比"""
        log.info(f"将 Threshold 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_threshold", percentage, duration)

    def drag_threshold_to_max(self, duration=500):
        """拖动 Threshold 条到最大"""
        log.info("将 Threshold 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_threshold", 100, duration)

    def drag_threshold_to_min(self, duration=500):
        """拖动 Threshold 条到最小"""
        log.info("将 Threshold 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_threshold", 0, duration)

    # === Range 操作 ===
    def get_range_value(self):
        """读取 Range 值文本 (例如: '-12 dB')"""
        log.info("读取 Ducking 页面 Range 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ducking_range_value"))

    def drag_range_random(self, percentage, duration=500):
        """拖动 Range 条到指定百分比"""
        log.info(f"将 Range 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_range", percentage, duration)

    def drag_range_to_max(self, duration=500):
        """拖动 Range 条到最大"""
        log.info("将 Range 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_range", 100, duration)

    def drag_range_to_min(self, duration=500):
        """拖动 Range 条到最小"""
        log.info("将 Range 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_range", 0, duration)

    # === Release 操作 ===
    def get_release_value(self):
        """读取 Release 值文本 (例如: '200 ms')"""
        log.info("读取 Ducking 页面 Release 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_ducking_release_value"))

    def drag_release_random(self, percentage, duration=500):
        """拖动 Release 条到指定百分比"""
        log.info(f"将 Release 条拖动到 {percentage}%")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_release", percentage, duration)

    def drag_release_to_max(self, duration=500):
        """拖动 Release 条到最大"""
        log.info("将 Release 条拖动到最大")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_release", 100, duration)

    def drag_release_to_min(self, duration=500):
        """拖动 Release 条到最小"""
        log.info("将 Release 条拖动到最小")
        self._drag_slider("com.tonwel.cobalt:id/slider_cobalt_ducking_release", 0, duration)
