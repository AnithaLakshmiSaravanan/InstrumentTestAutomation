'''
Created on 9 Feb 2017

@author: LM

Smoketest for edge_detect functionality

'''

from __future__ import absolute_import
import time

from framework.inr.base_test_inr import BaseTestInr
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.inr import inr_constants
from framework.assay_general import constants


EDGE_DETECT_LEFT_EDGE = inr_constants.EDGE_DETECT_LEFT_EDGE
EDGE_DETECT_RIGHT_EDGE =  inr_constants.EDGE_DETECT_RIGHT_EDGE

#EDGE_DETECT_LEFT_EDGE = 2900
#EDGE_DETECT_RIGHT_EDGE =  4100
EDGE_DETECT_ERROR_CONTITIONS = inr_constants.EDGE_DETECT_ERROR_CONTITIONS
XMSG_COMMAND_COMPLETE = constants.XMSG_COMMAND_COMPLETE

OUT_OF_CHANNEL_SHIFT = 600
SCAN_STEP_SIZE = 5

LED_LEVEL = 54

RANGE_START = 5
RANGE_END = 20
RANGE_STEP = OUT_OF_CHANNEL_SHIFT / RANGE_END

#::TODO:: This needs to be from config
edge_detected = 'Centre Position'


class TestEdgeDetect(BaseTestInr):

    def __init__(self):
        super(TestEdgeDetect, self).__init__()
        self.logging.debug("TestEdgeDetect.__init__()")
        self.loop_count = 3
        self.payloads = []
    
    
    def setup(self):
        super(TestEdgeDetect, self).setup()
        self.set_excitation_enabled_disabled(1)
    
    
    def teardown(self):
        self.set_excitation_enabled_disabled(0)
    

    def _trigger_edge_detect(self):
        output = self.wait_for_serial_output(
                        "MEAS_STATE_IDLE",
                        timeout=30,
                        wrapped_command="INS SCDLS 0")

        return output


    def save_raw_edge_data(self):

        raw_data_from_ssc = self.wait_for_serial_output(
            'SOURCE:Spectro Scan Prin',
            test_step=True,
            timeout=50,
            wrapped_command='INS SPDG 5 0 0'
        )

        raw_data_from_ssc = str(raw_data_from_ssc)

        split_payload = raw_data_from_ssc.split('\n')
        self.payloads = []
        head_position = EDGE_DETECT_LEFT_EDGE

        for _i, output in enumerate(split_payload):
            output = output.replace('>>>', '')
            if 'pixelData' in output:
                output = output[output.find(
                    'pixelData'):-5].replace('pixelData=', '')
                output = output.split(' ')
                output.insert(0, "{}".format(head_position))
                head_position += SCAN_STEP_SIZE
                self.payloads.append(output)


    def write_out_csv_file(self, file_name):
        header = ['Position', '1', '2', '3', '4', '5', '6', '7', '8']
        with open(file_name, 'w+') as outfile:
            outfile.write(','.join(header))
            outfile.write('\r\n')
            for _indx, item in enumerate(self.payloads):
                outfile.write(','.join(item))
                outfile.write('\r\n')

    def detect_edge_loop(self, left_edge, right_edge):
        '''Method for detecting an edge

            :param str left_edge: left start position

            :param str type_input: right ending position

        '''

        self.move_spectrometer_head()
        self.sleep(2)

        cmd = 'INS OCCONFIG 0 {!s} {!s}'.format(left_edge, right_edge)
        self.wait_for_serial_output('OCCONFIG, STATUS:OK_STATUS',
                                    wrapped_command=cmd,
                                    test_step=True, timeout=40
                                    )
        time.sleep(2)
        scan_channel = 'INS SPSC 0 0 {} 1'.format(SCAN_STEP_SIZE)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    wrapped_command=scan_channel,
                                    test_step=True, timeout=40
                                    )

        output = self._trigger_edge_detect()

        edge_detect_failure = False
        for econ in EDGE_DETECT_ERROR_CONTITIONS:
            if econ in output: edge_detect_failure = True

        if output: edge =  False if edge_detect_failure else (edge_detected in output)

        return edge, output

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

        self.logging.info(
            '*** Test Start: Edge Detection Test, Edge Detection Expected')

        self.strip.write_pot(LED_LOOKUP["LED_0"], LED_LEVEL)
        self.sleep(2)

        edge, output = self.detect_edge_loop(EDGE_DETECT_LEFT_EDGE, EDGE_DETECT_RIGHT_EDGE)
        filename = '/tmp/outfile_{!s}'.format(LED_LEVEL)
        self.save_raw_edge_data()

        if not edge:
            self.logging.info(output)
            filename += ".csv"
            self.write_out_csv_file(filename)

        else:
            filename += "_edge.csv"
            self.write_out_csv_file(filename)

            for i in range(RANGE_START, RANGE_END):
                msg = '*** Repeat Test Loop Number: {!s} ***'.format(i)
                self.logging.info(msg)
                offset = RANGE_STEP * (i+1)
                filename = '/tmp/outfile_{!s}_edge'.format(offset)
                left = EDGE_DETECT_LEFT_EDGE - offset
                right = EDGE_DETECT_RIGHT_EDGE - offset

                # This is a test for the out of channel detection
                channel, output = self.detect_edge_loop(left, right)
                self.save_raw_edge_data()

                if (not channel):
                    filename += "_channel_ok"

                filename += ".csv"
                self.write_out_csv_file(filename)
