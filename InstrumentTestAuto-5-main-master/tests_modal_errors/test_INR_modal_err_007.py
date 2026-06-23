'''
Created on 31TH mAY 2018

@author: LM
'''


from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr

from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES
from framework.assay_general.constants import (INSERT_STRIP_SCREEN, GENERAL_USER_PWD,
                                               STRIP_INSERTED_ACK, WHOLE_BLOOD_FILTER)


MINIMAL_PAUSE = 1


class TestInrModalErr007(BaseTestInr):

    def test_INR_low_smoke_modal_err_007(self):
        '''INR Simulated Smoke Test, Modal error 007 (strip state incorrect)

        This test steps through the INR process till a modal error is generated.

        The error here is triggerred by inserting a strip before logging into the UUT

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are conterolled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the Instrument is displaying the HOME page,
            Given a strip is inserted in the instrument,
            When the patient test button is pressed,
            Then the UUT displays a modal error
            And promtps the user to remove the strip before continuing

        '''
        self.log_start('test_modal_error_007')
        self.logging.info(
            '*** Test Start: INR Simulated Smoke Test, Modal Error 007')

        # Insert strip to generate error
        self.wait_for_serial_output(STRIP_INSERTED_ACK,
                                    test_step=True,
                                    wrapped_command=self.strip.insert_strip
                                    )

        # Log in
        self.touch_ui_object(
            self.po.login.password_field_log1stand, wait_for='NAME:SCRN_LOGIN2', timeout=10)

        self.text_entry(GENERAL_USER_PWD)

        assert self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_007_GUI,
                                           test_step=False,
                                           wrapped_command=self.touch_ui_object(
                                               self.po.keyboard.login)
                                           )

        self.sleep(MINIMAL_PAUSE)

        self.touch_ui_object(self.po.errors.ok_button_error007)

        self.wait_for_serial_output(INSERT_STRIP_SCREEN,test_step=True)

        self._open_the_door()

        self.remove_strip_and_close_door()

        self._wait_for_home_screen()

        # run assay
        self.inr_setup_no_patient_no_login()

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES,
                                                  LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        self.logging.info(
            '*** Test Complete: INR Simulated Smoke Test, Modal Error 007')
