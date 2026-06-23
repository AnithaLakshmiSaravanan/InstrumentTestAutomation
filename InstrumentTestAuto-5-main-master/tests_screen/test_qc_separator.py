
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import (
    QC_MENU_SCREEN, TEST_RESULT_SCREEN
)
from framework.test.base_constants import (
    MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR, BACKGROUND_COLOR
)


class TestQCSeparator(BaseTestGeneral):
    # tests that the line separators on the QC result details screen are
    # present, the correct colour, and have correct indentation
    def test_qc_separator(self):
        self.log_start("QC Separator Test")

        # match the loaded Lot Cal File
        self.override_strip_barcode("0100586")
        self.logging.info("overridden test strip number")

        # load the lot cal file, log in, and run QC Test
        self.execute_dry_lcf(
            log_in=True,
            sample_type="Nasal",
            assay="covid",
            lot_file="dry_lcfs/Dry_S-RD-DOUT-00089_SARS-CoV-2 _Flu_AB.lct",
            qc_lot_number="2235050505000160",
            qc_level=self.po.quality_control.qc_level_1
        )
        self.logging.info("Ran QC Test; navigate to QC Test Screen")

        # *******************
        # NAVIGATION
        # *******************

        # press QC Test button
        self.touch_ui_object(self.po.home_screen.quality_control_button,
                             wait_for=QC_MENU_SCREEN)
        self.logging.info("On 'QC Test' Screen, navigate to result history")

        # click `QC Results History` menu item
        self.touch_ui_object(self.po.quality_control.qc_result_history_detail,
                             wait_for="LOG: found ")
        self.logging.info("On QC 'result history' screen, press first result")
        # for debugging
        # self.screenshot_to_log(title="1.result_history_screen")

        # click the first result in the QC Result History list to get to
        #   the result details screen
        self.touch_ui_object(self.po.result_history.first_result,
                             wait_for=TEST_RESULT_SCREEN)
        self.logging.info("On 'QC Test' result screen, get result detail")
        # for debugging
        # self.screenshot_to_log(title="2.first_result_history_detail")

        # click on a result to drill down into result details
        self.po.result_history.result_detail.touch(wait_for=TEST_RESULT_SCREEN)
        self.logging.info("On result detail screen")
        # for debugging
        # self.screenshot_to_log(title="3.full_result_detail_screen")

        # *******************
        # EXAMINE PIXELS
        # *******************

        # screen pixel constants
        X_COORD_START = 0
        X_COORD_END = 479
        Y_COORD_START = 0
        Y_COORD_END = 800
        SEPARATOR_START_PIXEL = 15

        # on the result breakdown screen, get last col pixels
        final_column_pixels = self.get_pixels(X_COORD_END, Y_COORD_START,
                                              X_COORD_END, Y_COORD_END)
        final_col = final_column_pixels[X_COORD_END]

        separators = [y for y, pix in final_col.items()
                      if pix == MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR]
        self.logging.info(f"y coords for separators: {separators}")

        # ignore first few separators as they're for the page headings
        assert len(separators) > 3, (
            f"Expected at least 4 separator lines in final column, but found "
            f"{len(separators)}: {separators}"
        )
        target_y_coord = separators[3]

        # get the first 16 pixels of the row.
        # expectation is final one is separator, others are background
        separator_row_pixels = self.get_pixels(X_COORD_START,
                                               target_y_coord,
                                               SEPARATOR_START_PIXEL,
                                               target_y_coord)
        self.logging.info(
            f"x coords for our separator row: {separator_row_pixels}")

        pixel_list = []
        for x, column in separator_row_pixels.items():
            for y, pixel in column.items():
                pixel_list.append(pixel)

        # *******************
        # ASSERTIONS
        # *******************

        assert (
            pixel_list[-1] == MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR
        ), (
            "Expected separator line colour at end of row, "
            f"but got {pixel_list[-1]}"
        )
        assert all(
            pixel == BACKGROUND_COLOR
            for pixel in pixel_list[:-1]
        ), (
            "Expected white pixels for result details separator row "
            f"except at end, but got {pixel_list}"
        )

        self.log_complete()
