"""
Created on 09 September 2019

Helper module containing utilities for QC policy management operations

@author: PS
"""
from __future__ import absolute_import
import time

# pylint: disable=import-error
from framework.application.application import (
    qc_add_patient_tst, qc_add_qc_tst, qc_list, qc_status, settings_add_qc, settings_add_testtype, settings_load
)
from framework.inr.base_test_inr_with_persistent_data import BaseTestInr_with_persistent_data
from tests_qc_policy.qc_policy_constants import (
    OK, QC_TABLE, QC_SETTINGS_BASIS, QC_SETTINGS_REQUIREAFTERLOT, QC_SETTINGS_N_TYPE,
    QC_SETTINGS_N_VALUE, QC_SETTINGS_MANAGEMENT, QC_SETTINGS_TEST_ID_1, QC_SETTINGS_TEST_ID_2, QC_MANAGEMENT
)



TIME_NOW = int(time.time())


class QCPolicyManagementUtil(BaseTestInr_with_persistent_data):
    """
    Utility class for QC Policy Management operations
    """
    def _wait_for_helper(self, cmd, expected=OK):
        """
        wait_for_serial_output helper utility
        """
        return self.wait_for_serial_output(wait_for_value=expected, timeout=5, test_step=False, wrapped_command=cmd)

    def _assert_empty_table(self):
        """
        Asserts that an empty table is present
        """
        out_value = self.list_qc_policy()
        for i in range(100):
            record = "{}: EMPTY".format(i)
            assert record in str(out_value), "Record {} is not empty".format(i)
    
    def settings_add_qc(
            self, qc_policy_setting, qc_policy_value, expected):
        """
        This is to add settings to simulate policy setting application that happens via Fitlinxx otherwise.
           Args:
             qc_policy_setting (string): The policy setting type ("Basis","RequireLot","RequireAfterN","nValue","Management")
             qc_policy_value (int): The value to set the setting type to
             expected (str): expected return string on console
        """
        self.wait_for_serial_output(wait_for_value=expected, timeout=5, test_step=False, wrapped_command=settings_add_qc(qc_policy_setting, qc_policy_value))
        self._wait_for_helper(settings_load())
            
    def settings_add_default(self):
        """
        This is to add default settings to simulate policy and test type setting application that happens via Fitlinxx otherwise.
        default:
            Test Type Id 1: 1 (Troponin i, 0 sample types, 0 approved sample types)
            Test Type Id 2: 2 (INR, 0 sample types, 0 approved sample types)
            Basis: 2 (mandatory)
            Require after new lot: 1 (True)
            QC n type: 1 (days)
            Qc n value: 20
            Management: 1 (lot)
        """
        
        self._wait_for_helper(
            settings_add_qc(*QC_SETTINGS_BASIS))
        self._wait_for_helper(settings_load())
        
        self._wait_for_helper(
            settings_add_qc(*QC_SETTINGS_REQUIREAFTERLOT))
        self._wait_for_helper(settings_load())
        
        self._wait_for_helper(
            settings_add_qc(*QC_SETTINGS_N_TYPE))
        self._wait_for_helper(settings_load())
        
        self._wait_for_helper(
            settings_add_qc(*QC_SETTINGS_N_VALUE))
        self._wait_for_helper(settings_load())
        
        self._wait_for_helper(
            settings_add_qc(*QC_SETTINGS_MANAGEMENT))
        self._wait_for_helper(settings_load())
        
        self._wait_for_helper(
            settings_add_testtype(*QC_SETTINGS_TEST_ID_1))
        self._wait_for_helper(settings_load())
        
        self._wait_for_helper(
            settings_add_testtype(*QC_SETTINGS_TEST_ID_2))
        self._wait_for_helper(settings_load())

    def list_qc_policy(self):
        """
        Lists QC policy.
        Returns:
            Serial output value (list of the QC table)
        """
        return self._wait_for_helper(qc_list())

    def add_single_qc_tst(
            self, lot_num, lot_expiry, test_type, test_time, tot_qc_solutions, qc_sol_number, test_result, test_acceptance, expected=OK):
        """
        Adds a single QC Test

        Args:
            lot_num (int): LOT number
            lot_expiry (datetime): The expiry in number of seconds since epoch
            test_type (int): Test type number (1-5)
            test_time (datetime): The QC test time in number of seconds since epoch
            tot_qc_solutions (int): Total number of QC solutions (1 - 5)
            qc_sol_number (int): The index of the solution number being added (1 - indexed: 1 - 5)
            test_result (int): 0 for PASS and 1 for FAIL
            test_acceptance (int): The status of the test (0-4)
            expected (str): The expected string on the serial interface. Default 'OK_STATUS'
        Returns:
            Serial output value
        """
        cmd = qc_add_qc_tst(lot_num, lot_expiry, test_type, test_time, tot_qc_solutions, qc_sol_number, test_result, test_acceptance)
        return self._wait_for_helper(cmd, expected)

    def add_single_patient_tst(self, lot_num, lot_expiry, test_type, test_time, tot_qc_solutions, test_acceptance, isQualitative, expected=OK):
        """
        Adds a single Patient Test

        Args:
            lot_num (int): LOT number
            lot_expiry (datetime): The expiry in number of seconds since epoch
            test_type (int): Test type number (1-5)
            test_time (datetime): The QC test time in number of seconds since epoch
            tot_qc_solutions (int): Total number of QC solutions (1 - 5)
            test_acceptance (int): The status of the test (0-4)
            isQualitative (int): if it is a qualitative test or not (0-1)
            expected (str):  The expected string on the serial interface. Default 'OK_STATUS'
        Returns:
            Serial output value
        """
        cmd = qc_add_patient_tst(lot_num, lot_expiry, test_type, test_time, tot_qc_solutions, test_acceptance, isQualitative)
        return self._wait_for_helper(cmd, expected)

    def get_qc_status(self, lot_number, test_type, time_to_check=TIME_NOW):
        """
        Returns QC status of a lot number for a particular test type

        Args:
            lot_number: LOT number
            test_type: Test type number (1-5)
            time_to_check: The time of status query in number of seconds since epoch
        Returns:
            The status of the lot for the test type
        """
        return self._wait_for_helper(qc_status(lot_number, test_type, time_to_check))

    def reset_qc_table(self):
        """
        Resets the QC table to be at factory reset state. Ideally this method is called before every test is run.
        This will result in all the 100 rows containing EMPTY records
        """
        self.delete_file(QC_TABLE)
        self.restart_uut()
