# pages/scene_page.py
from appium.webdriver.common.appiumby import AppiumBy
from base.base_page import BasePage
from utils.logger import log

class ScenePage(BasePage):
    """Scene (场景) 页面"""

    def __init__(self, driver):
        super().__init__(driver)

    # === 表头及基础信息 ===
    def get_name_header(self):
        """读取表头: Name"""
        log.info("读取表头: Name")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_name"))

    def get_tws_mode_header(self):
        """读取表头: TWS Mode"""
        log.info("读取表头: TWS Mode")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_scene_twsMode"))

    # === 场景列表操作 ===
    def get_all_scene_names(self):
        """获取所有场景的名称列表"""
        log.info("获取所有场景名称")
        elements = self.find_elements((AppiumBy.ID, "com.tonwel.cobalt:id/tv_scene_name"))
        return [el.text for el in elements]

    def _get_scene_xpath(self, scene_name):
        """获取指定名称场景的 XPath 定位"""
        return f"//android.widget.RelativeLayout[@resource-id='com.tonwel.cobalt:id/layout_scene'][.//android.widget.TextView[@resource-id='com.tonwel.cobalt:id/tv_scene_name' and @text='{scene_name}']]"

    def click_scene(self, scene_name):
        """点击指定名称的场景 (选中该场景)"""
        log.info(f"点击场景: {scene_name}")
        locator = (AppiumBy.XPATH, self._get_scene_xpath(scene_name))
        return self.click(locator)

    def get_scene_tws_mode(self, scene_name):
        """读取指定场景的 TWS Mode 值 (例如: 'Single')"""
        log.info(f"读取场景 {scene_name} 的 TWS Mode")
        xpath = f"{self._get_scene_xpath(scene_name)}//android.widget.TextView[@resource-id='com.tonwel.cobalt:id/tv_tws_mode']"
        return self.get_text((AppiumBy.XPATH, xpath))

    def click_delete_scene(self, scene_name):
        """点击指定自定义场景的删除按钮 (垃圾桶)"""
        log.info(f"点击删除场景: {scene_name}")
        xpath = f"{self._get_scene_xpath(scene_name)}//android.widget.ImageView[@resource-id='com.tonwel.cobalt:id/btn_scene_del']"
        return self.click((AppiumBy.XPATH, xpath))

    def click_add_scene_button(self):
        """点击最下方的添加场景按钮 (+)"""
        log.info("点击添加场景按钮 (+)")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_scene_add"))

    # === 添加场景弹窗 (Save Scene Copy) ===
    def get_add_popup_title(self):
        """读取添加弹窗的标题"""
        log.info("读取添加弹窗的标题")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_title"))

    def get_add_popup_msg(self):
        """读取添加弹窗的提示词"""
        log.info("读取添加弹窗的提示词")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_msg"))

    def input_scene_name(self, name):
        """
        在输入框中输入新的场景名称。
        (BasePage的 input_text 方法内部已经自带了先 clear() 清除内容，然后再 send_keys() 的通用逻辑)
        """
        log.info(f"点击输入框并输入新场景名称: {name}")
        return self.input_text((AppiumBy.ID, "com.tonwel.cobalt:id/et_scene_name"), name)

    def click_add_popup_cancel(self):
        """点击添加弹窗的 Cancel 按钮"""
        log.info("点击添加弹窗的 Cancel 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_save_scene_cancel"))

    def click_add_popup_ok(self):
        """点击添加弹窗的 OK 按钮"""
        log.info("点击添加弹窗的 OK 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_save_scene_ok"))

    # === 删除确认弹窗 ===
    def get_delete_popup_msg(self):
        """读取删除确认弹窗的提示词 (例如 'Scenario xxx will be deleted. Are you sure?')"""
        log.info("读取删除确认弹窗提示词")
        return self.get_text((AppiumBy.ID, "com.tonwel.cobalt:id/tv_invalid_popup_msg"))

    def click_delete_popup_cancel(self):
        """点击删除确认弹窗的 Cancel 按钮"""
        log.info("点击删除弹窗的 Cancel 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_invalid_popup_black"))

    def click_delete_popup_ok(self):
        """点击删除确认弹窗的 OK 按钮"""
        log.info("点击删除弹窗的 OK 按钮")
        return self.click((AppiumBy.ID, "com.tonwel.cobalt:id/btn_invalid_popup_green"))
