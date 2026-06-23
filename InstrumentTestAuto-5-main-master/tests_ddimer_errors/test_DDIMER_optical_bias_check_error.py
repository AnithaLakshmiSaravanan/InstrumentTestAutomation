"""
Test for D-Dimer assay optical bias check error generation.

This test verifies that the instrument displays an error when an optical bias
check limit specified in the lot file is exceeded.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import ERROR_LOTFILE_OPTICAL_BIAS_LIMIT_CHECKS, DDIMER_HEADER_FILE

DDIMER_OPTICAL_BIAS_ERROR = "ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_optical_bias_error.lct"


class TestDdimerOpticalBiasCheckError(BaseTestDDimer):

    @classmethod
    def setup_class(cls) :
        super(TestDdimerOpticalBiasCheckError, cls).setup_class(nfc_tag='', nfc_fail_hard=False)


    def ddimer_setup_with_patient_user_setup_optical_bias_check(self,
                                                                log_in=True,
                                                                home_screen=True,
                                                                scan_lot_file=True,
                                                                patient_id=None,
                                                                first_name=None,
                                                                last_name=None):
        """
              Sets up the D-Dimer environment for optical bias check with patient details.

              This test performs the standard D-Dimer simulation setup, including
              user login, home screen navigation, patient detail entry, and strip
              insertion with optional lot file scanning, specifically for optical bias testing.
              """

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)


    def _read_calibration_lot_file(self, retry=True):
        """
             Reads the calibration lot file.

             This test initiates the lot file read sequence and includes retry logic
             in case of an error while storing the file on the SD card.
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
        """
         Handles the strip insertion and optional lot file reading sequence.

         This test  waits for the 'INSERT_STRIP_SCREEN' UI event, opens the door,
         and inserts the strip. It will also read the lot file and store it on
         the SD card if `scan_lot_file` is True.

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


    def test_DDIMER_optical_bias_check_error(self):
        """
         Validates D-Dimer optical bias check error generation.

         This test simulates the D-Dimer process to the point of intentionally
         triggering an optical bias error. It verifies that the instrument correctly
         generates and reports this error.

         Raises:
             AssertionError: If lot file programming fails, or if the expected
                             optical bias error is not detected.
         """

        assert self.overwrite_and_program_new_lot_file(lct_file_path= DDIMER_OPTICAL_BIAS_ERROR
                                                       ), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Optical bias error.')

        self.ddimer_setup_with_patient_user_setup_optical_bias_check()

        verdict = self.wait_for_serial_output(ERROR_LOTFILE_OPTICAL_BIAS_LIMIT_CHECKS, timeout=30)

        self.clear_error_lcf_106()

        self.remove_strip_and_close_door()

        assert verdict, 'FAIL: DDIMER failed to generate optical bias error.'

        self.logging.info('*** Test Complete: DDIMER simulated system test - Optical bias error.')


