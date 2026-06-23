"""
Created on 09 September 2019

Tests added as part of QC policy API testing activity

@author: PS
"""
from __future__ import absolute_import
import os
import shutil
import time
from random import randint

# pylint: disable=import-error
from framework.assay_general.constants import ANIM_MED_WAIT
from tests_qc_policy.qc_policy_constants import (
    DAY, INTER_RECORD_SLEEP, MAXM_SOLN_NUM, OK, PASS,
    QC_TABLE, RESULT_PARAM_STATE_ACCEPTED,
    RANDINT_RANGE, VALID_STATUS_MESSAGE
)
from tests_qc_policy.qc_policy_utils import QCPolicyManagementUtil, TIME_NOW


POSITIVE_LOT_EXPIRY = TIME_NOW + 40 * DAY
NEGATIVE_LOT_EXPIRY = TIME_NOW - 10 * DAY
VALID_QC_TIME = TIME_NOW + 10 * DAY


class TestQCPolicyDataChecksum(QCPolicyManagementUtil):
    """
    This is the container class for the tests which test QC Policy management data checksum
    """
    @staticmethod
    def rand_int():
        return randint(RANDINT_RANGE[0], RANDINT_RANGE[1])


    def test_srs_4247_4248_file_checksum(self):
        """
        Test to check qc policy file integrity is checksum protected. QC policy management resets the table on a reboot
        when it finds corrupted QC policy file. If the data in the filesystem is corrupted while in use, the cached data
        will not get affected.
        """
        self.logging.info('*** Test Start:  Test QC data checksum protection')
        table_file = "qc.dat"
        qc_directory = '\\qc'
        test_type = 2
        test_time = TIME_NOW + 2 * DAY

        for position in [1, 2, 3]:
            lots = []
            self.reset_qc_table()
            self.settings_add_default()  # pylint: disable=bad-option-value
            for _ in range(9):
                lot_num = self.rand_int()
                while lot_num in lots:
                    lot_num = self.rand_int()
                lots.append(lot_num)
                self.logging.info("The LOT number being used in this section is {}".format(lot_num))
                for j in range(1, MAXM_SOLN_NUM + 1):
                    # The addition is normally done manually and will not be on a for-loop.
                    # For automation, adding in a loop without delay causes table update issues.
                    time.sleep(INTER_RECORD_SLEEP)
                    out_value = self.add_single_qc_tst(
                        lot_num, POSITIVE_LOT_EXPIRY, test_type, test_time, MAXM_SOLN_NUM, j, PASS, RESULT_PARAM_STATE_ACCEPTED)
                    assert OK in out_value, "Could not add a QC tests for lot {}".format(lot_num)

            for i in range(9):
                out_value = self.get_qc_status(lots[i], test_type)
                assert VALID_STATUS_MESSAGE in out_value, "Lot {} should be VALID but {}".format(lots[i], out_value)

            self.fetch_file_from_freya(table_file, qc_directory)
            self.sleep(ANIM_MED_WAIT)
            # The fetched file will be stored with a name `\qc\qc.dat`.
            # ('\' being part of the filename and not a path separator).
            if os.path.exists(QC_TABLE):
                os.rename(QC_TABLE, table_file)

            backed_result_file = 'back_' + table_file
            shutil.copyfile(table_file, backed_result_file)

            self.logging.info("Running corrupted file test {}".format(position))
            self.corrupt_file_data(table_file, position)
            self.send_file_to_freya(table_file, qc_directory)

            # Restore uncorrupted qc.dat file in the pi
            shutil.copyfile(backed_result_file, table_file)

            # The changes to qc policy only gets applied after a log-off-log-on
            self.restart_uut()
            self._assert_empty_table()

        # Cleanup the downloaded files
        for _file in [table_file, backed_result_file]:
            if os.path.exists(_file):
                os.remove(_file)
