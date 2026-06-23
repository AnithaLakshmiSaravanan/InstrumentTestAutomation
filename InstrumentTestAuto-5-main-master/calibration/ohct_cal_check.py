"""
Created on 22nd Sept 2021

@author: NDH

OHCT Data Check
"""
from __future__ import absolute_import
import re
import time

from framework.GPIO.servo_driver import ServoDriver
from framework.GPIO.gpio_constants import OHCT_CALIBRATION_OFFSET, OHCT_POSITIONS, CI_MAIN_BOARD_PRESENT
from framework.inr.base_test_inr import BaseTestInr
from framework.assay_general.constants import XMSG_COMMAND_COMPLETE
from framework.decorators.gpio_decorators import ci_main_board_present
from .ini_file_interface import ini_file_updater


RANGE_WINDOW = 150
NO_FILTER_VALUE = 0.62
NO_FILTER_RANGE = 0.01
NO_CHANGE_RANGE = 0.002
APPROX_FILTER_WIDTH = 19

LED_DATA_PATTERN = r"photodiodeVolts += (\d\.\d+)V"
SECOND_LED_PATTERN = r"CURRENT\s+([345])\s.*VOLTS\s+(\d.\d+)\s+V"
HCT_DATA_PATTERN = r"HCT Value\s+\|\s+=\s+(-?\d+\.\d+)\s%.*"

XMSG_COMMAND_INDICATOR = "XMSG_COMMAND_"
OHCT_POSITION_STR = 'OHCT_POSITIONS'
UPDATE_INI = 'UPDATE_INI'
RANGE_START = OHCT_POSITIONS[0] + OHCT_CALIBRATION_OFFSET


class TestOhctFilter(BaseTestInr):

    ci_board_present = CI_MAIN_BOARD_PRESENT
    ohct_measurements = []
    ini_file_updater = ini_file_updater()
    ini_file_updater.setup()
    payloads = []
    ohct_filter_points = []
    servo_driver = ServoDriver()

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, **kwargs):
        cls.heater_pre_check = False
        super(TestOhctFilter, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, **kwargs)

    def setup(self):
        self.ini_file_updater.uut_config_read()
        self.ci_board_present = self.ini_file_updater.cfg_field_read("CONFIG_VERSION", "CI_MAIN_BOARD", True)


    @classmethod
    def teardown_class(cls, **kwargs):
        cls.heater_post_check = False
        super(TestOhctFilter, cls).teardown_class(format_sd=False)
        
        ohct_types = ["NO_FILTER", "   PLASMA",  "    BLOOD",  "  INVALID"]
        
        msg = "\n\tAt {} position the HCT value measured was {}%\n"
        for idx in range(4):
            cls.logging.info(msg.format(ohct_types[idx], cls.ohct_measurements[idx][-1]))
        
        cls.logging.info(" ***** teardown_class Complete ***** ")
        

    @ci_main_board_present
    def set_head_ohct(self, pt=0, retry=True):
        """
        Move the optics head to the position `pt` for Optical HCT measurement.
        Args:
            pt (int): The desired position (default 0)
            retry (bool): attempt retry if fails
        """
        ser_out = self.wait_for_serial_output(
                            XMSG_COMMAND_COMPLETE,
                            timeout=45,
                            test_step=not retry,
                            error_condition="TYPE:OHCTMOV, STATUS:ERROR_OBJECT_NOT_READY",
                            wrapped_command="INS OHCTMOV {}".format(pt))
        
        time.sleep(3)
        
        if not ser_out:
            self.set_head_ohct(pt, False)

    
    def _turn_off_spectrometer_led(self):
        self.wait_for_serial_output(
            "RSP:{TYPE:spled, STATUS:OK_STATUS",
            wrapped_command="ins spled 0"
        )


    def read_ohct_values(self, pt=0, offset=0):
        """
        Perform OHCT photodiode measurement for Optical HCT measurement
        Args:
             pt (int): position
             offset(int): offset
        Returns:
            float - The read led voltage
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


    def read_ohctcalc_values(self):
        """
        Perform OHCT photodiode measurement for Optical HCT measurement
        Returns:
            float - The read led voltage
        """
        output = self.wait_for_serial_output(
                            "LOG: MEAS_STATE_IDLE",
                            timeout=10, verbose=False,
                            wrapped_command="INS OHCTCALC")
        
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
    
    
    @staticmethod
    def _extract_photodiode_volts(log_output):
        lines = str(log_output).split("\n")
        led_volts = None
        
        for line in lines:
            m = re.search(LED_DATA_PATTERN, line)
            if m:
                led_volts = m.group(1)
                break
        
        return led_volts
    
    
    @staticmethod
    def _extract_hct_values(log_output):
        lines = str(log_output).split("\n")
        hct_percent = "0.000"
        dark_val = cyan_val = ired_val = None
        
        for line in lines:
            m = re.search(HCT_DATA_PATTERN, line)
            if m:
                hct_percent = m.group(1)
                continue
            
            m = re.search(SECOND_LED_PATTERN, line)
            if m:
                meas_idx = int(m.group(1))
                if meas_idx == 3:
                    dark_val = m.group(2)
                elif meas_idx == 4:
                    cyan_val = m.group(2)
                elif meas_idx == 5:
                    ired_val = m.group(2)
        
        return dark_val, cyan_val, ired_val, hct_percent


    @ci_main_board_present
    def get_ohct_value_at_pos(self, pos, offset=3):
        self.servo_driver.set_filter_to_absolute_position(pos)
        led_values = [str(pos)]
        
        dark_value = self._extract_photodiode_volts(self.read_ohct_values(0, offset))
        cyan_value = self._extract_photodiode_volts(self.read_ohct_values(1, offset))
        ired_value = self._extract_photodiode_volts(self.read_ohct_values(2, offset))
        
        assert None not in (dark_value, cyan_value, ired_value), "Missing Photodiode measurement"
        
        if offset == 3:
            (dark_value, cyan_value,
             ired_value, hct_percent) = self._extract_hct_values(self.read_ohctcalc_values())
        else:
            hct_percent = "0.000"
        
        self.logging.info("Cyan: {} V,  IRed: {} V,  HCT: {}%\n".format(cyan_value, ired_value, hct_percent))
        
        led_values.extend([dark_value, cyan_value, ired_value, hct_percent])
        return led_values
    
    
    def test_ohct_filter(self):
        """
        This test calibrates the OHCT filter, and produces an output csv, which can be used to
        identify the positions for the differing filters. This also updates the uut_config.ini
        file denoted by `PER_UUT_CONFIG`.
        Returns:
            None
        """
        self.logging.info('*** Test Start: OHCT Calibration Test')
        
        time.sleep(10)
        self.set_head_ohct()
        time.sleep(1)
        
        self.__class__.ohct_measurements = []

        for idx in range(4):
            offset = 0 if idx == 0 else 3
            pos = OHCT_POSITIONS[idx] + OHCT_CALIBRATION_OFFSET
            self.__class__.ohct_measurements.append(self.get_ohct_value_at_pos(pos, offset=offset))
            self.sleep(1)

        self.set_head_home()
