from framework.assay_general.constants import ADMIN_PWD
from framework.test.test import BaseTestCase


class TestDrag(BaseTestCase):

    def test_drag_functionality(self):
        self.log_start('Drag Settings screen Test')

        self.do_login(ADMIN_PWD)
        self.touch_ui_object(self.po.home_screen.settings_button,
                             wait_for="SCRN_STG_MENU1")

        self.drag(240, 710, offsety=-300, steps=10, test_step=True)

        # Try and hit factory reset button which should now be visible
        self.touch_ui_object(((240, 810), (1, 1)),
                             wait_for="EVENT:{SOURCE:GUI,ID:0,NAME:Factory reset",
                             test_step=True)

        self.log_complete()
