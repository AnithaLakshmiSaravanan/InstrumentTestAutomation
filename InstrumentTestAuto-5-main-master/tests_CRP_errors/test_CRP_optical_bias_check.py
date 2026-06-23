'''Test for CRP assay - Optical Bias Check Error.

This test verifies that the instrument correctly handles optical bias check errors
during the CRP assay process. It ensures proper error detection and handling when
optical bias limits are exceeded.

Key Features:
- Validates optical bias check error generation
- Verifies error handling and test abortion behavior
- Ensures proper error message display

Reference: S-RD-DOUT-00166 CRP Assay Proc Spec
'''
from __future__ import absolute_import
from framework.immuno.base_test_crp import BaseTestCRP
from framework.immuno.immuno_constants import ERROR_LOTFILE_OPTICAL_BIAS_LIMIT_CHECKS, CRP_HEADER_FILE

CRP_OPTICAL_BIAS_ERR_FILE1 = "crp_binaries/assay_processing_lcfs/Master_CRP_1000243_optical_bias_error.lct"


class TestCRPOpticalBiasCheckError(BaseTestCRP):

    @classmethod
    def setup_class(cls):
        """Initialize test class setup."""
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls):
        """Clean up test class resources."""
        pass  # the normal teardown procedure will be performed for every test

    def setup(self):
        """Initialize test setup for each test method.
        
        Sets up lot files on instrument. Uses the same script file in each case.
        Pauses between sending each file to ensure the operation is complete.
        """
        super(TestCRPOpticalBiasCheckError, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestCRPOpticalBiasCheckError, self).setup()

    def teardown(self):
        """Clean up resources after each test method.
        
        Deletes lot files from instrument.
        """
        super(TestCRPOpticalBiasCheckError, self).teardown_class()

    def crp_setup_with_patient_user_setup_optical_bias_check(self,
                                                             log_in=True,
                                                             home_screen=True,
                                                             scan_lot_file=True,
                                                             patient_id=None,
                                                             first_name=None,
                                                             last_name=None):
        """Setup CRP test with patient details and optical bias check configuration.

        Args:
            log_in (bool): Whether to perform user login
            home_screen (bool): Whether to start from home screen
            scan_lot_file (bool): Whether to scan lot file
            patient_id (str, optional): Patient ID
            first_name (str, optional): Patient first name
            last_name (str, optional): Patient last name
        """
        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

    def _read_calibration_lot_file(self, retry=True):
        """Read calibration lot file with optional retry mechanism.

        Args:
            retry (bool): Whether to attempt retry on failure
        """
        _serOut = bytearray()

        if retry:
            self.touch_ui_object(self.po.popups.manual_install_button)

            _serOut = self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN",
                                                  test_step=True)

            self.wait_for_serial_output('Deleted Lot file 1000243 due to error.')
        else:
            self.touch_ui_object(self.po.errors.ok_button_error003)

    def _open_door_and_insert_strip(self, scan_lot_file=True):
        """Handle strip insert and lot file read sequence.

        This method manages the sequence of:
        1. Waiting for insert strip screen
        2. Opening the door
        3. Inserting the strip
        4. Optionally reading lot file

        Args:
            scan_lot_file (bool): Whether to read lot file in this sequence
        """
        self._wait_for_insert_strip_screen()

        self._open_the_door()

        # Insert Strip
        if scan_lot_file:
            self._insert_a_strip_and_read_lot_file()
        else:
            self._insert_a_strip("XMSG_STRIP_DETECTED")

    def test_CRP_optical_bias_check_error(self):
        """Verify optical bias check error handling in CRP assay.

        This test verifies that the instrument correctly detects and handles
        optical bias check errors during the CRP assay process.

        Steps:
            1. Program new lot file with optical bias error configuration
            2. Setup CRP test with patient details
            3. Verify error detection and handling
            4. Clean up and validate test completion

        Expected Results:
            - System should detect optical bias check error
            - Appropriate error message should be displayed
            - Test should be aborted
            - Error should be cleared successfully
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=CRP_OPTICAL_BIAS_ERR_FILE1), 'FAIL: Error programming new tag.'

        self.logging.info('*** Test Start: CRP simulated system test - Optical bias error.')

        self.crp_setup_with_patient_user_setup_optical_bias_check()

        verdict = self.wait_for_serial_output(ERROR_LOTFILE_OPTICAL_BIAS_LIMIT_CHECKS, timeout=30)

        self.clear_error_lcf_106()

        self.remove_strip_and_close_door()

        assert verdict, 'FAIL: CRP failed to generate optical bias error.'

        self.logging.info('*** Test Complete: CRP simulated system test - Optical bias error.')
