"""
Created/Updated on 29th June 2022

@author: NDH

Calibration of the OHCT Filter arm to determine the location of the positions:
    - NO Filter
    - Plasma Equivalent
    - Blood Equivalent
    - Invalid Sample

The Cyan Photodiode measurement for OHCT is used as an analogue of a full HCT% measurement.

The algorithm:
    - starts by determining a scan range
    
    - then determines the No filter position by bringing the filter into the middle of the chosen
      range, and pushing it out until a stable NO_FILTER value is read from the photodiode
    
    - then uses the No Filter position as the start value and scans the full range of values
    
    - where there is enough data calculate:
       - a 5 point simple moving average of the cyan value
       - the absolute difference between the moving average and the measured value
       - if the difference is less than MACD_TOLERANCE then we are within filter position (filtered)
    
    - uses the filtered values to determine the ideal point (there is a 5 pt lag due to the
      moving average so that is taken into account)
    
    - uses the plotting facility to produce a plot of the cyan and filtered values relative to the arm position
    
    - a csv file with the measuired and caluclated data is written
    
    - if fewer or more than 4 filter points are found an assertion is raised and the process terminated
    
    - otherwise if UPDATE_INI is not False the uut_config is updated with the calculated values
"""

from __future__ import absolute_import
import os
import re
import time

from framework.GPIO.servo_driver import ServoDriver
from framework.GPIO.gpio_constants import OHCT_CALIBRATION_OFFSET, OHCT_POSITIONS, CI_MAIN_BOARD_PRESENT
from framework.config.config import PER_UUT_CONFIG
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.constants import XMSG_COMMAND_COMPLETE
from framework.decorators.gpio_decorators import ci_main_board_present
from framework.util.plotting import produce_multiline_plot
from .ini_file_interface import ini_file_updater


RANGE_WINDOW = 150
NO_FILTER_VALUE = 0.62
NO_FILTER_RANGE = 0.01
NO_CHANGE_RANGE = 0.002
APPROX_FILTER_WIDTH = 19

LED_DATA_PATTERN = r"photodiodeVolts += (\d\.\d+)V"

OHCT_POSITION_STR = 'OHCT_POSITIONS'
UPDATE_INI = 'UPDATE_INI'
RANGE_START = OHCT_POSITIONS[0] + OHCT_CALIBRATION_OFFSET

CYAN_MEASUREMENT = 1

MACD_TOLERANCE = 0.01

class TestOhctFilter(ini_file_updater, BaseTestInr):

    ci_board_present = CI_MAIN_BOARD_PRESENT
    
    def setup(self):
        self.logging.debug("TestOhctFilter.setup()")
        BaseTestInr.setup(self)
        ini_file_updater.setup(self)
        self.payloads = []
        self.ohct_filter_points = []
        self.servo_driver = ServoDriver()
        self.uut_config_read()
        
        self.ci_board_present = self.cfg_field_read("CONFIG_VERSION", "CI_MAIN_BOARD", True)
        self.workspace = os.getenv("WORKSPACE", "/tmp")
        self.csv_filename = os.path.join(self.workspace, 'ohct_outfile.csv')
        self.plot_filename = os.path.join(self.workspace, 'cyan_plot.png')
    
    
    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False):
        super(TestOhctFilter, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard)

    @ci_main_board_present
    def set_head_ohct(self, pt=0, retry=True):
        """
        Move the optics head to the position `pt` for Optical HCT measurement.
        Args:
            pt (int): The desired position (default 0)
        """
        serOut = self.wait_for_serial_output(
                            XMSG_COMMAND_COMPLETE,
                            timeout=45,
                            test_step=not retry,
                            error_condition="TYPE:OHCTMOV, STATUS:ERROR_OBJECT_NOT_READY",
                            wrapped_command="INS OHCTMOV {}".format(pt))
        
        time.sleep(3)
        
        if not serOut:
            self.set_head_ohct(pt, False)

    
    def _turn_off_spectrometer_led(self):
        self.wait_for_serial_output(
            "RSP:{TYPE:spled, STATUS:OK_STATUS",
            wrapped_command="ins spled 0"
        )


    def read_ohct_values(self, pt=0, offset=0):
        """
        Performs OHCT measurement the for Optical HCT calculation
        
        Args:
            pt = 0 (Dark), 1 (Cyan) or 2 (Infrared)
            offest = 0 (No Sample) or 3 (Sample)
        
        Returns:
            Serial output from the command
        """
        self._turn_off_spectrometer_led()
        self.sleep(0.1)
        
        self.wait_for_serial_output("NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:Spectro Motor}",
                                    timeout=10, verbose=False,
                                    wrapped_command="INS OHCTMOV {}".format(pt))
        
        output = self.wait_for_serial_output(
                            XMSG_COMMAND_COMPLETE,
                            timeout=10, verbose=False,
                            wrapped_command="INS OHCT {} 200 {}".format(pt, pt+offset))
        return output

    def set_head_home(self):
        """
        Home the Spectrometer Head
        Returns:
            None
        """
        self.wait_for_serial_output(
                            XMSG_COMMAND_COMPLETE,
                            timeout=45, verbose=False,
                            wrapped_command="INS SPH")


    def _append_ohct_filter_points(self, range_start, range_end):
        """
        Appends ohct_filter_points list.
        Args:
         range_start (int): The start of the filter range
         range_end (int): The end of the filter range
         
        Returns:
            None
        """
        create_filter_log = "Creating Filter Point::  Start: {} End: {} Pt: {}"
        range_len = range_end - (range_start + 4)  # Account for the 5pt moving average
        
        if range_len > 0:
            filter_point = (range_len // 2) + range_start
            self.logging.info(create_filter_log.format(range_start, range_end, filter_point))
            if OHCT_CALIBRATION_OFFSET > 0:
                filter_point -= OHCT_CALIBRATION_OFFSET
            self.ohct_filter_points.append(filter_point)
    
    
    def _extract_photodiode_volts(self, log_output):
        lines = str(log_output).split("\n")
        led_volts = None
        
        for line in lines:
            m = re.search(LED_DATA_PATTERN, line)
            if m:
                led_volts = m.group(1)
                break
        
        return led_volts


    @ci_main_board_present
    def get_ohct_value_ranges(self, start, end):
        """
        Get OHCT value ranges for a window and stores them in self.payloads
        Args:
            start (int): Start of the window
            end (int): End of the window
        Returns:
            None
        """
        self.set_head_ohct(1)
        cyan_values = []
        self.payloads = []

        for idx, pos in enumerate(range(start, end+1)):
            self.logging.info(" ***    Try Filter Position:  {}   *** ".format(pos))
            # Set the Filter Position
            self.servo_driver.set_filter_to_absolute_position(pos)
            led_values = [str(pos)]
            
            cyan_value = self._extract_photodiode_volts(self.read_ohct_values(CYAN_MEASUREMENT))
            self.logging.info("Cyan Value: {} V".format(cyan_value))
            
            cyan_float = float(cyan_value)
            float_vals = [cyan_float]
            
            # if there's 5 or more points of data
            if idx > 3:
                # calculate 5pt SMA of Cyan Value
                vl = [x[0] for x in cyan_values[idx-4:idx]]
                vl.append(cyan_float)
                
                cyan_sma = sum(vl)/float(len(vl))
                macd = abs(cyan_float - cyan_sma)
                macd_filtered = True if macd < MACD_TOLERANCE else False
                float_vals.extend([cyan_sma, macd, macd_filtered])
            else:
                float_vals.extend([None]*3)
            
            cyan_values.append(float_vals)
            
            for x in float_vals:
                if x is not None:
                    led_values.append("{:f}".format(x))
                else:
                    led_values.append("")
            
            self.payloads.append(led_values)
        
        f_start = 0 # skip the first filter position it was already calculated
        
        for idx, cvl in enumerate(cyan_values[4:]):
            if f_start is None:
                if cvl[3] is True:
                    f_start = start + idx + 4
            
            else:
                if cvl[3] is False:
                    if f_start > start:
                        self._append_ohct_filter_points(f_start, start + idx + 3)
                    f_start = None
        
        if f_start is not None:
            self._append_ohct_filter_points(f_start, start + len(cyan_values)-1)
        
        data_sets = []
        data_sets.append([x[0] for x in cyan_values]) # Cyan
        data_sets.append([x[3] for x in cyan_values]) # Filtered
        labels=list(range(start, end+1, 3))
        label_positions=[i*3 for i, _ in enumerate(labels)]
        
        produce_multiline_plot(data_sets, ["Cyan Values", "Boundaries"],
                               self.plot_filename,
                               title="OHCT Cyan",
                               labels=labels,
                               label_positions=label_positions)


    @ci_main_board_present
    def get_ohct_no_filter_point(self):
        """
        Returns the point where `No filter` is present. Here we start from the end
        of the range window with the middle point set as `RANGE_START` and the ends
        +/- half the `RANGE_WINDOW` width. We check the flat part of the graph
        and once we see a drop we decide that being the start of the falling edge.
        The No filter point is then calculated as the point half the filter width smaller than
        the start of the falling edge.

        Returns:
            (int) mid point of the no filter range
        """
        self.set_head_ohct(1)
        start = RANGE_START + RANGE_WINDOW//2
        end = RANGE_START - RANGE_WINDOW//2
        prev_value = -1.0

        for pos in range(start, end, -1):
            # Set the Filter Position
            self.servo_driver.set_filter_to_absolute_position(pos)
            self.logging.info(" ***    Try No Filter Position:  {}    *** ".format(pos))

            for line in str(self.read_ohct_values(CYAN_MEASUREMENT)).split('\n'):
                m = re.search(LED_DATA_PATTERN, line)
                if m:
                    led_volts = float(m.group(1))
                    self.logging.info(" Volts: {}\n".format(led_volts))

            if prev_value == -1.0:
                prev_value = led_volts
            else:
                diff = abs(prev_value - led_volts)
                prev_value = led_volts

                if diff < NO_CHANGE_RANGE and led_volts > NO_FILTER_VALUE:
                    ohct_no_filter_point = pos - APPROX_FILTER_WIDTH//2
                    self.logging.info("Adding No Filter::  {}".format(ohct_no_filter_point))
                    self.ohct_filter_points.append(ohct_no_filter_point - OHCT_CALIBRATION_OFFSET)
                    return ohct_no_filter_point

        self.logging.info("Adding Default No Filter::  {}".format(RANGE_START))
        self.ohct_filter_points.append(RANGE_START - OHCT_CALIBRATION_OFFSET)
        return RANGE_START


    def write_out_csv_file(self, file_name):
        """
        Writes a CSV file with the information from self.payloads
        Args:
            file_name (str): The filename to write the voltage values
        Returns:
            None
        """
        header = ['Position', 'Cyan', '5pt Ave', 'Diff', 'Filtered']
        with open(file_name, 'w') as outfile:
            outfile.write(','.join(header))
            outfile.write('\r\n')
            for item in self.payloads:
                outfile.write(','.join(item))
                outfile.write('\r\n')


    @ci_main_board_present
    def _update_ini_file(self, ohct_filter_points):
        """
        Updates uut_config.ini file in the UUT with the ohct filter points
        Args:
           ohct_filter_points (list): list of point
        Returns:
            None
        """
        self.cfg_field_update("GPIO_CONSTANTS", "OHCT_CALIBRATION_OFFSET", "{}".format(OHCT_CALIBRATION_OFFSET))
        self.cfg_field_update("GPIO_CONSTANTS", OHCT_POSITION_STR, "{}".format(ohct_filter_points))
        
        self.logging.info('The {} file has been updated with ohct points of {}'.format(PER_UUT_CONFIG,
                                                                                       ohct_filter_points))
        
        self.uut_config_write()
    
    def test_ohct_filter(self):
        """
        This test calibrates the OHCT filter, and produces an output csv, which can be used to
        identify the positions for the differing filters. This also updates the uut_config.ini
        file denoted by `PER_UUT_CONFIG`.
        Returns:
            None
        """
        self.logging.info('*** Test Start: OHCT Detection Test')
        
        time.sleep(10)          # arbitrary wait to ensure Motor is ready to accept commands
        self.set_head_ohct()
        time.sleep(1)

        start = self.get_ohct_no_filter_point()
        self.get_ohct_value_ranges(start, start + RANGE_WINDOW)
        self.set_head_home()

        self.logging.info(
            " ****   With a Calibration offset of  : {}   **** ".format(OHCT_CALIBRATION_OFFSET))
        self.logging.info(
            " ****   Filter OHCT values found were : {}   **** ".format(self.ohct_filter_points))
        
        self.write_out_csv_file(self.csv_filename)
        
        assert len(self.ohct_filter_points) == 4, "An Invalid number of filter points were reported. Calibration Failed"

        if os.getenv(UPDATE_INI, 'true').lower() == "true":
            self.logging.info('Update of {} file requested'.format(PER_UUT_CONFIG))
            self._update_ini_file(self.ohct_filter_points)
