'''
Created on 9 Feb 2017

@author: LM

Smoketest for edge_detect functionality

'''

from __future__ import absolute_import
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.inr.base_test_inr import BaseTestInr
from framework.application import application

from .basic_constants import (LED_AS_WHITE_VALUE, EDGE_DETECT_LEFT_EDGE, EDGE_DETECT_RIGHT_EDGE, MEAS_STATE_IDLE,
                             OCCONFIG_COMPLETE, XMSG_COMMAND_COMPLETE, NO_EDGE_DETECT_LEFT_EDGE, NO_EDGE_DETECT_RIGHT_EDGE,
                             EDGE_DETECT_ERROR_CONTITIONS)


#::TODO:: This needs to be from config
home_indicator = 'Homed forward successfully'
edge_detected = 'Centre Position'
edge_not_detected = 'NO_EDGE_DETECTED'
HOME = 'Home'


class TestEdgeDetect(BaseTestInr):

    @classmethod
    def teardown_class(cls):
        super(TestEdgeDetect, cls).teardown_class(format_sd=False)


    def setup(self):
        super(TestEdgeDetect, self).setup()
        self.set_excitation_enabled_disabled(1)
        self.disable_led_check()
        self.loop_count = 3


    def teardown(self):
        self.set_excitation_enabled_disabled(0)


    def detect_edge_loop(self, left_edge, right_edge):
        '''Method for detecting an edge

            :param str left_edge: left start position

            :param str type_input: right ending position

        '''

        self.move_spectrometer_head()

        cmd = application.optical_channel_define(0, left_edge, right_edge)
        wait_string = OCCONFIG_COMPLETE
        self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        self.strip.write_pot(LED_LOOKUP["LED_0"], LED_AS_WHITE_VALUE)
        self.sleep(1)

        cmd = application.scan_spectrometer_channel(0, 0, 5, 1)
        wait_string = XMSG_COMMAND_COMPLETE
        self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        cmd = application.process_spectometer_channel_Scan(0, wavelength=525)
        wait_string = MEAS_STATE_IDLE
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            timeout=10,
            test_step=False,
            error_condition=EDGE_DETECT_ERROR_CONTITIONS
        )

        self.strip.write_pot(LED_LOOKUP["LED_0"], 0)
        self.sleep(1)

        return output

    def test_no_edge_detected(self):
        '''  This test verifies that no edge is detected when it should not.

        The Test requires an instrumented device and strip

        The Test requires the intrumented device to be connected to a console via a debug port

        This test could be read as::

            Given the UUT is powered on
            Given the spectrometer scanning range is too small to allow for edge detect
            When the instrument calculates edge detection value
            Then 'NO_EDGE_DETECT' is displayed on the console
        '''
        
        try:
            self.logging.info(
                '*** Test Start: Edge Detection Test, No Edge Expected')

            left_edge = NO_EDGE_DETECT_LEFT_EDGE
            right_edge = NO_EDGE_DETECT_RIGHT_EDGE

            for i in range(self.loop_count):

                msg = '*** Repeat Test Loop Number: {!s} ***'.format(i + 1)
                self.logging.info(msg)

                output = self.detect_edge_loop(left_edge, right_edge)

                assert not output, 'An edge was detected when it was not supposed to be'

        except AssertionError as e:
            serOut = self.wait_for_serial_output(wait_for_value=XMSG_COMMAND_COMPLETE,
                                                 wrapped_command="ins spdg 5 0 0",
                                                 verbose=False)
            self.logging.debug("SPDG Data :\n{}".format(serOut))
            raise e

    def test_edge_detected(self):
        ''' This test verifies that the edge detect functionality

        The Test requires an instrumented device and strip

        The parameters used in this test match the parameters hardcoded in the source code

        The Test requires the intrumented device to be connected to a console via a debug port

        This test could be read as::

            Given the UUT is powered on
            When the instrument calculates the edge detection value
            Then the console displays the value of the center position
        '''
        
        try:
            self.logging.info(
                '*** Test Start: Edge Detection Test, Edge Detection Expected')

            left_edge = EDGE_DETECT_LEFT_EDGE
            right_edge = EDGE_DETECT_RIGHT_EDGE

            for i in range(self.loop_count):

                msg = '*** Repeat Test Loop Number: {!s} ***'.format(i + 1)
                self.logging.info(msg)

                output = self.detect_edge_loop(left_edge, right_edge)

                if output:
                    msg = 'Received output instead of bool {}'.format(output)
                    self.logging.warning(msg)
                    output = 'Centre Position' in output

                assert output, 'An edge was not detected when it was supposed to be'

        except AssertionError as e:
            serOut = self.wait_for_serial_output(wait_for_value=XMSG_COMMAND_COMPLETE,
                                                 wrapped_command="ins spdg 5 0 0",
                                                 verbose=False)
            self.logging.debug("SPDG Data :\n{}".format(serOut))
            raise e
