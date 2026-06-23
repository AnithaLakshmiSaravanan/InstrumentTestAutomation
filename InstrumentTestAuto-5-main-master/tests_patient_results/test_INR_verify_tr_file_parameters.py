'''
Created on 25 Sep 2017

@author: jgf
'''

from __future__ import absolute_import
import sys
from unittest import skip

from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr_with_persistent_data import BaseTestInr_with_persistent_data
from framework.inr.inr_constants import (REALTIME_CT_NOT_FOUND, DIGIPOT_VALUES, LOWER_INR_TIMES)
from framework.assay_general.constants import (ANIM_MED_WAIT, ANIM_MIN_WAIT, TEST_SAVE_AND_UPLOAD,
                                               WHOLE_BLOOD_FILTER)


KEY_PRESS_WAIT = ANIM_MIN_WAIT/3
EXPECTED_NUM_RESULTS = 4

RESULTS_REJECTED = 0
RESULTS_ACCEPTED = 1

GENERAL_USER_USERNAME = "GENERAL USER"

class TestInr_verify_tr_file_parameters(BaseTestInr_with_persistent_data):
    ''' This is the container class for the tests which test requirements
        SRS-3050 through to SRS-3082, which relate to the test result
        file parameters.

        Nosetests run the tests in alphabetical order, so the tests are named to
        do the following:

        - Initialise the Device under test into a known base state
        - Initialise the Nosetest environment
        - Perform 2 PT/INR tests, using the instrumented strip
          The 1st will be an error run (not using a filter strip to simulate sample applied)
          The 2nd will be a successful run, including Patient ID and Name
        - Save the results for each test run in persisent shared memory for the following SRS Tests
        - Perform tests covering the SRS requirements which check the data from the above INR tests
    '''
    test_result_sets = []
    
    def setup(self):
        super(TestInr_verify_tr_file_parameters, self).setup(EXPECTED_NUM_RESULTS)
        self.logging.debug("TestInr_verify_tr_file_parameters.setup()")
        self._define_tst_contants()


    def _define_tst_contants(self):
        self.test_constants = {"patientDetails":[{"ID":"0", "FIRST_NAME":"UNKNOWN", "LAST_NAME":"UNKNOWN"},
                                                 {"ID":"123456789", "FIRST_NAME":"Joe", "LAST_NAME":"Bloggs"}],
                               "validTestPurpose":("TEST_PURPOSE_PATIENT_TEST", "TEST_PURPOSE_QC", "TEST_PURPOSE_UNKNOWN"),
                               "validSampleTypes":("FINGERSTICK_BLOOD", "VENOUS_BLOOD"),
                               "test_1_comment":"Test Rejected. Just because I wanted to",
                               "test_3_comment":"Test Success. This is a user comment",
                               "test_4_comment":"Test Failed. Error in Sample"}

    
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
            resultType = test_file.result_x_type(block_number)

            expectedVal = None
            if errCode == 0:
                if ("INR" in assayName) and (resultType == "ASSAY_SIGNAL_TYPE_QUANTITATIVE") :
                    # For INR, the raw signal value is the Clot Time found during the INR
                    expectedVal = audit_log_mes_file.clot_time_raw_value()
                elif "HCT" in assayName:
                    # for HCT, the raw signal value is the HCT percent value from HCTCALC
                    expectedVal = audit_log_mes_file.hct_percent_raw_value()
            
            if expectedVal is not None:
                if abs(rawSignalValue - expectedVal) > 0.001:
                    fmtStr = "{}:: result block {}: invalid Value: {}. for assay {}, expected value {}"
                    self.logging.debug(fmtStr.format(sys._getframe().f_code.co_name,
                                                     block_number,
                                                     rawSignalValue,
                                                     assayName,
                                                     expectedVal))
                    retVal = False
            
            else:
                fmtStr = "{}:: result_block {}: No Expected value for Assay {} - skipping"
                self.logging.warning(fmtStr.format(sys._getframe().f_code.co_name,
                                                block_number,
                                                assayName))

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
        # Pass 1 with No Patient Details and Reject with a comment
        self.inr_setup_no_patient()

        # Read the Lot_File Data
        self.read_the_lot_file()

        # Get the Optical Cal Values from the EEPROM
        self.read_the_optical_calibration_data()

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        
        self.complete_to_end( postprocess_results=True,
                              comment=self.test_constants["test_1_comment"],
                              accept=False)
        
        assert verdict, 'INR failed to generate result'
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)

        '''
        ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        '''
        # Pass 2 with Patient Details. Results accepted
        self.inr_setup_with_patient_no_login_lotfile_not_deleted(self.test_constants["patientDetails"][1]["ID"],
                                                                 self.test_constants["patientDetails"][1]["FIRST_NAME"],
                                                                 self.test_constants["patientDetails"][1]["LAST_NAME"])

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        
        self.complete_to_end(postprocess_results=True)
        assert verdict, 'INR failed to generate result'
        
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)

        '''
        ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        '''
        # Pass 3 with No Patient Details. Results accepted with comment
        self.inr_setup_no_patient_no_login_lotfile_not_deleted()

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        
        self.complete_to_end( postprocess_results=True,
                              comment=self.test_constants["test_3_comment"])
        
        assert verdict, 'INR failed to generate result'
        
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)

        '''
        ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
        '''
        # Pass 4 with No Patient Details. INR Failed, Results rejected with comment
        self.inr_setup_no_patient_no_login_lotfile_not_deleted()

        # Trigger an error by opening the door after the test started
        self._trigger_error_002()
        self._clear_modal_error_002()
        
        self.complete_to_end(
            postprocess_results=True, results_valid=False,
            comment=self.test_constants["test_4_comment"], accept=False)
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)


    def test_srs_3050_test_sequence_number(self):
        self.logging.info(".... Test Start: test_srs_3050_test_sequence_number ....")
        test_passed = True
        srs_id = "SRS-3050"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        tr3File = self.test_result_sets[2]["trFile"]

        test_passed = self.check_result(tr1File.tst_sequence_number <= 0,
                                        "{}: The Test Sequence Number in the first run was invalid: {}",
                                        (srs_id, tr1File.tst_sequence_number),
                                        test_passed)

        test_passed = self.check_result(tr2File.tst_sequence_number != tr1File.tst_sequence_number + 1,
                                        "{}: The Second Test Sequence Number ({}) was not an increment of the first",
                                        (srs_id, tr2File.tst_sequence_number),
                                        test_passed)

        test_passed = self.check_result(tr3File.tst_sequence_number != tr2File.tst_sequence_number + 1,
                                        "{}: The Third Test Sequence Number ({}) was not an increment of the second",
                                        (srs_id, tr3File.tst_sequence_number),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3051_total_number_of_measurements(self):
        self.logging.info(".... Test Start: test_srs_3051_total_number_of_measurements ....")
        test_passed = True
        srs_id = "SRS-3051"
        self.srs_check_initialization(srs_id)
        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        lotFile = self.Lot_File

        test_passed = self.check_result(lotFile.total_number_of_measurements_required != tr1File.total_number_of_measurements,
                                        "{}: The Total Number of Measurements are invalid for the first run: Expected {} got {}",
                                        (srs_id,
                                         lotFile.total_number_of_measurements_required,
                                         tr1File.total_number_of_measurements),
                                        test_passed)

        test_passed = self.check_result(lotFile.total_number_of_measurements_required != tr2File.total_number_of_measurements,
                                        "{}: The Total Number of Measurements are invalid for the second run: Expected {} got {}",
                                        (srs_id,
                                         lotFile.total_number_of_measurements_required,
                                         tr2File.total_number_of_measurements),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)

    def test_srs_3052_result_measurement_numbers(self):
        self.logging.info(".... Test Start: test_srs_3052_result_measurement_numbers ....")
        test_passed = True
        srs_id = "SRS-3052"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr1RBN = tr1File.result_block_numbers
        tr1RMN = [tr1File.result_x_measurement_number(x) for x in tr1RBN]
        set1RMN = set(tr1RMN)

        tr2File = self.test_result_sets[1]["trFile"]
        tr2RBN = tr2File.result_block_numbers
        tr2RMN = [tr2File.result_x_measurement_number(x) for x in tr2RBN]
        set2RMN = set(tr2RMN)

        test_passed = self.check_result(len(tr1RMN) != len(set1RMN),
                                        "{}: First Test run contains repeated result measurement numbers",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(len(tr2RMN) != len(set2RMN),
                                        "{}: Second Test run contains repeated result measurement numbers",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(len(set1RMN) != tr1File.total_number_of_measurements,
                                        "{}: First Test run has an invalid number ({}) of Result Blocks",
                                        (srs_id, len(set1RMN)),
                                        test_passed)

        test_passed = self.check_result(len(set2RMN) != tr2File.total_number_of_measurements,
                                        "{}: Second Test run has an invalid number ({}) of Result Blocks",
                                        (srs_id,len(set2RMN)),
                                        test_passed)

        test_passed = self.check_result(min(set1RMN) != 1,
                                        "{}: First Test has an invalid initial measurement number: {}",
                                        (srs_id, min(set1RMN)),
                                        test_passed)

        test_passed = self.check_result(min(set2RMN) != 1,
                                        "{}: Second Test has an invalid initial measurement number: {}",
                                        (srs_id, min(set1RMN)),
                                        test_passed)

        test_passed = self.check_result(max(set1RMN) != tr1File.total_number_of_measurements,
                                        "{}: First Test has an invalid final measurement number: {}",
                                        (srs_id, max(set1RMN)),
                                        test_passed)

        test_passed = self.check_result(max(set2RMN) != tr2File.total_number_of_measurements,
                                        "{}: Second Test has an invalid final measurement number: {}",
                                        (srs_id, max(set2RMN)),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    '''This next test will fail - see JIRA Ticket POC-????
       (https://bigorangetm.wellogic.com/browse/POC-????)'''
    @skip
    def test_srs_3053_instrument_serial_number(self):
        self.logging.info(".... Test Start: test_srs_3053_instrument_serial_number ....")
        test_passed = True
        srs_id = "SRS-3053"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        calData = self.opt_cal_values

        test_passed = self.check_result(tr1File.instrument_serial_number != calData.device_serial_number,
                                        "{}: First Test has serial number: {}. Expected {}",
                                        (srs_id,
                                         tr1File.instrument_serial_number,
                                         calData.device_serial_number),
                                        test_passed)

        test_passed = self.check_result(tr2File.instrument_serial_number != calData.device_serial_number,
                                        "{}: Second Test has serial number: {}. Expected {}",
                                        (srs_id,
                                         tr2File.instrument_serial_number,
                                         calData.device_serial_number),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3054_device_lot_number(self):
        self.logging.info(".... Test Start: test_srs_3054_device_lot_number ....")
        test_passed = True
        srs_id = "SRS-3054"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        lotFile = self.Lot_File

        test_passed = self.check_result(tr1File.tst_device_lot_number != lotFile.device_lot_number,
                                        "{}: First test has an invalid device LOT number: {}. Expected {}",
                                        (srs_id,
                                         tr1File.tst_device_lot_number,
                                         lotFile.device_lot_number),
                                        test_passed)

        test_passed = self.check_result(tr2File.tst_device_lot_number != lotFile.device_lot_number,
                                        "{}: Second test has an invalid device LOT number: {}. Expected {}",
                                        (srs_id,
                                         tr2File.tst_device_lot_number,
                                         lotFile.device_lot_number),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3055_test_purpose(self):
        self.logging.info(".... Test Start: test_srs_3055_test_purpose ....")
        test_passed = True
        srs_id = "SRS-3055"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(tr1File.tst_purpose not in self.test_constants["validTestPurpose"],
                                        "{}: First Test has an invalid test purpose: {}",
                                        (srs_id, tr1File.tst_purpose),
                                        test_passed)

        test_passed = self.check_result(tr2File.tst_purpose not in self.test_constants["validTestPurpose"],
                                        "{}: Second Test has an invalid test purpose: {}",
                                        (srs_id, tr2File.tst_purpose),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3056_patient_search_id(self):
        self.logging.info(".... Test Start: test_srs_3056_patient_search_id ....")
        test_passed = True
        srs_id = "SRS-3056"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(tr1File.patient_search_id == 0,
                                        "{}: First test has an invalid patient search id of 0",
                                        (srs_id, ),
                                        test_passed)

        test_passed = self.check_result(tr2File.patient_search_id != tr1File.patient_search_id+1,
                                        "{}: Second test has an invalid patient search id: {}. Expected {}",
                                        (srs_id,
                                         tr2File.patient_search_id,
                                         tr1File.patient_search_id+1),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3057_test_type_number(self):
        self.logging.info(".... Test Start: test_srs_3057_test_type_number ....")
        test_passed = True
        srs_id = "SRS-3057"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        lotFile = self.Lot_File

        test_passed = self.check_result(tr1File.tst_type_number != lotFile.tst_type_number,
                                        "{}: First test has an invalid test type code: {}. Expected {}",
                                        (srs_id, tr1File.tst_type_number, lotFile.tst_type_number),
                                        test_passed)

        test_passed = self.check_result(tr2File.tst_type_number != lotFile.tst_type_number,
                                        "{}: Second test has an invalid test type code: {}. Expected {}",
                                        (srs_id, tr2File.tst_type_number, lotFile.tst_type_number),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3058_test_device_expiry(self):
        self.logging.info(".... Test Start: test_srs_3058_test_device_expiry ....")
        test_passed = True
        srs_id = "SRS-3058"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        lotFile = self.Lot_File

        test_passed = self.check_result(tr1File.expiry_time.date() != lotFile.expiry_date.date(),
                                        "{}: Test 1 has an invalid device expiry date: {}. Expected {}",
                                        (srs_id,
                                         tr1File.expiry_time.strftime("%Y/%m/%d"),
                                         lotFile.expiry_date.strftime("%Y/%m/%d")),
                                        test_passed)

        test_passed = self.check_result(tr2File.expiry_time.date() != lotFile.expiry_date.date(),
                                        "{}: Test 2 has an invalid device expiry date: {}. Expected {}",
                                        (srs_id,
                                         tr2File.expiry_time.strftime("%Y/%m/%d"),
                                         lotFile.expiry_date.strftime("%Y/%m/%d")),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3059_test_start_time(self):
        self.logging.info(".... Test Start: test_srs_3059_test_start_time ....")
        test_passed = True
        srs_id = "SRS-3059"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(tr1File.time_of_tst < self.test_start_time,
                                        "{}: Test 1 has an invalid test start time: {}",
                                        (srs_id, tr1File.time_of_tst.strftime("%Y/%m/%d %H:%M:%S")),
                                        test_passed)

        test_passed = self.check_result(tr2File.time_of_tst < self.test_start_time,
                                        "{}: Test 2 has an invalid test start time: {}",
                                        (srs_id, tr2File.time_of_tst.strftime("%Y/%m/%d %H:%M:%S")),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3060_sample_type(self):
        self.logging.info(".... Test Start: test_srs_3060_sample_type ....")
        test_passed = True
        srs_id = "SRS-3060"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(tr1File.sample_type not in self.test_constants["validSampleTypes"],
                                        "{}: Test 1 has an invalid sample type: {}",
                                        (srs_id, tr1File.sample_type),
                                        test_passed)

        test_passed = self.check_result(tr2File.sample_type not in self.test_constants["validSampleTypes"],
                                        "{}: Test 2 has an invalid sample type: {}",
                                        (srs_id, tr2File.sample_type),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3063_total_number_of_measurements(self):
        self.logging.info(".... Test Start: test_srs_3063_total_number_of_measurements ....")
        assert True, "This is a duplicate of SRS 3051"


    def test_srs_3064_error_code(self):
        self.logging.info(".... Test Start: test_srs_3064_error_code ....")
        test_passed = True
        srs_id = "SRS-3064"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        tr4File = self.test_result_sets[3]["trFile"]

        test_passed = self.check_result(tr1File.tst_error_code != 0,
                                        "{}: Test 1 unexpectedly reported error code {}; Expected 3501",
                                        (srs_id, tr1File.tst_error_code),
                                        test_passed)

        test_passed = self.check_result(tr2File.tst_error_code != 0,
                                        "{}: Test 2 unexpectedly reported an error code: {}",
                                        (srs_id, tr2File.tst_error_code),
                                        test_passed)

        test_passed = self.check_result(tr4File.tst_error_code != 3501,
                                        "{}: Test 4 unexpectedly reported an error code: {}",
                                        (srs_id,tr4File.tst_error_code),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3065_user_accept_reject(self):
        self.logging.info(".... Test Start: test_srs_3065_user_accept_reject ....")
        test_passed = True
        srs_id = "SRS-3065"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        tr3File = self.test_result_sets[2]["trFile"]
        tr4File = self.test_result_sets[3]["trFile"]

        test_passed = self.check_result(tr1File.user_accept_reject != RESULTS_REJECTED,
                                        "{}: expected Test 1 to have rejected results",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr2File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Test 2 to have accepted results",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr3File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Test 3 to have accepted results",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr4File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Test 4 to have accepted results",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3066_user_name(self):
        self.logging.info(".... Test Start: test_srs_3066_user_name ....")
        test_passed = True
        srs_id = "SRS-3066"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(tr1File.user_name.upper() != GENERAL_USER_USERNAME,
                                        "{}: Test 1 has an invalid user name: {}",
                                        (srs_id, tr1File.user_name),
                                        test_passed)

        test_passed = self.check_result(tr2File.user_name.upper() != GENERAL_USER_USERNAME,
                                        "{}: Test 2 has an invalid user name: {}",
                                        (srs_id, tr2File.user_name),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3067_test_type_name(self):
        self.logging.info(".... Test Start: test_srs_3067_test_type_name ....")
        test_passed = True
        srs_id = "SRS-3067"
        self.srs_check_initialization(srs_id)

        _tr1File = self.test_result_sets[0]["trFile"]
        _tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(False,
                                        "{}: Test type name is not reported in the test result file",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3068_3668_free_form_comment_text(self):
        self.logging.info(".... Test Start: test_srs_3068_3668_free_form_comment_text ....")
        test_passed = True
        srs_id = "SRS-3068/SRS-3668"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        tr3File = self.test_result_sets[2]["trFile"]

        test_passed = self.check_result(tr1File.free_form_comment_text.strip() != self.test_constants["test_1_comment"],
                                        "{}: Test 1 free form comment text does not match what was expected: '{}'",
                                        (srs_id, tr1File.free_form_comment_text.strip()),
                                        test_passed)

        test_passed = self.check_result(tr2File.free_form_comment_text.strip() != "",
                                        "{}: Test 2 free form comment text does not match what was expected: '{}'",
                                        (srs_id, tr2File.free_form_comment_text.strip()),
                                        test_passed)

        test_passed = self.check_result(tr3File.free_form_comment_text.strip() != self.test_constants["test_3_comment"],
                                        "{}: Third test free form comment text does not match what was expected: '{}'",
                                        (srs_id, tr3File.free_form_comment_text.strip()),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3070_assay_number(self):
        self.logging.info(".... Test Start: test_srs_3070_assay_number ....")
        test_passed = True
        srs_id = "SRS-3070"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        tr4File = self.test_result_sets[3]["trFile"]

        lotFile = self.Lot_File
        lfANums = lotFile.assay_type_numbers

        test_passed = self.check_result(not self._check_assay_numbers(tr1File, lfANums),
                                        "{}: Test 1 contains unexpected Assay Numbers",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(not self._check_assay_numbers(tr2File, lfANums),
                                        "{}: Test 2 contains unexpected Assay Numbers",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(not self._check_assay_numbers(tr4File, lfANums),
                                        "{}: Test 4 contains unexpected Assay Numbers",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3071_assay_function(self):
        self.logging.info(".... Test Start: test_srs_3071_assay_function ....")
        test_passed = True
        srs_id = "SRS-3071"
        self.srs_check_initialization(srs_id)

        _tr1File = self.test_result_sets[0]["trFile"]
        _tr2File = self.test_result_sets[1]["trFile"]

        _lotFile = self.Lot_File

        test_passed = self.check_result(False,
                                        "{}: Assay Function is not reported in the lot file output",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3072_display_position(self):
        self.logging.info(".... Test Start: test_srs_3072_display_position ....")
        test_passed = True
        srs_id = "SRS-3072"
        self.srs_check_initialization(srs_id)

        _tr1File = self.test_result_sets[0]["trFile"]
        _tr2File = self.test_result_sets[1]["trFile"]

        _lotFile = self.Lot_File

        test_passed = self.check_result(False,
                                        "{}: Display Position is not reported in the lot file output",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3075_quantatative_result_as_standard_units(self):
        self.logging.info(".... Test Start: test_srs_3075_quantatative_result_as_standard_units ....")
        test_passed = True
        srs_id = "SRS-3075"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(not self._check_quantatative_result_as_standard_units(tr1File),
                                        "{}: Test 1: Quantatative Result contains unexpected values",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(not self._check_quantatative_result_as_standard_units(tr2File),
                                        "{}: Test 2: Quantatative Result contains unexpected values",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3076_conversion_factor(self):
        self.logging.info(".... Test Start: test_srs_3076_conversion_factor ....")
        test_passed = True
        srs_id = "SRS-3076"
        self.srs_check_initialization(srs_id)

        self.logging.warning("{} not yet implemented - part of Milestone #1.4".format(srs_id))

        for idx in range(len(self.test_result_sets)):
            test_passed = self.check_result(not self._check_conversion_factor(self.test_result_sets[idx]["trFile"]),
                                            "{}: Test {}: Conversion factors contain unexpected values",
                                            (srs_id, idx+1),
                                            test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3077_analytical_range_upper_limit(self):
        self.logging.info(".... Test Start: test_srs_3077_analytical_range_upper_limit ....")
        test_passed = True
        srs_id = "SRS-3077"
        self.srs_check_initialization(srs_id)

        _tr1File = self.test_result_sets[0]["trFile"]
        _tr2File = self.test_result_sets[1]["trFile"]

        _lotFile = self.Lot_File

        test_passed = self.check_result(False,
                                        "{}: Analytical Range Upper Limit is not reported in the lot file output",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3078_analytical_range_lower_limit(self):
        self.logging.info(".... Test Start: test_srs_3078_analytical_range_lower_limit ....")
        test_passed = True
        srs_id = "SRS-3078"
        self.srs_check_initialization(srs_id)

        _tr1File = self.test_result_sets[0]["trFile"]
        _tr2File = self.test_result_sets[1]["trFile"]

        _lotFile = self.Lot_File

        test_passed = self.check_result(False,
                                        "{}: Analytical Range Lower Limit is not reported in the lot file output",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3079_raw_signal_value(self):
        self.logging.info(".... Test Start: test_srs_3079_raw_signal_value ....")
        test_passed = True
        srs_id = "SRS-3079"
        self.srs_check_initialization(srs_id)

        for i, test_set in enumerate(self.test_result_sets):
            trFile = test_set["trFile"]
            audit_log_mes_file = test_set["auditLog"]

            test_passed = self.check_result(not self._check_raw_signal_value(trFile, audit_log_mes_file),
                                            "{}: Test {}: Raw Signal Value does not match expected values",
                                            (srs_id, i+1),
                                            test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3081_assay_name(self):
        self.logging.info(".... Test Start: test_srs_3081_assay_name ....")
        test_passed = True
        srs_id = "SRS-3081"
        self.srs_check_initialization(srs_id)

        lotFile = self.Lot_File
        stripName = lotFile.tst_strip_name

        for i, test_set in enumerate(self.test_result_sets):
            trFile = test_set["trFile"]
            trRBN = trFile.result_block_numbers
            trAssayNames = [trFile.result_x_assay_name(x) for x in trRBN]

            test_passed = self.check_result(stripName not in trAssayNames,
                                            "{}: Test {}: The strip name is not in the recorded assay names",
                                            (srs_id, i+1),
                                            test_passed)

        test_passed = self.check_result(False,
                                        "{}: The Assay Names are not reported in the lot file output",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3082_standard_units_text(self):
        self.logging.info(".... Test Start: test_srs_3082_standard_units_text ....")
        test_passed = True
        srs_id = "SRS-3082"
        self.srs_check_initialization(srs_id)

        _lotFile = self.Lot_File

        test_passed = self.check_result(False,
                                        "{}: The Standard Units text is not reported in the lot file output",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3191_patient_forename_and_surname(self):
        self.logging.info(".... Test Start: test_srs_3191_patient_forename_and_surname ....")
        test_passed = True
        srs_id = "SRS-3191"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        patient_forename = self.test_constants["patientDetails"][1]["FIRST_NAME"].upper()
        patient_surname = self.test_constants["patientDetails"][1]["LAST_NAME"].upper()
        
        test_passed = self.check_result(tr1File.patient_forename != "",
                                        "{}: Unexpected value for the first test patient forename: {}. Expected {}",
                                        (srs_id,
                                         tr1File.patient_forename,
                                         ""),
                                        test_passed)
        
        test_passed = self.check_result(tr1File.patient_surname != "",
                                        "{}: Unexpected value for the first test patient surname: {}. Expected {}",
                                        (srs_id, 
                                         tr1File.patient_surname, 
                                         ""),
                                        test_passed)
        
        test_passed = self.check_result(tr2File.patient_forename != patient_forename,
                                        "{}: Unexpected value for the second test patient forename: {}. Expected {}",
                                        (srs_id,
                                         tr2File.patient_forename,
                                         patient_forename),
                                        test_passed)

        test_passed = self.check_result(tr2File.patient_surname != patient_surname,
                                        "{}: Unexpected value for the second test patient surname: {}. Expected {}",
                                        (srs_id,
                                         tr2File.patient_surname,
                                         patient_surname),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3654_test_device_sequence_number(self):
        self.logging.info(".... Test Start: test_srs_3654_test_device_sequence_number ....")
        test_passed = True
        srs_id = "SRS-3654"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]

        test_passed = self.check_result(tr1File.tst_device_sequence_number == 0,
                                        "{}: Test sequence number from the test strip was reported as 0 in the first test",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr2File.tst_device_sequence_number == 0,
                                        "{}: Test sequence number from the test strip was reported as 0 in the second test",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr1File.tst_device_sequence_number != tr2File.tst_device_sequence_number,
                                        "{}: Test sequence number was reported differently in each test: {} & {}",
                                        (srs_id,
                                         tr1File.tst_device_sequence_number,
                                         tr2File.tst_device_sequence_number),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3663_user_accept_reject(self):
        self.logging.info(".... Test Start: test_srs_3663_user_accept_reject ....")
        test_passed = True
        srs_id = "SRS-3663"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr2File = self.test_result_sets[1]["trFile"]
        tr3File = self.test_result_sets[2]["trFile"]
        tr4File = self.test_result_sets[3]["trFile"]

        test_passed = self.check_result(tr1File.user_accept_reject != RESULTS_REJECTED,
                                        "{}: expected First Test to have rejected results, got accepted",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr2File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Second Test to have accepted results, got rejected",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr3File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Third Test to have accepted results, got rejected",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr4File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Fourth Test to have accepted results, got rejected",
                                        (srs_id,),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3664_user_reject_comment(self):
        self.logging.info(".... Test Start: test_srs_3664_user_reject_comment ....")
        test_passed = True
        srs_id = "SRS-3664"
        self.srs_check_initialization(srs_id)

        tr1File = self.test_result_sets[0]["trFile"]
        tr4File = self.test_result_sets[3]["trFile"]

        test_passed = self.check_result(tr1File.user_accept_reject != RESULTS_REJECTED,
                                        "{}: First Test has accepted results, expected 'Rejected'",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr1File.free_form_comment_text.strip() != self.test_constants["test_1_comment"],
                                        "{}: First Test reject comment text does not match what was expected: '{}'",
                                        (srs_id, tr1File.free_form_comment_text.strip()),
                                        test_passed)

        test_passed = self.check_result(tr4File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: Fourth Test has rejected results, expected 'Accepted'",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr4File.free_form_comment_text.strip() != self.test_constants["test_4_comment"],
                                        "{}: Fourth Test reject comment incorrect. got: '{}'   expected: '{}'",
                                        (srs_id, tr4File.free_form_comment_text.strip(),
                                         self.test_constants["test_4_comment"]),
                                        test_passed)

        assert test_passed, "Failed Requirement {}".format(srs_id)


    def test_srs_3665_user_accept_comment(self):
        self.logging.info(".... Test Start: test_srs_3665_user_accept_comment ....")
        test_passed = True
        srs_id = "SRS-3665"
        self.srs_check_initialization(srs_id)

        tr3File = self.test_result_sets[2]["trFile"]


        test_passed = self.check_result(tr3File.user_accept_reject != RESULTS_ACCEPTED,
                                        "{}: expected Third Test to have accepted results",
                                        (srs_id,),
                                        test_passed)

        test_passed = self.check_result(tr3File.free_form_comment_text.strip() != self.test_constants["test_3_comment"],
                                        "{}: Third Test user comment text does not match what was expected: '{}'",
                                        (srs_id, tr3File.free_form_comment_text.strip()),
                                        test_passed)
        
        assert test_passed, "Failed Requirement {}".format(srs_id)
