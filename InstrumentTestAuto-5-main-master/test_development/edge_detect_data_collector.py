'''
Created on 9 Feb 2017

@author: LM

Smoketest for edge_detect functionality

'''

from __future__ import absolute_import
import fnmatch
import os
import shutil
import tempfile
import time

from framework.application import application
from framework.config.config import PER_UUT_CONFIG
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import EDGE_DETECT_LEFT_EDGE, \
    EDGE_DETECT_RIGHT_EDGE, NO_EDGE_DETECT_LEFT_EDGE, NO_EDGE_DETECT_RIGHT_EDGE, \
    EDGE_DETECT_ERROR_CONTITIONS
from framework.assay_general.constants import XMSG_COMMAND_COMPLETE, OCCONFIG_COMPLETE, \
    MEAS_STATE_IDLE, SPECTRO_COMMAND_COMPLETE

SCAN_STEP_SIZE = 5
INITIAL_STEP_SIZE = 5

RANGE_START = 30
RANGE_END = 60

OUTFILE_LOCATION = "/tmp"
OUTFILE_ROOT = "outfile"

DATASET1 = "scan1"
DATASET2 = "scan2"

#::TODO:: This needs to be from config
edge_detected = 'Centre Position'
WHITE_VALUE_STR = 'WHITE_VALUE'
UPDATE_INI = 'UPDATE_INI'


class TestEdgeDetect(BaseTestInr):

    def __init__(self):
        super(TestEdgeDetect, self).__init__()
        self.logging.debug("TestEdgeDetect.__init__()")
        self.rerun=[]
        self.payloads = {}
        self._purge_output_files()
    
    
    def setup(self):
        super(TestEdgeDetect, self).setup()
        self.set_excitation_enabled_disabled(1)
    
    
    def teardown(self):
        self.set_excitation_enabled_disabled(0)
    
    
    def _trigger_edge_detect(self, verbose=True):
        cmd = application.process_spectometer_channel_Scan(0, wavelength=525)
        output = self.wait_for_serial_output(
            MEAS_STATE_IDLE,
            wrapped_command=cmd,
            timeout=30,
            verbose=verbose
        )
        return output

    def _purge_output_files(self, channel_data_only=False, only_on_success=False):
        file_list = os.listdir(OUTFILE_LOCATION)

        channel_ok_list = fnmatch.filter(file_list, "{}_*_edge_channel_ok.csv".format(OUTFILE_ROOT))
        success = True if len(channel_ok_list) > 0 else False

        if (not only_on_success) or (only_on_success and success):
            if not channel_data_only:
                outfile_list = fnmatch.filter(file_list, "{}*.csv".format(OUTFILE_ROOT))
            else:
                outfile_list = fnmatch.filter(file_list, "{}_*_c1_data.csv".format(OUTFILE_ROOT))

            for filename in outfile_list:
                del_file = "{}/{}".format(OUTFILE_LOCATION, filename)
                os.remove(del_file)

    def save_raw_edge_data(self, key, left_edge):
        raw_data_from_ssc = self.wait_for_serial_output(
            SPECTRO_COMMAND_COMPLETE,
            test_step=True,
            timeout=50,
            verbose=False,
            wrapped_command='INS SPDG 5 0 0'
        )

        raw_data_from_ssc = str(raw_data_from_ssc)

        split_payload = raw_data_from_ssc.split('\n')
        self.payloads[key] = []
        head_position = left_edge

        for _i, output in enumerate(split_payload):
            output = output.replace('>>>', '')
            if 'pixelData' in output:
                output = output[output.find(
                    'pixelData'):-5].replace('pixelData=', '')
                output = output.split(' ')
                output.insert(0, "{}".format(head_position))
                head_position += SCAN_STEP_SIZE
                self.payloads[key].append(output)

    def write_out_csv_file(self, key, file_name):
        assert key in self.payloads, "Invalid key ({}) given for the Spectrometer data".format(key)
        header = ['Position', '1', '2', '3', '4', '5', '6', '7', '8']
        with open(file_name, 'w+') as outfile:
            outfile.write(','.join(header))
            outfile.write('\r\n')
            for _, item in enumerate(self.payloads[key]):
                outfile.write(','.join(item))
                outfile.write('\r\n')

    def detect_edge_loop(self, lvl, left_edge, right_edge, verbose=True):
        '''Method for detecting an edge:
           Use the spectrometer to search for an edge -
           return False if any errors occur, or if no edge is found.

            :param str left_edge: left start position

            :param str type_input: right ending position

        '''

        self.move_spectrometer_head()
        self.sleep(2)

        cmd = application.optical_channel_define(0, left_edge, right_edge)
        self.wait_for_serial_output(
            OCCONFIG_COMPLETE,
            wrapped_command=cmd,
            test_step=True,
            verbose=verbose,
            timeout=40
        )

        self.strip.write_pot(LED_LOOKUP["LED_0"], lvl)
        time.sleep(2)
        cmd = application.scan_spectrometer_channel(0, 0, SCAN_STEP_SIZE, 1)
        self.wait_for_serial_output(
            XMSG_COMMAND_COMPLETE,
            wrapped_command=cmd,
            test_step=True,
            verbose=verbose,
            timeout=40
        )

        output = self._trigger_edge_detect(verbose)
        self.strip.write_pot(LED_LOOKUP["LED_0"], 0)

        edge_detect_failure = False
        for econ in EDGE_DETECT_ERROR_CONTITIONS:
            if econ in output: edge_detect_failure = True

        if output: edge =  False if edge_detect_failure else (edge_detected in output)

        return edge, output

    def _update_ini_file(self, white_value):
        """
        Updates uut_config.ini file in the UUT with the appropriate white value for edge detection
        Args:
           white_value (int): The appropriate white value suitable for channel edge detection
        Returns:
            None
        """
        try:
            with open(PER_UUT_CONFIG, 'r') as fin:
                with tempfile.NamedTemporaryFile(suffix='.ini', delete=False) as fout:
                    lines = fin.readlines()
                    for line in lines:
                        if WHITE_VALUE_STR in line:
                            fout.write("{} = {}\n".format(WHITE_VALUE_STR, white_value))
                            self.logging.info('The {} file has been updated with white '
                                              'value of {}'.format(PER_UUT_CONFIG, white_value))
                            continue
                        fout.write(line)
            shutil.move(fout.name, PER_UUT_CONFIG)
        except:
            self.logging.warning('Could not update {} with white value'.format(PER_UUT_CONFIG))
        finally:
            if os.path.exists(fout.name):
                os.remove(fout.name)

    def test_edge_detected(self):
        ''' This test verifies that the edge detect functionality

        The Test requires an instrumented device and strip

        The parameters used in this test match the parameters hardcoded in the source code

        The Test requires the instrumented device to be connected to a console via a debug port

        This test could be read as::
            Given the UUT is powered on
            When the instrument calculates the edge detection value
            Then the console displays the value of the center position
            If a channel is properly detected, move the detect head location and check if a
            channel failure occurs
        '''
        self.logging.info('*** Test Start: Edge Detection Test, Edge Detection Expected')

        checked = []

        i = RANGE_START
        step_size = INITIAL_STEP_SIZE

        while i <= RANGE_END:
            if i in checked:
                i += 1
                continue

            checked.append(i)

            msg = '*** Repeat Test Loop Number: {!s} ***'.format(i)
            self.logging.info(msg)

            edge, output = self.detect_edge_loop(i, EDGE_DETECT_LEFT_EDGE, EDGE_DETECT_RIGHT_EDGE)
            self.save_raw_edge_data(DATASET1, EDGE_DETECT_LEFT_EDGE)

            filename = '{}/{}_{!s}'.format(OUTFILE_LOCATION, OUTFILE_ROOT, i)

            if not edge:
                self.logging.info(output)
                i += step_size
            else:
                if i == RANGE_START:
                    assert False, "There appears to be an issue with the strip: Edge found at {}".format(i)

                # This is a test for the out of channel detection
                channel, output = self.detect_edge_loop(i, NO_EDGE_DETECT_LEFT_EDGE, NO_EDGE_DETECT_RIGHT_EDGE)
                self.save_raw_edge_data(DATASET2, NO_EDGE_DETECT_LEFT_EDGE)

                if not channel:
                    self.write_out_csv_file(DATASET2, filename + "_c1_ok.csv")
                    filename += "_edge_channel_ok"
                    self.rerun.append(i)
                else:
                    self.write_out_csv_file(DATASET2, filename + "_c1_nok.csv")
                    filename += '_edge'

                if step_size == INITIAL_STEP_SIZE:
                    step_size = 1
                    i -= 2
                else:
                    i += step_size

            filename += ".csv"
            self.write_out_csv_file(DATASET1, filename)

        # Retest the successes
        self.rerun.sort()
        for lvl in self.rerun:
            filename = '{}/{}_{!s}'.format(OUTFILE_LOCATION, OUTFILE_ROOT, lvl)
            channel, output = self.detect_edge_loop(lvl, NO_EDGE_DETECT_LEFT_EDGE, NO_EDGE_DETECT_RIGHT_EDGE, verbose=False)
            if channel:
                self.logging.warning("Retest at level {} produced a different (failing) result!!".format(lvl))
                self.save_raw_edge_data(DATASET2, NO_EDGE_DETECT_LEFT_EDGE)
                self.write_out_csv_file(DATASET2, filename + "_c2_nok.csv")

        self.logging.info("*** Edge/NoEdge was found successfully at {}".format(self.rerun))

        if eval(os.getenv(UPDATE_INI, 'False').title()):
            self.logging.info('Update of {} file requested'.format(PER_UUT_CONFIG))
            # Update uut_config.ini file with the white value - here we take the second lowest value to be certain
            self._update_ini_file(self.rerun[1])
