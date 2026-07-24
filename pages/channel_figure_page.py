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

    def _get_channel_slider_and_thumb(self):
        """获取 Channel 音量进度条和滑块小白点"""
        slider_container_id = "com.tonwel.cobalt:id/slider_channel_volume"
        # 首先确保该滑块在屏幕上可见
        self.swipe_find_element((AppiumBy.ID, slider_container_id))
        
        image_views = self.driver.find_elements(AppiumBy.XPATH, f"//*[@resource-id='{slider_container_id}']/android.widget.ImageView")
        if len(image_views) >= 3:
            # 按钮不在最左侧：[0]=全长, [1]=填充距离, [2]=按钮(thumb)
            slider = image_views[0]
            thumb = image_views[2]
        elif len(image_views) == 2:
            # 按钮在最左侧：[0]=按钮(thumb), [1]=全长
            thumb = image_views[0]
            slider = image_views[1]
        else:
            raise Exception(f"无法解析滑块组件布局: {slider_container_id}")
        return slider, thumb

    def drag_channel_volume_to_max(self, duration=500):
        """将 Channel 音量条滑块拖动到最大位置 (最右侧)"""
        log.info("将 Channel 音量条拖动到最大位置")
        slider, thumb = self._get_channel_slider_and_thumb()
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        end_x = int(slider.location['x'] + slider.size['width'])
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

    def drag_channel_volume_to_min(self, duration=500):
        """将 Channel 音量条滑块拖动到最小位置 (最左侧)"""
        log.info("将 Channel 音量条拖动到最小位置")
        slider, thumb = self._get_channel_slider_and_thumb()
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        end_x = int(slider.location['x'])
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

    def drag_channel_volume_random(self, percentage, duration=500):
        """
        将 Channel 音量条滑块拖动到指定的物理位置比例
        :param percentage: 0-100 的数值
        """
        if percentage < 0: percentage = 0
        if percentage > 100: percentage = 100
        log.info(f"将 Channel 音量条拖动到 {percentage}% 的物理位置")
        slider, thumb = self._get_channel_slider_and_thumb()
        start_x = int(thumb.location['x'] + thumb.size['width'] / 2)
        start_y = int(thumb.location['y'] + thumb.size['height'] / 2)
        end_x = int(slider.location['x'] + slider.size['width'] * (percentage / 100.0))
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)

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
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_lc_sel"))

    def click_eq_point_1_toggle(self):
        """点击开启/关闭 EQ 频段 1 效果"""
        log.info("点击开启/关闭 EQ 频段 1 效果")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_1_sel"))

    def click_eq_point_2_toggle(self):
        """点击开启/关闭 EQ 频段 2 效果"""
        log.info("点击开启/关闭 EQ 频段 2 效果")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_2_sel"))

    def click_eq_point_3_toggle(self):
        """点击开启/关闭 EQ 频段 3 效果"""
        log.info("点击开启/关闭 EQ 频段 3 效果")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_3_sel"))

    def click_eq_point_4_toggle(self):
        """点击开启/关闭 EQ 频段 4 效果"""
        log.info("点击开启/关闭 EQ 频段 4 效果")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_point_4_sel"))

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
    def get_hz_value(self):
        """读取当前选中频段的 Hz 频率值"""
        log.info("读取当前选中频段的 Hz 频率值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_hz_value"))

    def get_treble_value(self):
        """读取 Treble (高音) 增益值"""
        log.info("读取 Treble (高音) 增益值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_treble_value"))

    def get_bass_value(self):
        """读取 Bass (低音) 增益值"""
        log.info("读取 Bass (低音) 增益值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_bass_value"))

    def get_gain_value(self):
        """读取当前选中频段的 GAIN (增益) 值"""
        log.info("读取当前选中频段的 GAIN (增益) 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_gain_value"))

    def get_q_factor_value(self):
        """读取当前选中频段的 Q factor 值"""
        log.info("读取当前选中频段的 Q factor 值")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_q_value"))

    # === 底部导航栏 ===
    def click_navbar_channel(self):
        """点击底部导航栏: Channel"""
        log.info("点击底部导航栏: Channel")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_navbar_channel"))

    def is_navbar_channel_selected(self):
        """检查底部导航栏 Channel 光标是否显示"""
        log.info("检查底部导航栏 Channel 光标是否显示")
        return self.is_element_visible((AppiumBy.ID, "com.tonwel.cobalt:id/line_view_channel"))
