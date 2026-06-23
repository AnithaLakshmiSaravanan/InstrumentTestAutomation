'''
Created on 25 Sep 2017

@author: jgf
'''

from __future__ import absolute_import
import sys

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr_with_persistent_data import BaseTestInr_with_persistent_data
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, REALTIME_CT_NOT_FOUND)

from framework.assay_general.constants import (ANIM_MIN_WAIT, ANIM_MED_WAIT, TEST_SAVE_AND_UPLOAD,
                                               HEATER_MONITOR_COMMAND_COMPLETE, WHOLE_BLOOD_FILTER)

KEY_PRESS_WAIT = ANIM_MIN_WAIT/3
EXPECTED_NUM_RESULTS = 1

class TestInrReenterPatientDetails(BaseTestInr_with_persistent_data):
    '''INR Simulated Smoke Test, INR Re-enter patient details

        This test starts the INR process adding patient details, to the point
        adding a sample. The sample is not added and results
        in an error dialog on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            Given the UUT is ready to measure INR
            The user cancels the test after applying the sample
            The INR test result (failure) is displayed
            The rig can tear down back to the Home Screen

    '''

    def setup(self):
        super(TestInrReenterPatientDetails, self).setup(EXPECTED_NUM_RESULTS)
        self._define_tst_constants()


    def _define_tst_constants(self):
        self.test_constants = {"patientDetails":[{"ID":"1", "FIRST_NAME":"Firstname", "LAST_NAME":"Lastname"},
                                                 {"ID":"2", "FIRST_NAME":"Abcde", "LAST_NAME":"Pqrst"}],
                               "test_2_comment":"Comment1"}


    def complete_to_end(self, results_valid=True, comment=None, accept=True):
        ''' Over-ride the default complete to end to allow the
            test to accept the test results with or without a comment,
            or to reject the result, where a comment is mandatory.
        '''

        self.sleep(ANIM_MED_WAIT)
        if accept:
            if isinstance(comment, str):
                self.touch_ui_object(self.po.test_result.comment_button)
                self.sleep(KEY_PRESS_WAIT)
                self.touch_ui_object(self.po.test_comment.comment_detail)
                self.sleep(KEY_PRESS_WAIT)
                self.touch_ui_object(self.po.test_comment.comment_field)
                self.sleep(KEY_PRESS_WAIT)
                self.text_entry(comment, start_upper=True)
                self.touch_ui_object(self.po.keyboard.enter_button)
                self.sleep(ANIM_MIN_WAIT)        
        else:
            if comment is None: comment = "There needs to be a comment for a reject result"

            self.touch_ui_object(self.po.test_result.comment_button)
            self.sleep(KEY_PRESS_WAIT)

            if results_valid:
                self.touch_ui_object(self.po.test_comment.reject_result_button)
                self.sleep(ANIM_MIN_WAIT)
                self.touch_ui_object(self.po.popups.confirm_button)
                self.sleep(KEY_PRESS_WAIT)

            self.text_entry(comment, start_upper=True)
            self.sleep(KEY_PRESS_WAIT)

            self.touch_ui_object(self.po.keyboard.enter_button)
            self.sleep(ANIM_MIN_WAIT)

        super(TestInrReenterPatientDetails, self).complete_to_end(wait_for_test_screen=False)
        


    def _check_assay_numbers(self, test_file, lot_file_assay_numbers):
        trRBN = test_file.result_block_numbers
        trAssay = [test_file.result_x_assay_number(x) for x in trRBN]

        self.logging.debug("Valid Assay Numbers: {}".format(lot_file_assay_numbers))

        for assay in trAssay:
            if assay not in lot_file_assay_numbers:
                self.logging.debug("_check_assay_numbers: {} was not found in the valid assay numbers".format(assay))
                return False
        return True


    def _check_quantatative_result_as_standard_units(self, test_file):
        trRBN = test_file.result_block_numbers
        for block_number in trRBN:
            analytical_lower_limit = test_file.result_x_analytical_range_lower_limit(block_number)
            analytical_upper_limit = test_file.result_x_analytical_range_upper_limit(block_number)
            quant_res_as_std_units = test_file.result_x_quantitative_results_in_standard_units(block_number)
            raw_value = test_file.result_x_raw_value(block_number)
            conv_factor = test_file.result_x_conversion_factor(block_number)

            if analytical_lower_limit == analytical_upper_limit == 0.0:
                if quant_res_as_std_units != 0:
                    self.logging.debug("{}:: result block {}: value was {}, expected 0".format(sys._getframe().f_code.co_name,
                                                                                               block_number,
                                                                                               quant_res_as_std_units))
                    return False

            elif (quant_res_as_std_units < analytical_lower_limit) or (quant_res_as_std_units > analytical_upper_limit):
                self.logging.debug("{}:: result block {}: value is out of range".format(sys._getframe().f_code.co_name,
                                                                                        block_number))
                return False

            elif (conv_factor * raw_value) != quant_res_as_std_units:
                self.logging.debug("{}:: result block {}: invalid Value: {}. Expected {}".format(sys._getframe().f_code.co_name,
                                                                                                 block_number,
                                                                                                 quant_res_as_std_units,
                                                                                                 int(conv_factor * raw_value)))
                return False

            return True


    def _check_conversion_factor(self, test_file):
        ''' Conversion Factor in the Test Results File comes from the
            network settings file, NOT the Lot File as previously thought.

            This file has not yet been implemented.

            As such the Conversion Factor for each result block will be:
            0.0 if an error was reported
            1.0 if there was no error
        '''
        retVal = True

        trRBN = test_file.result_block_numbers
        for block_number in trRBN:
            conv_factor = test_file.result_x_conversion_factor(block_number)
            errCode = test_file.result_x_error_code(block_number)

            expectVal = 1.0 if errCode == 0 else 0.0

            if conv_factor != expectVal:
                self.logging.warning("{}:: result block {}: invalid Value: {}. Expected {}".format(sys._getframe().f_code.co_name,
                                                                                                block_number,
                                                                                                conv_factor,
                                                                                                expectVal))
                # Don't fail this - It's not yet implemented
                # retVal = False

        return retVal


    def _check_raw_signal_value(self, test_file, audit_log_mes_file):
        retVal = True
        trRBN = test_file.result_block_numbers

        for block_number in trRBN:
            rawSignalValue = test_file.result_x_raw_signal_value(block_number)
            errCode = test_file.result_x_error_code(block_number)
            assayName = test_file.result_x_assay_name(block_number)

            expectedVal = 0.0
            if errCode == 0:
                if "INR" in assayName:
                    # For INR, the raw signal value is the Clot Time found during the INR
                    expectedVal = audit_log_mes_file.clot_time_raw_value()
                elif "HCT" in assayName:
                    # for HCT, the raw signal value is the HCT percent value from HCTCALC
                    expectedVal = audit_log_mes_file.hct_percent_raw_value()

            if abs(rawSignalValue - expectedVal) > 0.001:
                fmtStr = "{}:: result block {}: invalid Value: {}. for assay {}, expected value {}"
                self.logging.debug(fmtStr.format(sys._getframe().f_code.co_name,
                                                 block_number,
                                                 rawSignalValue,
                                                 assayName,
                                                 expectedVal))
                retVal = False

        return retVal


    def _wait_for_pt_inr_error(self):
        assert self.wait_for_serial_output(REALTIME_CT_NOT_FOUND,
                                           timeout=200,
                                           test_step=False
                                           ), 'An INR result was created during the time out test!'

        self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                    timeout=200, test_step=False)


    def _trigger_error_002(self):
        assert self._open_the_door(wait_for=UI_STRINGS.MODAL_ERROR_002_GUI,
                                   test_step=False), 'Door opened during test modal not seen'

        self._close_the_door()


    def _clear_modal_error_002(self):
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.errors.ok_button_error002)
        self.sleep(ANIM_MIN_WAIT)

    '''
    .. note:: methods with "test" in the name are entry points for nosetests.
              They are executed in alphabetical order.
              While the test order is defined, they are all
              initiated simultaneously before any tests are run
    '''

    def test_000_initialization(self):
        '''INR Simulated Smoke Test, Low INR Range

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate INR result is displayed

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.log_start('test_000_initialization')
        self.logging.info(".... Test Start: test_000_initialization ....")

        '''
        ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        '''
        # Pass 1 with Patient Details and Cancel after confirming sample type
        self.inr_setup_with_patient_user_setup(patient_id=self.test_constants["patientDetails"][0]["ID"],
                                               first_name=self.test_constants["patientDetails"][0]["FIRST_NAME"],
                                               last_name=self.test_constants["patientDetails"][0]["LAST_NAME"])

        self.sleep(ANIM_MED_WAIT)
        self._cancel_running_test(HEATER_MONITOR_COMMAND_COMPLETE)

        self.remove_strip_and_close_door()
        self._wait_for_home_screen()
        self.sleep(ANIM_MIN_WAIT)

        '''
        ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        '''
        # Pass 2 with different Patient Details. Results accepted
        self.inr_setup_with_patient_no_login_lotfile_not_deleted(self.test_constants["patientDetails"][1]["ID"],
                                                                 self.test_constants["patientDetails"][1]["FIRST_NAME"],
                                                                 self.test_constants["patientDetails"][1]["LAST_NAME"])

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        self.complete_to_end(comment=self.test_constants["test_2_comment"])
        assert verdict, 'INR failed to generate result'
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)


    def test_srs_3056_patient_search_id(self):
        self.logging.info(".... Test Start: test_srs_3056_patient_search_id ....")
        test_passed = True
        srs_id = "SRS-3056"
        self.srs_check_initialization(srs_id)

        trFile = self.test_result_sets[0]["trFile"]

        test_passed = self.check_result(trFile.patient_search_id <= 0,
                                        "{}: Test has an invalid patient search id of {}",
                                        (srs_id, trFile.patient_search_id),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3068_3668_free_form_comment_text(self):
        self.logging.info(".... Test Start: test_srs_3068_3668_free_form_comment_text ....")
        test_passed = True
        srs_id = "SRS-3068/SRS-3668"
        self.srs_check_initialization(srs_id)

        trFile = self.test_result_sets[0]["trFile"]

        test_passed = self.check_result(trFile.free_form_comment_text.strip() != self.test_constants["test_2_comment"],
                                        "{}: Test comment text does not match what was expected: '{}'",
                                        (srs_id, trFile.free_form_comment_text.strip()),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3191_patient_forename_and_surname(self):
        self.logging.info(".... Test Start: test_srs_3191_patient_forename_and_surname ....")
        test_passed = True
        srs_id = "SRS-3191"
        self.srs_check_initialization(srs_id)

        trFile = self.test_result_sets[0]["trFile"]
        patient_forename = self.test_constants["patientDetails"][1]["FIRST_NAME"]
        patient_surname = self.test_constants["patientDetails"][1]["LAST_NAME"]

        test_passed = self.check_result(trFile.patient_forename != patient_forename,
                                        "{}: Unexpected value for test patient forename: {}. Expected {}",
                                        (srs_id,
                                         trFile.patient_forename,
                                         patient_forename),
                                        test_passed)

        test_passed = self.check_result(trFile.patient_surname != patient_surname,
                                        "{}: Unexpected value for test patient surname: {}. Expected {}",
                                        (srs_id,
                                         trFile.patient_surname,
                                         patient_surname),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


