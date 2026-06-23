import datetime

from PIL import Image

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import QC_STATUS_SCREEN, QC_MENU_SCREEN
from framework.page_objects.ui_object import UIObject

POLICY_ENABLE = ["TestType 3 0 0",
                 "QCBasis 2",
                 "QCRequireLot 0",
                 "QCRequireAfterN 1",
                 "QCnValue 20",
                 "QCManagement 0"]

STATUS_BAR_OBJECTS = {
    "clock": UIObject((9, 6), (50, 22)),
    "battery_icon": UIObject((439, 6), (28, 22)),
    "battery_percent": UIObject((422, 6), (15, 22)),
    "build_type": UIObject((102, 6), (50, 22)),
    }
RED_STATUS_BAR_COLOUR = (0xCC, 0x00, 0x33)
WHITE_STATUS_BAR_COLOUR = (0x00, 0x00, 0x00)
GENERATE_GOLDEN_IMAGES = False  # Set to True to generate golden images, False to compare against existing ones


class TestStatusBar(BaseTestGeneral):

    def setup(self):
        # For each test, standard time will be noon on the day the test started, so clock is always the same
        self.reference_time = datetime.datetime.now()
        self.noon_time = self.reference_time.replace(hour=12, minute=0, second=0, microsecond=0)

    def teardown(self):
        self.restore_time()

    def set_noon(self):
        self.set_instrument_time(self.noon_time)

    def restore_time(self):
        self.logging.info("Restore time to now")
        self.set_instrument_time(datetime.datetime.now())
        restored_time = self.get_instrument_time()
        self.logging.info("Time now {}".format(restored_time))

    def test_status_bar(self):
        self.log_start("Status Bar Visibility Test", "Release-CI")

        self.settings_add_and_load(POLICY_ENABLE)

        self.do_login_admin()
        self.touch_ui_object(self.po.home_screen.quality_control_button, wait_for=QC_MENU_SCREEN)
        self.set_noon()
        self.touch_ui_object(self.po.quality_control.qc_status_if_policy_set, wait_for=QC_STATUS_SCREEN)

        # Now, check that battery icon and % are there, colour is red
        # we set time to known value to make it easier.
        for name, ui_obj in STATUS_BAR_OBJECTS.items():
            self.logging.info("Checking status bar object: {}".format(name))
            screenshot = self.rgb_dict_to_image(ui_obj.get_pixels(f"status_{name}"))
            try:
                png_img = Image.open(f"tests_screen/status_{name}.png").convert('RGB')
                assert png_img == screenshot or GENERATE_GOLDEN_IMAGES, \
                    f"Status bar object {name} does not match golden image"
            except FileNotFoundError:
                self.logging.info(f"Reference image not found for {name}")
                # If we are generating golden images on this run, don't stop on missing reference images
                assert GENERATE_GOLDEN_IMAGES, f"Reference image not found for {name}"

        self.log_complete()
