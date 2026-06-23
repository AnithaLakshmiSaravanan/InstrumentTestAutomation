"""
Test for D-Dimer assay calibration curve validation (SRS-5029).

This test verifies that the instrument uses the "Number Assay Calibration Curves"
parameter to limit calibration assessment and generates an error if the number of
calibration curves in the lot file does not match this parameter.

Reference: SRS-5029, S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_ddimer import BaseTestDDimer


DDIMER_ASSAY_CAL_CURVE_HCT_MOD = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_number_assay_cal_curve_mod_hct.lct'
DDIMER_ASSAY_CAL_CURVE_DDIMER_MOD = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_number_assay_cal_curve_mod_ddimer.lct'

ERROR_LF_PARSING_HCT = 'ERROR: LF PARSING:: ASSAY 0 - Expected 2 Total Calibration Curves, found 3 Standard and 0 Sub-Lot.'
ERROR_LF_PARSING_DDIMER = 'ERROR: LF PARSING:: ASSAY 2 - Expected 1 Total Calibration Curves, found 3 Standard and 0 Sub-Lot.'

class TestDDimerNumberAssayCalCurveMod(BaseTestDDimer):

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
        super(TestDDimerNumberAssayCalCurveMod, self).setup_class(nfc_tag='', nfc_fail_hard=False)
        super(TestDDimerNumberAssayCalCurveMod, self).setup()


    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestDDimerNumberAssayCalCurveMod, self).teardown_class()


    def immuno_setup_no_patient_invalid_num_of_assay_curves(self,
                                                            log_in=True,
                                                            home_screen=True,
                                                            scan_lot_file=True,
                                                            patient_id=None,
                                                            first_name=None,
                                                            last_name=None,
                                                            lot_error=''):
        """
               This test D-Dimer simulation test expecting an invalid assay curve error.

               This method performs a typical D-Dimer assay setup, but is configured
               to trigger and detect an error related to an incorrect number of assay curves.

               Args:
                   log_in (bool): Whether to perform user login.
                   home_screen (bool): Whether to navigate to the home screen.
                   scan_lot_file (bool): Whether to scan the lot file.
                   patient_id (str): Patient ID.
                   first_name (str): Patient's first name.
                   last_name (str): Patient's last name.
                   lot_error (str): The expected lot file parsing error string.

               Returns:
                   bool: True if the expected error was detected, False otherwise.
               """

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        result = self.wait_for_serial_output(lot_error,
                                             test_step=False,
                                             timeout=20)

        return result


    def _read_calibration_lot_file(self, retry=True):
        """
                Reads the calibration lot file and stores it on the SD card.

                This test initiates the lot file read sequence, optionally retrying
                in case of an error, and expects a lot file parsing failure.

                Args:
                    retry (bool): True to retry reading the lot file if an error occurs (default: True).
                """
        _serOut = bytearray()

        if retry:
            self.touch_ui_object(self.po.popups.manual_install_button)

            _serOut = self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN",
                                                  test_step=True)

            self.wait_for_serial_output('Lot file 1000243 parsing failure (ERROR_LOTFILE_INVALID)')

        else:
            self.touch_ui_object(self.po.errors.ok_button_error003)


    def _open_door_and_insert_strip(self, scan_lot_file=True):
        """
               Handles the strip insertion and optional lot file reading sequence.

               This test waits for the 'INSERT_STRIP_SCREEN' UI event, opens the door,
               and inserts the strip. Optionally reads the lot file from the SD card
               based on the `scan_lot_file` argument.

               Args:
                   scan_lot_file (bool): True to read the lot file, False otherwise (default: True).
               """
        self._wait_for_insert_strip_screen()

        self._open_the_door()

        # Insert Strip
        if scan_lot_file:
            self._insert_a_strip_and_read_lot_file()
        else:
            self._insert_a_strip("XMSG_STRIP_DETECTED")


    def test_DDimer_number_assay_cal_curve_HCT_modified(self):
        """
               Validates SRS-5029 for HCT when assay calibration curves are modified.

               This test verifies that the instrument throws an error and aborts the test
               if the configured "Number Assay Calibration Curves" for HCT does not match
               the actual number of Lot Calibration Curves in the loaded lot file.

               Raises:
                   AssertionError: If lot file programming fails, or if the expected
                                   lot parsing error is not detected.
               """
        assert self.overwrite_and_program_new_lot_file(lct_file_path= DDIMER_ASSAY_CAL_CURVE_HCT_MOD),'FAIL: Error programming new tag.'

        self.logging.info(
            '*** Test Start: D-Dimer simulated smoke test - verifying SRS-5029 - HCT.')

        verdict = self.immuno_setup_no_patient_invalid_num_of_assay_curves(lot_error=ERROR_LF_PARSING_HCT)

        self.wait_for_serial_output(UI_STRINGS.INVALID_LOT_FILE_GUI,
                                    test_step=False,
                                    timeout=10)

        self.clear_test_operational_error()

        assert verdict, 'FAIL: LOT file was parsed successfully.'

        self.logging.info(
            '*** Test Complete: D-DImer simulated smoke tests - verifying SRS-5029 - HCT.')


    def test_DDimer_number_assay_cal_curve_DDIMER_modified(self):
        """
        Validates SRS-5029 for D-Dimer when assay calibration curves are modified.

        This test verifies that the instrument throws an error and aborts the test
        if the configured "Number Assay Calibration Curves" for D-Dimer does not match
        the actual number of Lot Calibration Curves in the loaded lot file.

        Raises:
            AssertionError: If lot file programming fails, or if the expected
                            lot parsing error is not detected.
        """
        assert self.overwrite_and_program_new_lot_file(lct_file_path= DDIMER_ASSAY_CAL_CURVE_DDIMER_MOD), 'FAIL: Error programming new tag.'

        self.logging.info(
            '*** Test Start: D-Dimer simulated system test - verifying SRS-5029 - DDIMER.')

        verdict = self.immuno_setup_no_patient_invalid_num_of_assay_curves(lot_error=ERROR_LF_PARSING_DDIMER)

        self.wait_for_serial_output(UI_STRINGS.INVALID_LOT_FILE_GUI,
                                    test_step=False,
                                    timeout=10)

        self.clear_test_operational_error()



        assert verdict, 'FAIL: LOT file was parsed successfully.'

        self.logging.info(
            '*** Test Complete: D-DImer simulated system tests - verifying SRS-5029 - DDIMER.')


