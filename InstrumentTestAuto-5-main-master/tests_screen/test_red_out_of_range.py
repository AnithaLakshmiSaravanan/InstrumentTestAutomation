from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import HOME_SCREEN_INDICATOR, TEST_RESULT_SCREEN
from framework.page_objects.ui_object import UIObject
from framework.test.screenshot_delimiters import START_SCREENSHOT, END_SCREENSHOT

LOT_FILE = "framework/nfc/tag_files/tag_binaries/dry_lcfs/out_of_range.lct"
result_box = UIObject(160, 343, 160, 94)
RED_RESULT_COLOUR = (0xcc, 0x00, 0x33)
PIXELS_NEEDED_TO_ASSERT = 50


class TestRedOutOfRange(BaseTestGeneral):

    def finish_test(self):
        self.complete_to_end(wait_for_test_screen=False)

    def check_for_red(self):
        self.logging.info(START_SCREENSHOT)
        pixels = result_box.get_pixels()
        self.logging.info(END_SCREENSHOT)

        red_count = self.how_many_red_pixels(pixels)

        assert red_count >= PIXELS_NEEDED_TO_ASSERT, f"Red pixel count too low: {red_count}"
        self.logging.info(f"Red pixel count: {red_count}")

    @staticmethod
    def colour_match(pix_a, pix_b, tolerance=15):
        """
        Return True if the two colours match within the given tolerance
        aliasing and alpha can cause variations in the actual final colour
        POCBUG-2449 describes the issue
        """
        return all(abs(a - b) <= tolerance for a, b in zip(pix_a, pix_b))

    @staticmethod
    def how_many_red_pixels(pixels):
        red_count = 0
        for stripe in pixels.values():
            for pixel in stripe.values():
                if TestRedOutOfRange.colour_match(pixel, RED_RESULT_COLOUR):
                    red_count += 1
        return red_count

    def test_red_out_of_range(self):
        self.log_start("Out of range quantitative test result is displayed in red")

        self.do_login_admin()

        for sample, indicator in (('plasma', "<"), ('capillary', ">")):
            # Plasma is a too low result, capillary is a too high result
            self.run_dry_patient_test(
                lot_file=LOT_FILE,
                test_type='crp',
                sample_type=sample,
                stop_at_result=True
            )

            self.logging.info(f"Test result, check part of screen for red colour:"
                              f" sample: {sample} range type: {indicator}")
            self.check_for_red()

            self.finish_test()

            self.touch_ui_object(self.po.home_screen.result_history_button, wait_for="LOG: found")
            self.touch_ui_object(self.po.result_history.first_result, wait_for=TEST_RESULT_SCREEN)

            self.logging.info(f"Result history, check part of screen for red colour:"
                              f" sample: {sample} range type: {indicator}")
            self.check_for_red()

            results = self.get_results_from_last_tr()
            assert any(indicator in result for result in results), "Result does not contain expected indicator"

            # Back to home screen
            self.touch_ui_object(self.po.result_history.back_button)
            self.touch_ui_object(self.po.result_history.home_button, wait_for=HOME_SCREEN_INDICATOR, test_step=True)

            # Ready to reload lot file
            self.delete_lot_files()

        self.log_complete()
