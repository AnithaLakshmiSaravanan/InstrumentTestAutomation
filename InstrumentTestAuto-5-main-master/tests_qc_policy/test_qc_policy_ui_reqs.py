"""
Created on 30 September 2019

Tests added as part of QC policy API testing activity for UI based SRS's

@author: PS
"""
from __future__ import absolute_import

import calendar
import time

from framework.assay_general.Lot_File import LotFileFromDevice
# pylint: disable=import-error
from framework.assay_general.constants import (LOT_FILE, LOT_FILE_NUMBER, ANIM_MIN_WAIT, ANIM_MED_WAIT,
                                               PLASMA_FILTER, WHOLE_BLOOD_FILTER)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS
from framework.page_objects.quality_control import qc_level_2
from tests_qc_policy.qc_policy_constants import (
    DAY, FAIL, INVALID_STATUS_MESSAGE, MAXM_SOLN_NUM, OK, PASS, RESULT_PARAM_STATE_ACCEPTED,
    QC_BASIS, VALID_STATUS_MESSAGE
)
from tests_qc_policy.qc_policy_utils import QCPolicyManagementUtil, TIME_NOW

# This is the expiry date of the lot files at present time.
# (datetime.datetime(2020,01,01,0,0) - datetime.datetime(1970,1,1)).total_seconds()

INR_RESULT_GEN_FAIL = "INR failed to generate a result"
TEST_COMMENT = "This test is accepted"
NUM_QC_LOT_BLOCKS = 2
TEST_TYPE = 2
LOT_DIRECTORY = "\\lot"
LOT_FILE_NAME = "1000243.lcf"

# INR no longer accepts scheme 1 codes so use 221/222
QC_LOW_LOT_NUMBER = "2225050505000157"

class TestQCPolicyManagementUI(QCPolicyManagementUtil):
    """
    This is the container class for the tests which test QC Policy management with actual patient tests
    """
    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestQCPolicyManagementUI, self).setup_class()
        super(TestQCPolicyManagementUI, self).setup()

            
    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestQCPolicyManagementUI, self).teardown_class()
        

    def _setup_qc_policy_and_add_qc_results(self, result):  # pylint: disable=invalid-name
        """
        Helper to enable qc policy and add qc results via commands
        """
        
        # Create a patient test results to get lot file
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, INR_RESULT_GEN_FAIL
        self.sleep(ANIM_MIN_WAIT)
        
        expiry_time_epoch = self._get_expiry_date_from_lot_file()
        
        self.reset_qc_table()
        self.settings_add_default()
        qc_test_time = TIME_NOW - 10 * DAY
        # Add 5 single qc test results.
        for j in range(1, MAXM_SOLN_NUM + 1):
            time.sleep(0.1)
            out_value = self.add_single_qc_tst(
                LOT_FILE_NUMBER, expiry_time_epoch, TEST_TYPE, qc_test_time, MAXM_SOLN_NUM, j, result, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

    def _ensure_patient_test_runs(self, login=True):
        """
        Helper to verify that a patient test can be run
        """
        # Create a patient test results with no patient details
        self.inr_setup_no_patient(log_in=login)

        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                                  WHOLE_BLOOD_FILTER)

        self.complete_to_end(postprocess_results=True, comment=TEST_COMMENT)
        assert verdict, INR_RESULT_GEN_FAIL
        
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)
        

    def _delete_lot_file(self):
        """
        Helper to delete lot files from SD card
        """
        output = self.file_dir(LOT_DIRECTORY)
        if LOT_FILE_NAME in str(output).lower():
            self.delete_file(LOT_DIRECTORY + "\\" + LOT_FILE_NAME)
            
            
    def _get_expiry_date_from_lot_file(self):
        """Open lot file and read out parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        expiry_date = lf.expiry_date
        
        expiry_date = expiry_date.strftime("%Y/%m/%d")
        expiry_date = expiry_date.split('/')
        expiry_year = expiry_date[0]
        expiry_month = expiry_date[1]
        expiry_day = expiry_date[2]
        expiry_time = '{}-{}-{} 00:00:00'.format(expiry_year, expiry_month, expiry_day)
        epoch_time_expire = calendar.timegm(time.strptime(expiry_time, '%Y-%m-%d %H:%M:%S'))

        return epoch_time_expire
    

    def test_srs_4254_4264_run_patient_test_status_valid(self):  # pylint: disable=invalid-name
        """
        Test to run an actual patient test with valid qc data
        """
        self.log_start('test_srs_4254_run_patient_test')
        self._setup_qc_policy_and_add_qc_results(PASS)
        # Check if the lot file is present in SD card and remove that
        # for not messing the order below
        self._delete_lot_file()

        out_value = self.get_qc_status(LOT_FILE_NUMBER, TEST_TYPE, TIME_NOW)
        assert VALID_STATUS_MESSAGE in out_value

        self._ensure_patient_test_runs()
        assert 'UNINITIALISED' not in self.list_qc_policy(), "The QC policy data for this lot should be ready"
        

    def test_srs_4288_run_patient_test_status_invalid(self):  # pylint: disable=invalid-name
        """
        Test to ensure that a patient test is stopped with an INVALID qc data
        """
        self.log_start('test_srs_4288_run_patient_test_status_invalid')
        self._setup_qc_policy_and_add_qc_results(FAIL)
        out_value = self.get_qc_status(LOT_FILE_NUMBER, TEST_TYPE, TIME_NOW)
        assert INVALID_STATUS_MESSAGE in out_value

        # Check if the lot file is present in SD card and remove that
        # for not messing the order below
        self._delete_lot_file()

        # Breaking down the patient test sequence, `inr_setup_no_patient`, in order to catch the specific
        # QC expired message
        self.do_login_user()
        self._select_patient_test_from_home_screen()
        self._add_patient_details()
        self._open_door_and_insert_strip()
        self._turn_on_led_for_edge_detect()
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        self.touch_ui_object(self.po.popups.select_plasma)
        self.sleep(ANIM_MIN_WAIT)
        # This is effectively the assertion here
        self.touch_ui_object(self.po.popups.confirm_button, UI_STRINGS.QC_EXPIRED, test_step=True)
        self._remove_a_strip()
        self._close_the_door()
        

    def test_srs_4253_run_patient_test_when_settings_off(self):  # pylint: disable=invalid-name
        """
        Test to ensure that a patient test runs when the settings is off
        """
        self.log_start('test_srs_4253_run_patient_test_when_settings_off')
        self.reset_qc_table()

        # Disable any settings if there are any present
        self.settings_add_default()
        self.settings_add_qc(QC_BASIS, 0, OK)

        out_value = self.get_qc_status(LOT_FILE_NUMBER, TEST_TYPE, TIME_NOW)
        assert VALID_STATUS_MESSAGE in out_value

        # Check if the lot file is present in SD card and remove that
        # for not messing the order below
        self._delete_lot_file()

        self._ensure_patient_test_runs()
        

    def test_srs_4245_actual_qc_test(self):  # pylint: disable=invalid-name
        """
        Test to run an actual QC test that passes
        """
        
        self.log_start('test_srs_4245_actual_qc_test')
        self.reset_qc_table()
        self.settings_add_default()
        # Check if the lot file is present in SD card and remove that
        # for not messing the order below
        self._delete_lot_file()
        # Run a QC test - Low Level - no need to login again
        self.qc_setup(
            qc_level=qc_level_2,
            lot_number=QC_LOW_LOT_NUMBER)

        # Running INR test with no filter HCT ~ 0% = QC Control Solution
        verdict = self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES_INSIDE_PERMITTED_LIMITS, PLASMA_FILTER)
        assert verdict, INR_RESULT_GEN_FAIL

        self.complete_to_end(qc_policy_enabled=True)
        self.save_results_files()
        self.sleep(ANIM_MED_WAIT)
        
        expiry_date_epoch = self._get_expiry_date_from_lot_file()

        # Fake the rest of the solutions for the LOT to be valid - FAIL QC result
        # The addition is normally done manually and will not be on a for-loop
        out_value = self.add_single_qc_tst(
            LOT_FILE_NUMBER, expiry_date_epoch, TEST_TYPE, TIME_NOW, NUM_QC_LOT_BLOCKS, 1, FAIL, RESULT_PARAM_STATE_ACCEPTED)
        assert OK in out_value

        # The actual QC test must have passed and the fake test must have failed
        out_value = self.get_qc_status(LOT_FILE_NUMBER, TEST_TYPE, TIME_NOW)
        assert INVALID_STATUS_MESSAGE in out_value

        # Artificially fix the failed fake QC test so that we get a pass
        out_value = self.add_single_qc_tst(LOT_FILE_NUMBER, expiry_date_epoch, TEST_TYPE, TIME_NOW, NUM_QC_LOT_BLOCKS, 1, PASS, RESULT_PARAM_STATE_ACCEPTED)
        assert OK in out_value

        out_value = self.get_qc_status(LOT_FILE_NUMBER, TEST_TYPE, TIME_NOW)
        assert VALID_STATUS_MESSAGE in out_value

        # Check if the lot file is present in SD card and remove that
        # for not messing the order below
        self._delete_lot_file()
        
        # Run a normal patient test
        self._ensure_patient_test_runs(login=False)
        
        assert 'UNINITIALISED' not in self.list_qc_policy(), "The QC policy data for this lot should be ready"
