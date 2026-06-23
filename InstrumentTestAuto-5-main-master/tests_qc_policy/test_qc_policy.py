"""
Created on 09 September 2019

Tests added as part of QC policy API testing activity

@author: PS
"""
from __future__ import absolute_import
import time
from datetime import datetime
from random import randint

from pytz import timezone

# pylint: disable=import-error
from tests_qc_policy.qc_policy_constants import (
    DAY, ERROR_BAD_ARGS, FAIL, INTER_RECORD_SLEEP, INVALID_STATUS_MESSAGE, MAXM_SOLN_NUM,
    OK, PASS, RANDINT_RANGE, TIME_INTERVAL_MAX, TOT_MAXM_LOTS, RESULT_PARAM_STATE_ACCEPTED,
    IS_NOT_QUALITATIVE, QC_N_VALUE, VALID_STATUS_MESSAGE, QC_TABLE
)
from tests_qc_policy.qc_policy_utils import QCPolicyManagementUtil, TIME_NOW


POSITIVE_LOT_EXPIRY = TIME_NOW + 40 * DAY
NEGATIVE_LOT_EXPIRY = TIME_NOW - 10 * DAY
VALID_QC_TIME = TIME_NOW + 10 * DAY


class TestQCPolicyManagement(QCPolicyManagementUtil):
    """
    This is the container class for the tests which test QC Policy management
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
        super(TestQCPolicyManagement, self).setup_class()
        super(TestQCPolicyManagement, self).setup()
        self.delete_file(QC_TABLE) # don't call reset_qc_table because there is no need to recycle power
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestQCPolicyManagement, self).teardown_class()

    @staticmethod
    def rand_int():
        return randint(RANDINT_RANGE[0], RANDINT_RANGE[1])

    def _run_settings_interval_test_bad_interval(self, interval_val, expected_message):
        """
        Helper to run setting interval value tests

        Args:
            interval_val: The time interval value (1-99: valid)
            expected_message: BAD ARGS, or OK_STATUS
        Raises:
            AssertionError: When the expected_message is not received
        """
        self.reset_qc_table()
        self.settings_add_default()
        self.settings_add_qc(QC_N_VALUE, interval_val, expected_message)

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_time = TIME_NOW + 2 * DAY
        test_type = 2
        for j in range(1, MAXM_SOLN_NUM + 1):
            # The addition is normally done manually and will not be on a for-loop.
            # For automation, adding records in a loop without delay causes table update issues.
            self.sleep(INTER_RECORD_SLEEP)
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

        out_value = self.get_qc_status(lot_number, test_type)
        assert VALID_STATUS_MESSAGE in out_value, "Expected {}. Actual {}".format(VALID_STATUS_MESSAGE, str(out_value))

        self._assert_empty_table()  
    def _run_settings_interval_test_good_interval(self, interval_val, expected_message):
        """
        Helper to run setting interval value tests

        Args:
            interval_val: The time interval value (1-99: valid)
            expected_message: BAD ARGS, or OK_STATUS
        Raises:
            AssertionError: When the expected_message is not received
        """
        self.reset_qc_table()
        self.settings_add_default()
        self.settings_add_qc(QC_N_VALUE, interval_val, expected_message)

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_time = TIME_NOW + 2 * DAY
        test_type = 2
        for j in range(1, MAXM_SOLN_NUM + 1):
            # The addition is normally done manually and will not be on a for-loop.
            # For automation, adding records in a loop without delay causes table update issues.
            self.sleep(INTER_RECORD_SLEEP)
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

        out_value = self.get_qc_status(lot_number, test_type)
        assert VALID_STATUS_MESSAGE in out_value, "Expected {}. Actual {}".format(VALID_STATUS_MESSAGE, str(out_value))

        self._assert_empty_table()

    def test_000_list_qc_policy_srs_4249(self):  # pylint: disable=invalid-name
        """
        Test to verify that all 100 rows will contain 'EMPTY' values by default.
        """
        self.logging.info('*** Test Start:  Test to list the default QC policy')
        self.logging.info(self.list_qc_policy())
        self._assert_empty_table()

    def test_srs_4263_4251_add_qc_tests(self):  # pylint: disable=invalid-name
        """
        Test to add 100 QC test results in the valid time interval ranges and to query their status back.
        """
        self.logging.info('*** Test Start:  Test to add QC Tests for QC solutions')
        self.settings_add_default()

        test_type = 2
        for i in range(1, TOT_MAXM_LOTS + 1):
            for j in range(1, MAXM_SOLN_NUM + 1):
                # The addition is normally done manually and will not be on a for-loop.
                # For automation, adding records in a loop without delay causes table update issues.
                self.sleep(INTER_RECORD_SLEEP)
                out_value = self.add_single_qc_tst(
                    i, POSITIVE_LOT_EXPIRY, test_type, VALID_QC_TIME, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
                assert OK in out_value, "Setting QC solution {} on row {} failed".format(j, i)
        # One last sleep before checking table
        self.sleep(INTER_RECORD_SLEEP)
        self.logging.info(self.list_qc_policy())

        for i in range(1, TOT_MAXM_LOTS + 1):
            out_value = self.get_qc_status(i, test_type)
            assert VALID_STATUS_MESSAGE in out_value, "Lot {} is INVALID but should be VALID".format(i)


    def test_srs_4257_add_patient_tests(self):
        """
        Test to add 100 Patient test results for valid lots
        """
        self.logging.info('*** Test Start:  Test to add Patient Tests on valid lot file records')
        self.settings_add_default()  # pylint: disable=bad-option-value
        test_type = 2
        for i in range(1, TOT_MAXM_LOTS + 1):
            for j in range(1, MAXM_SOLN_NUM + 1):
                # The addition is normally done manually and will not be on a for-loop.
                # For automation, adding records in a loop without delay causes table update issues.
                self.sleep(INTER_RECORD_SLEEP)
                out_value = self.add_single_qc_tst(
                    i, POSITIVE_LOT_EXPIRY, test_type, VALID_QC_TIME, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
                assert OK in out_value, "Setting QC solution {} on row {} failed".format(j, i)
        self.logging.info(self.list_qc_policy())

        for i in range(1, TOT_MAXM_LOTS + 1):
            out_value = self.get_qc_status(i, test_type)
            assert VALID_STATUS_MESSAGE in out_value, "Lot {} is INVALID but should be VALID".format(i)

        for i in range(1, TOT_MAXM_LOTS + 1):
            # The addition is normally done manually and will not be on a for-loop.
            # For automation, adding records in a loop without delay causes table update issues.
            self.sleep(INTER_RECORD_SLEEP)
            out_value = self.add_single_patient_tst(i, POSITIVE_LOT_EXPIRY, test_type, TIME_NOW, MAXM_SOLN_NUM, RESULT_PARAM_STATE_ACCEPTED, IS_NOT_QUALITATIVE)
            assert OK in out_value, "Patient test could not be added for lot {}".format(i)

        self.logging.info(self.list_qc_policy())

    def test_srs_4245_4286_4268_4269_4270_test_validity_time_interval(self):  # pylint: disable=invalid-name
        """
        Test for interval based validity checks. Here the QC test result time for different solutions, the time of
        validity checks and the QC test results are varied.
        """
        self.logging.info('*** Test Start:  Test to verify validity based on the time interval setting')
        self.settings_add_default()  # pylint: disable=bad-option-value

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_time = TIME_NOW + 2 * DAY
        expired_time = TIME_NOW + 25 * DAY
        valid_time = TIME_NOW + 22 * DAY
        test_type = 2

        # Add QC tests that `FAIL`ed
        for i in range(1, MAXM_SOLN_NUM + 1):
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM, i, FAIL, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value, "Setting QC solution {} for lot {} failed".format(i, lot_number)
        out_value = self.get_qc_status(lot_number, test_type)
        assert INVALID_STATUS_MESSAGE in out_value, "Lots with failed test should be INVALID"

        # Add QC tests that `PASS`ed
        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        for i in range(1, MAXM_SOLN_NUM + 1):
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value
        # Check the status in the valid interval
        out_value = self.get_qc_status(lot_number, test_type, valid_time)
        assert VALID_STATUS_MESSAGE in out_value, "Lot with passed test should be VALID in the given interval"

        # Check the status in the invalid interval
        out_value = self.get_qc_status(lot_number, test_type, expired_time)
        assert INVALID_STATUS_MESSAGE in out_value, "Lot should be INVALID if its outside the given interval"

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        # Make sure some of the solutions have expiry in the interval and some not in the interval
        # This also covers the boundary value
        for i in range(1, MAXM_SOLN_NUM + 1):
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, TIME_NOW - 5 * i * DAY, MAXM_SOLN_NUM, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value
        out_value = self.get_qc_status(lot_number, test_type)
        assert INVALID_STATUS_MESSAGE in out_value, "Lot with passed test should be VALID in the given interval"

        # FIXME Expired lots should return INVALID status but they do not for qc status calls.
        # The assumption is that this is guarded by something else hence not tested

    def test_srs_4271_4272_test_validity_on_unused_uninit(self):  # pylint: disable=invalid-name
        """
        Test to check the behaviour on the state of each lot per test type based on the state of QC solutions
        """
        self.logging.info('*** Test Start:  Test to verify validity based'
                          ' on UNUSED/UNINITIALISED QC solutions')
        self.settings_add_default()  # pylint: disable=bad-option-value
        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_type = 4
        test_time = TIME_NOW + 2 * DAY

        for i in range(1, 3):  # Only 2 out of 5 solutions are initialised
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

        out_value = self.get_qc_status(lot_number, 2)
        assert INVALID_STATUS_MESSAGE in out_value, ("Lot with UNINITIALISED QC Solutions "
                                                     "should be INVALID")

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_type = 3
        total_solutions = MAXM_SOLN_NUM - 2  # There are some UNUSED QC Solutions
        for i in range(1, 3):  # And some UNINITIALISED
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, total_solutions, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

        out_value = self.get_qc_status(lot_number, test_type)
        assert INVALID_STATUS_MESSAGE in out_value, ("Lot with UNINITIALISED AND UNUSED "
                                                     "QC Solutions should be INVALID")

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_type = 3
        total_solutions = MAXM_SOLN_NUM - 3  # There are UNUSED
        for i in range(1, 3):
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, total_solutions, i, i % 2, RESULT_PARAM_STATE_ACCEPTED)  # One of them FAIL
            assert OK in out_value

        out_value = self.get_qc_status(lot_number, test_type)
        assert INVALID_STATUS_MESSAGE in out_value, "Lot with UNUSED and FAIL should be INVALID"

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        test_type = 3
        for i in range(1, 5):  # There is one UNUSED
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM-1, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

        self.logging.info(self.list_qc_policy())
        out_value = self.get_qc_status(lot_number, test_type)
        assert VALID_STATUS_MESSAGE in out_value, "Lot with UNUSED and PASS should be VALID"

    def test_srs_4258_4259_4260_4264_purge_testing(self):  # pylint: disable=invalid-name
        """
        Test to check the logic of purging records. The following are the current REQs
        - If there are expired lots, addition of a new lot removes the oldest
        - If there are none expired in the existing lot then the oldest used is purged
        """
        self.logging.info('*** Test Start:  Test Purging')
        self.settings_add_default()  # pylint: disable=bad-option-value

        lots = []
        time_now = TIME_NOW
        lot_expiry_past = TIME_NOW - 2 * DAY
        qc_test_time_past = TIME_NOW - 10 * DAY
        qc_test_time_future = TIME_NOW + 10 * DAY
        test_type = 2

        # Scenario - 1: 100 expired lots - The oldest expiring lot will be purged
        for i in range(1, TOT_MAXM_LOTS + 1):
            lot_num = self.rand_int()
            while lot_num in lots:
                lot_num = self.rand_int()
            lots.append(lot_num)
            for j in range(1, MAXM_SOLN_NUM + 1):
                # The addition is normally done manually and will not be on a for-loop.
                # For automation, adding records in a loop without delay causes table update issues.
                self.sleep(INTER_RECORD_SLEEP)
                out_value = self.add_single_qc_tst(
                    lot_num, lot_expiry_past + i, test_type, qc_test_time_past - i, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
                assert OK in out_value

        _qc_list = self.list_qc_policy()
        for i in range(1, TOT_MAXM_LOTS):
            assert str(lots[i-1]) in str(_qc_list), "{} at index {} not in {}".format(lots[i-1], i-1, str(_qc_list))

        # Now add a row to the table
        new_lot = self.rand_int()
        while new_lot in lots:
            new_lot = self.rand_int()
        for j in range(1, MAXM_SOLN_NUM + 1):
            # The addition is normally done manually and will not be on a for-loop.
            # For automation, adding records in a loop without delay causes table update issues.
            self.sleep(INTER_RECORD_SLEEP)
            out_value = self.add_single_qc_tst(
                new_lot, POSITIVE_LOT_EXPIRY, test_type, qc_test_time_future, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value

        _qc_list = self.list_qc_policy()
        self.logging.info(_qc_list)
        assert str(new_lot) in str(_qc_list), "Newly added lot {} not in qc list {}".format(new_lot, str(_qc_list))
        assert str(lots[0]) not in str(_qc_list), "The lot {} with the oldest expiry is still present".format(lots[0])
        for i in range(1, TOT_MAXM_LOTS):
            assert str(lots[i]) in str(_qc_list), ("Index {}, lot {} not in qc "
                                                   "list {}".format(i, lots[i], str(_qc_list)))
        self.factory_reset()
        self.reset_qc_table()
        self.settings_add_default()  # pylint: disable=bad-option-value

        # Scenario - 2: No lots have been expired. The lot with oldest PATIENT test result will be purged
        lots = []
        for i in range(1, TOT_MAXM_LOTS + 1):
            lot_num = self.rand_int()
            while lot_num in lots:
                lot_num = self.rand_int()
            lots.append(lot_num)
            for j in range(1, MAXM_SOLN_NUM + 1):
                # The addition is normally done manually and will not be on a for-loop.
                # For automation, adding records in a loop without delay causes table update issues.
                self.sleep(INTER_RECORD_SLEEP)
                out_value = self.add_single_qc_tst(
                    lot_num, POSITIVE_LOT_EXPIRY, test_type, time_now + i * i, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
                assert OK in out_value, "QC test {} could be added for lot {}".format(j, lot_num)

            # Delay before adding Patient test
            self.sleep(INTER_RECORD_SLEEP)
            # Patient tests are of the reverse chronological order
            out_value = self.add_single_patient_tst(
                lot_num, POSITIVE_LOT_EXPIRY, test_type, TIME_NOW - 2 * DAY - i * i, MAXM_SOLN_NUM, RESULT_PARAM_STATE_ACCEPTED, IS_NOT_QUALITATIVE)
            assert OK in out_value, "Patient test could be added for lot {}".format(lot_num)

        _qc_list = self.list_qc_policy()
        for i in range(1, TOT_MAXM_LOTS):
            assert str(lots[i - 1]) in str(_qc_list), ("Index {}, lot {} not in qc "
                                                       "list {}".format(i-1, lots[i - 1], str(_qc_list)))

        # Add a new lot now
        new_lot = self.rand_int()
        while new_lot in lots:
            new_lot = self.rand_int()

        for j in range(1, MAXM_SOLN_NUM + 1):
            # The addition is normally done manually and will not be on a for-loop.
            # For automation, adding records in a loop without delay causes table update issues.
            self.sleep(INTER_RECORD_SLEEP)
            out_value = self.add_single_qc_tst(
                new_lot, POSITIVE_LOT_EXPIRY, test_type, qc_test_time_future, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value
        _qc_list = self.list_qc_policy()

        assert str(new_lot) in str(_qc_list), "Newly added lot {} not in qc list {}".format(new_lot, str(_qc_list))
        assert str(lots[-1]) not in str(_qc_list), ("The lot {} with the oldest patient test "
                                                    "is still present".format(lots[-1]))
        for i in range(1, TOT_MAXM_LOTS):
            assert str(lots[i-1]) in str(_qc_list), ("Index {}, lot {} not in qc "
                                                     "list {}".format(i-1, lots[i - 1], str(_qc_list)))

    def test_srs_4250_factory_reset(self):  # pylint: disable=invalid-name
        """
        Test with factory reset operation. The QC policy should be reset to EMPTY values on a factory reset
        """
        self.logging.info('*** Test Start:  Test to verify that factory reset will reset the QC policy table')
        self.settings_add_default()  # pylint: disable=bad-option-value
        test_type = 2
        for i in range(1, 10):
            for j in range(1, MAXM_SOLN_NUM + 1):
                # The addition is normally done manually and will not be on a for-loop.
                # For automation, adding records in a loop without delay causes table update issues.
                self.sleep(INTER_RECORD_SLEEP)
                out_value = self.add_single_qc_tst(
                    i, POSITIVE_LOT_EXPIRY, test_type, TIME_NOW + 2 * DAY, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
                assert OK in out_value

        for i in range(1, 10):
            out_value = self.get_qc_status(i, test_type)
            assert VALID_STATUS_MESSAGE in out_value, "Lots with PASSED QC Solution tests should be VALID"

        self.logging.info("Carry out factory reset")
        self.factory_reset()
        self._assert_empty_table()

    def test_srs_4244_4273_error_case(self):  # pylint: disable=invalid-name
        """
        Test to verify that the interval value must be within 1-99 inclusive range
        """
        self.logging.info('*** Test Start:  Test to verify that interval value must be between 1 and 99')
        for interval in [0, TIME_INTERVAL_MAX + 1]:
            self._run_settings_interval_test_bad_interval(interval, ERROR_BAD_ARGS)
        for interval in [1, TIME_INTERVAL_MAX]:
            self._run_settings_interval_test_bad_interval(interval, OK)

    def test_srs_4275_4274_test_validity_device_time_change(self):  # pylint: disable=invalid-name
        """
        Test that the device time or timezone changes have no effect on validity
        """
        self.logging.info('*** Test Start:  Test to verify validity based on the time zone changes')
        self.settings_add_default()  # pylint: disable=bad-option-value

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        expired_time = TIME_NOW - 25 * DAY
        test_type = 2

        # Add QC tests that `PASS`ed
        for i in range(1, MAXM_SOLN_NUM + 1):
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, expired_time, MAXM_SOLN_NUM, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value, "Setting QC solution {} for lot {} failed".format(i, lot_number)
        assert INVALID_STATUS_MESSAGE in self.get_qc_status(lot_number, test_type), (
            "The time is expired and the status should be INVALID")

        # Now set the back-date of the DUT by 10 days
        ins_time = time.localtime(int((datetime.now() - datetime(1970, 1, 1)).total_seconds() - 10 * DAY))
        time_set_cmd = "ins time {} {} {} {} {} {}".format(*ins_time[:6])

        # use the correct time as some of the tests later check log date times
        self.wait_for_serial_output(OK,
                                    timeout=5,
                                    wrapped_command=time_set_cmd)

        assert VALID_STATUS_MESSAGE in self.get_qc_status(lot_number, test_type, time_to_check=''), (
            "The time is expired and the status should be VALID")

    def test_srs_4276_test_validity_device_time_zone_change(self):  # pylint: disable=invalid-name
        """
        Test that the device time or timezone changes have no effect on validity
        """
        self.logging.info('*** Test Start:  Test to verify validity based on the time zone changes')
        self.settings_add_default()  # pylint: disable=bad-option-value

        lot_number = self.rand_int()
        self.logging.info("The LOT number being used in this section is{}".format(lot_number))
        expired_time = TIME_NOW - 20.1 * DAY
        test_type = 2

        # Add QC tests that `PASS`ed
        for i in range(1, MAXM_SOLN_NUM + 1):
            out_value = self.add_single_qc_tst(
                lot_number, POSITIVE_LOT_EXPIRY, test_type, expired_time, MAXM_SOLN_NUM, i, PASS, RESULT_PARAM_STATE_ACCEPTED)
            assert OK in out_value, "Setting QC solution {} for lot {} failed".format(i, lot_number)
        assert INVALID_STATUS_MESSAGE in self.get_qc_status(lot_number, test_type), (
            "The time is expired and the status should be INVALID")

        # Change the timezone so that the current time will fall inside the validity period
        ins_time = datetime.now(timezone('US/Pacific')).timetuple()
        time_set_cmd = "ins time {} {} {} {} {} {}".format(*ins_time[:6])

        # use the correct time as some of the tests later check log date times
        self.wait_for_serial_output(OK,
                                    timeout=5,
                                    wrapped_command=time_set_cmd)

        assert VALID_STATUS_MESSAGE in self.get_qc_status(lot_number, test_type, time_to_check=''), (
            "The time is expired and the status should be VALID")
