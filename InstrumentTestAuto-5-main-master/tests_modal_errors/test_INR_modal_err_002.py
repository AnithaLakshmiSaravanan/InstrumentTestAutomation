'''
Created on 31TH mAY 2018

@author: LM
'''


from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.TR_File import TestResultFile

from framework.assay_general.constants import (ANIM_MED_WAIT, ANIM_MIN_WAIT, ERROR_CODE_DOOR_OPEN)


class TestInrModalErr002(BaseTestInr):


    def _trigger_modal_error_002(self):
        return self._open_the_door(wait_for=UI_STRINGS.MODAL_ERROR_002_GUI,
                                   test_step=False)


    def _clear_modal_error_002_and_complete_to_end(self):
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error002)
        self.sleep(ANIM_MIN_WAIT)
        
        self.complete_to_end(open_the_door=False)
        

    @staticmethod
    def _verify_test_error_code():
        """ A test result file is interpreted as invalid if testErrorCode is non-zero.
            :return: true if last test result is invalid
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_error_code == int(ERROR_CODE_DOOR_OPEN)


    def test_INR_low_smoke_modal_err_002(self):
        '''INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process till a modal error is generated.

        The error here is triggered by opening the UUT door before authorised

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is running an INR assay
            Given the sample has been added
            Given the door is closed
            When the door is opened before Test Progress is finished
            Then a modal error 002 pop up is displayed and the test is aborted

        '''

        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Modal Error 002')

        # Steps 4 - 17 in TC-363
        self.inr_setup_no_patient()

        # Steps 18 - 19 in TC-363
        assert self._trigger_modal_error_002(), 'ERROR: Modal error 002 not found'

        # Steps 30 - 24 in TC-363
        self._clear_modal_error_002_and_complete_to_end()

        self.sleep(ANIM_MED_WAIT)

        # Steps 25 - 28 in TC-363
        test_error_code = self._verify_test_error_code()

        assert test_error_code, 'ERROR: Incorrect error code in Test Results'

        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, Modal Error 002')
