# pages/setting_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class SettingPage(BasePage):
    """Setting (设置) 控制页面及固件升级子页面"""

    def __init__(self, driver):
        super().__init__(driver)

    # === Auto Dim (自动息屏) ===
    def click_auto_dim_switch(self):
        """点击 Auto Dim 开关"""
        log.info("点击 Auto Dim 开关")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_auto_dim"))

    # === Front LED (前置指示灯) ===
    def click_front_led_on(self):
        """选择 Front LED: On"""
        log.info("选择 Front LED: On")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_on"))

    def click_front_led_off(self):
        """选择 Front LED: Off"""
        log.info("选择 Front LED: Off")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_off"))

    def click_front_led_limit(self):
        """选择 Front LED: Limit"""
        log.info("选择 Front LED: Limit")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_frontLed_limit"))

    # === TWS Mono Tabs ===
    def click_tws_primary(self):
        """点击 Setting TWS: Primary"""
        log.info("点击 Setting TWS: Primary")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_primary"))

    def click_tws_secondary(self):
        """点击 Setting TWS: Secondary"""
        log.info("点击 Setting TWS: Secondary")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_secondary"))

    # === Output Mode (输出模式) ===
    def click_output_mode_mixout(self):
        """选择 Output Mode: Mixout"""
        log.info("选择 Output Mode: Mixout")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_output_mixout"))

    def click_output_mode_linkout(self):
        """选择 Output Mode: Linkout"""
        log.info("选择 Output Mode: Linkout")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_cobalt_setting_output_linkOut"))

    # === Manual (说明书) ===
    def click_manual_entrance(self):
        """点击 Manual，进入说明书页面"""
        log.info("点击 Manual 进入说明书页面")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/layout_cobalt_setting_manual"))

    # === Firmware Version (主页外层) ===
    def get_firmware_version_msg(self):
        """读取主页上显示的固件版本信息 (如 'Ver2.0.9')"""
        log.info("读取主页上显示的固件版本信息")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cobalt_setting_fir_version_msg"))

    def click_firmware_version_entrance(self):
        """点击 Firmware Version，进入固件升级子页面"""
        log.info("点击 Firmware Version 进入固件升级页面")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/layout_cobalt_setting_fir_ver"))

    # ==========================================
    # === 固件升级子页面 (Firmware Update Page) ===
    # ==========================================

    def get_firmware_page_title(self):
        """读取固件升级页面的标题"""
        log.info("读取固件升级页面的标题")
        # 由于你的节点里没有 resource-id，我们采用 text 文本或通用的 xpath 来抓取
        return self.get_text((AppiumBy.XPATH, "//android.widget.TextView[@text='Firmware Version']"))

    def click_firmware_page_back(self):
        """点击固件升级页面的返回按钮"""
        log.info("点击固件升级页面的返回按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_fir_ver_nav_back"))

    def get_current_firmware_version(self):
        """读取 Current Version (当前版本)"""
        log.info("读取 Current Version (当前版本)")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_cur_fir_version_msg"))

    def get_newest_firmware_version(self):
        """读取 Newest Version (最新版本)"""
        log.info("读取 Newest Version (最新版本)")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_newest_fir_version_msg"))

    def click_download_firmware(self):
        """点击固件 Download 按钮"""
        log.info("点击固件 Download 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_download"))
