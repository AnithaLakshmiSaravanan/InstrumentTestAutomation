'''
Created on 14 March 2019

@author: TP

'''

from __future__ import absolute_import
from framework.inr.base_test_inr import BaseTestInr


class TestInrSampleTooLate(BaseTestInr):


    def _trigger_error_and_complete_to_end(self):

        self.self_check_before_inr()

        self.wait_for_serial_output(
            'ERROR_DXRUNNER_FILL_TIMEOUT',
            timeout=245,
            test_step=True,
            )

        self.sleep(5)

        self.touch_ui_object(self.po.errors.ok_button_error016)

        self.sleep(2)

        self.complete_to_end(wait_for_test_screen=False, finish_from_test_result=False, open_the_door=False)


    def test_INR_assay_sample_not_found(self):
        '''INR Simulated Test, Sample not found

        This test steps through the INR process to the point of
       generating the correct error for sample not found

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            But sample is added too late
            The instrument will display the correct
            Error message and prompt user to
            remove the strip and close the door.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        self.logging.info(
            '*** Test Start: Verify sample added too late.')

        self.inr_setup_with_patient_user_setup()

        self._trigger_error_and_complete_to_end()

        self.logging.info(
            '*** Test Complete: Verify sample added too late.')
