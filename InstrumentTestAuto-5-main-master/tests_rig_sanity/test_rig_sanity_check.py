'''
Created on 6 Sep 2018
based on tests_basic/test_bcr and test_edge_detect

@author: NHO
'''
from __future__ import absolute_import
import os
from framework.GPIO.gpio_constants import LED_LOOKUP

from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import EDGE_DETECT_LEFT_EDGE, EDGE_DETECT_RIGHT_EDGE, EDGE_DETECT_ERROR_CONTITIONS
from framework.assay_general.constants import XMSG_COMMAND_COMPLETE, OCCONFIG_COMPLETE, MEAS_STATE_IDLE


NUM_OF_LOOPS_TO_PERFORM = 500

class TestSanityRigCheck(BaseTestInr):
    bcr_failure = 0
    nfc_failure = 0
    ed_failure = 0
    loops_done = 0


    def _turn_off_EdgeDetect_LED(self):
        self.strip.write_pot(LED_LOOKUP["LED_0"], 0)


    def _read_bcr_loop(self):
        try:
            assert self.wait_for_serial_output("SCH_STRIP_BARCODE",
                                               test_step=False,
                                               error_condition='XMSG_BARCODE_MISREAD',
                                               wrapped_command=self.application.bcr_read), "-"
        except AssertionError:
            self.logging.error("Failure reading Barcode!")
            return False

        return True


    def _detect_edge_loop(self, left_edge, right_edge):
        '''Method for detecting an edge
            :param str left_edge: left start position
            :param str type_input: right ending position
        '''

        self.move_spectrometer_head()
        try:
            cmd = self.application.optical_channel_define(0, left_edge, right_edge)
            wait_string = OCCONFIG_COMPLETE
            self.wait_for_serial_output(
                wait_string,
                wrapped_command=cmd,
                test_step=True,
                timeout=25
            )

            cmd = self.application.scan_spectrometer_channel(0, 0, 5, 1)
            wait_string = XMSG_COMMAND_COMPLETE
            self.wait_for_serial_output(
                wait_string,
                wrapped_command=cmd,
                test_step=True,
                timeout=25
            )

            cmd = self.application.process_spectometer_channel_Scan(0)
            wait_string = MEAS_STATE_IDLE
            output = self.wait_for_serial_output(
                wait_string,
                wrapped_command=cmd,
                timeout=10,
                test_step=False,
                error_condition=EDGE_DETECT_ERROR_CONTITIONS
            )

            assert output, "-"
            assert 'Centre Position' in output, "-"

        except AssertionError:
            self.logging.error("Failure Detecting an Edge!")
            return False

        return output


    def _read_nfc_loop(self):
        try:
            outStr =  self.wait_for_serial_output("SCH_NFC_READ_TAG_RESPONSE",
                                                  test_step=False,
                                                  wrapped_command="nfc rt30")

            assert outStr, "-"
            assert "Data File read OK" in outStr, "-"

        except AssertionError:
            self.logging.error("Failure reading the NFC card!")
            return False

        return True


    def do_read_bcr(self):
        '''This tests assesses the barcode read functionality

           This tests passes if the console output captures a barcode
           number on each loop that matches that of the strip insterted.
        '''
        self.logging.info('*** Barcode Read Console Command Test ***')

        if not self._read_bcr_loop():
            self.bcr_failure += 1
        self.sleep(0.5)



    def do_edge_detected(self):
        ''' This test verifies that the edge detect functionality

        The Test requires an instrumented device and strip

        The parameters used in this test match the parameters hardcoded in the source code

        The Test requires the intrumented device to be connected to a console via a debug port

        This test could be read as::

            Given the UUT is powered on
            When the instrument calculates the edge detection value
            Then the console displays the value of the center position
        '''
        self.logging.info('*** Edge Detection Test, Edge Detection Expected ***')

        self._turn_on_led_for_edge_detect()
        if not self._detect_edge_loop(EDGE_DETECT_LEFT_EDGE, EDGE_DETECT_RIGHT_EDGE):
            self.ed_failure += 1
        self._turn_off_EdgeDetect_LED()
        self.sleep(0.5)


    def do_read_nfc(self):
        '''This assesses the nfc card read functionality

           This test passes if the console output captures a Data File
           on each loop.
        '''
        self.logging.info('*** NFC Read Console Command Test ***')

        if not self._read_nfc_loop():
            self.nfc_failure += 1
        self.sleep(0.5)


    def test_00_rig_sanity_setup(self):
        ''' This test combines extended Barcode reading, NFC Lot Card reading, and Edge Detect

            This test always passes - it's a setup for the following checks.
            This is done to ensure that all tests complete, and all results are clearly displayed
        '''
        self.logging.info(".... Test Start: test_00_rig_sanity_setup ....")

        if 'SANITY_TEST_LOOPS' in os.environ:
            try:
                loop_count = int(os.environ['SANITY_TEST_LOOPS'])
            except ValueError:
                assert False, "SANITY_TEST_LOOPS environment variable setup, but not an integer"
        else:
            loop_count = NUM_OF_LOOPS_TO_PERFORM

        for i in range(loop_count):
            msg = '*** Repeat Test Loop Number: {!s} ***'.format(i + 1)
            self.logging.info(msg)
            self.loops_done += 1

            self.do_read_bcr()
            self.do_read_nfc()
            self.do_edge_detected()


    def test_01_rig_sanity_barcode_read(self):
        self.logging.info(".... Test Start: test_01_rig_sanity_barcode_read ....")
        msg = "There were {} failures, out of {}, reading the Barcode".format(self.bcr_failure,
                                                                              self.loops_done)
        assert self.bcr_failure == 0, msg


    def test_02_rig_sanity_nfc_card_read(self):
        self.logging.info(".... Test Start: test_02_rig_sanity_nfc_card_read ....")
        msg = "There were {} failures, out of {}, reading the NFC Card".format(self.nfc_failure,
                                                                               self.loops_done)
        assert self.nfc_failure == 0, msg


    def test_03_rig_sanity_edge_detect(self):
        self.logging.info(".... Test Start: test_03_rig_sanity_edge_detect ....")
        msg = "There were {} edge detection failures, out of {} attempts".format(self.ed_failure,
                                                                                 self.loops_done)
        assert self.ed_failure == 0, msg

