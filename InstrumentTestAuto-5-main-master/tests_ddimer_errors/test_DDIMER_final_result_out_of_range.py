"""
Test for D-Dimer assay results falling outside the analytic range.

This test verifies that the instrument displays an error and aborts the test
when the final signal from all channels is outside the threshold check limit
specified in the lot file for the D-Dimer assay.

Reference: S-RD-DOUT-00141 D-dimer Assay Proc Spec.
"""

from __future__ import absolute_import

import packaging.version

from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.test.test import BaseTestCase

DDIMER_MIN_MAX_0 = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_MIN_MAX_0.lct'
DDIMER_MIN_MAX_100000 = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_MIN_MAX_100000.lct'

MIN_RANGE_100000 = "<100,000"
MIN_RANGE_100000_NO_COMMA_SEPARATOR = "<100000"
MIN_RANGE_0 = ">0"
FINAL_RESULT_BLOCK = 2


class TestDdimerOutOfRange(BaseTestDDimer):


    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        """
        Performs setup before any tests in this class run.

        This method is a placeholder as the main setup is handled by `setup()`.
        """
        super(TestDdimerOutOfRange, self).setup_class(nfc_tag="")
        super(TestDdimerOutOfRange, self).setup()


    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestDdimerOutOfRange, self).teardown_class()
        
        
    def _verify_quantitative_standard_value_text(self):
        """
               Verifies the quantitative standard value text displayed on the screen.

               This method retrieves the quantitative standard value from the test result
               block and checks if it matches the expected out-of-range display (e.g., '>0' or '<100000').

               Returns:
                   str: The quantitative standard value text.
               """
        
        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)
        
        quant_result_text = tr_file.result_x_quantitative_standard_value_text(
            block_number = FINAL_RESULT_BLOCK)

        self.logging.info(f"QuantitativeStandardValueText : {quant_result_text}")
        
        return quant_result_text

    def _open_door_and_insert_strip(self, scan_lot_file=True):
        """
                Handles the strip insertion and optional lot file reading sequence.

                This method waits for the 'INSERT_STRIP_SCREEN' UI event, opens the door,
                inserts the strip, and optionally reads the lot file from the SD card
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

    def _read_calibration_lot_file(self, retry=True):
        """
               Reads the calibration lot file from the instrument.

               This method interacts with the UI to initiate reading of the lot file.
               It can handle retries if the initial attempt fails.

               Args:
                   retry (bool): True to attempt a retry via the manual install button, False otherwise (default: True).
               """
        _serOut = bytearray()

        if retry:
            self.touch_ui_object(self.po.popups.manual_install_button)

            _serOut = self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN",
                                                  test_step=True)
        else:
            self.touch_ui_object(self.po.errors.ok_button_error003)

    
    
    def test_DDIMER_out_of_range_min_max_100000(self):
        """
               Validates D-Dimer result capping at the upper analytic range (<100,000).

               This test simulates a D-Dimer assay producing a very high optical signal,
               ensuring the instrument caps the result to '<100,000' as per analytical range
               specifications.

               Raises:
                   AssertionError: If lot file programming fails, if the D-Dimer sequence
                                   doesn't generate a result, or if the displayed result
                                   is not capped correctly.
               """
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Final result out of range < 100.000.')

        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_MIN_MAX_100000),'FAIL: Error programming new tag.'

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
        
        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        quant_standard_value_text = self._verify_quantitative_standard_value_text()

        software_version = BaseTestCase.uut_meta.version.combined

        self.logging.info(f"software_version : {software_version}")
        
        if software_version >= packaging.version.Version("1.26.0.RC0"):
            assert (quant_standard_value_text == MIN_RANGE_100000_NO_COMMA_SEPARATOR), "FAIL: DDIMER is inside of analytical limits"
        else:
            assert (quant_standard_value_text == MIN_RANGE_100000), "FAIL: DDIMER is inside of analytical limits"
        
        self.logging.info(
            '*** Test Complete: DDIMER simulated system test - Final result out of range < 100.000.')
        
        
    def test_DDIMER_out_of_range_min_max_0(self):
        """
        Validates D-Dimer result capping at the lower analytic range (>0).

        This test simulates a D-Dimer assay producing a very low optical signal,
        ensuring the instrument caps the result to '>0' as per analytical range
        specifications.

        Raises:
            AssertionError: If lot file programming fails, if the D-Dimer sequence
                            doesn't generate a result, or if the displayed result
                            is not capped correctly.
        """
        # Copy the appropriate Lot file from those available.
        self.logging.info(
            '*** Test Start: DDIMER simulated system test - Final result out of range > 0.0.')

        assert self.overwrite_and_program_new_lot_file(
                                                       lct_file_path=DDIMER_MIN_MAX_0),'FAIL: Error programming new tag.'

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)
        
        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        quant_standard_value_text = self._verify_quantitative_standard_value_text()
        
        assert (quant_standard_value_text == MIN_RANGE_0), "FAIL: DDIMER is inside of analytical limits"
        
        self.logging.info('*** Test Complete: DDIMER simulated system test - Final result out of range > 0.0.')

