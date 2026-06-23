'''
Calibrating the LEDs on the Covid-ultra assay strip to get
a consistent optical signal at all channels.

'''

from __future__ import absolute_import
import os
import re
import csv

from .calibrate_high_sensitivity_leds import CalibrateHighSensitivityLeds, Binary_Chop
from framework.immuno.immuno_constants import OPERATION_AVG_WITH_SUBTRACTION
from framework.test.test import workspace, BaseTestCase


float_regex_group = r"(-?\d+\.?\d*)"
frg = float_regex_group

aver = lambda x: int(sum(x)//float(len(x)))

class TestCalibrateCovidUltraLeds(CalibrateHighSensitivityLeds) :
    
    results_store = None
    
    def config_calibration_params(self) :
        super(TestCalibrateCovidUltraLeds, self).config_calibration_params()
        
        self.CHANNEL_EDGES = [
            (2950, 3150), # Original: 1475-1675
            (2150, 2350), # Original: 3350-3550
            (1275, 1625), # Original: 1150-1500
        ]

        self.OPTICAL_HIGH_SIGNAL_LOW = 9000
        self.OPTICAL_HIGH_SIGNAL_HIGH = 17000

        self.OPTICAL_LOW_SIGNAL_LOW = 2500
        self.OPTICAL_LOW_SIGNAL_HIGH = 8999

        WORKSPACE = os.environ["WORKSPACE"]
        self.FILENAME = os.path.join(WORKSPACE, 'QOS_and_LED_covid_ultra_cal_values.csv')

        self.WHITE_VALUE_STR = 'WHITE_VALUE_COVID_ULTRA_{}'
        self.WHITE_VALUE_LOW_STR = 'WHITE_VALUE_COVID_ULTRA_LOW_{}'

        self.INDEX = [0, 1]
        self.INT_TIME = [50, 1]
        self.EX_TIME = [52000, 3000]

        self.WAVELENGTH_MIN = 500
        self.WAVELENGTH_MAX = 700

        self.WAVELENGTH_BANDS = self.get_wavelength_bands()
        
        self.DRY_SCAN_USED = False
        
        self.QOS_OPERATION = OPERATION_AVG_WITH_SUBTRACTION
    
    
    def __set_calibration_script(self):
        self.calibration_script = ["#Setup Section",
                                   "OCCONFIG 0 1475 1700;",
                                   "OCCONFIG 1 3350 3550;",
                                   "OCCONFIG 2 1150 1500;",

                                   "// LEDs OFF;",
                                   "SPH 0;",
                                   "SSCPARAM 0 50 2000 52000 2 500 700;",
                                   "SPSC 2 1 5 1;",
                                   "SPDG 5 2 1;",
                                   
                                   "SPH;",
                                   "SSCPARAM 0 25 2000 27000 2 500 700;",
                                   "SPSC 0 1 5 1;",
                                   "SPDG 5 0 1;",
                                   "EDGEDETECT 1 560 0 0 100 380;",
                                    
                                   "SPH;",
                                   "SPSC 1 1 5 1;",
                                   "SPDG 5 1 1;",
                                   "EDGEDETECT 1 560 1 1 -650 -50;",
                                   
                                   "#Calibration Section",
                                   "SPH;",
                                   "SSCPARAM 0 10 2000 12000 2 500 700;",
                                   "SPSC 0 1 10 1;",
                                   "SPDG 5 0 1;",
                                   "DELAY 500;",
                                   
                                   "SPH;",
                                   "SPSC 1 1 10 1;",
                                   "SPDG 5 1 1;",
                                   "DELAY 500;",
                                   
                                   "SPH;",
                                   "QOS 2 0 556 564 1 0 0 0 1 60 4;",
                                   "QOS 2 1 655 663 1 0 0 0 1 60 4;",
                                   "QOS 2 2 526 534 1 0 0 0 1 60 4;",
                                   "QOS 0 0 556 564 1 0 0 0 1 5 5;",
                                   "QOS 0 1 655 663 1 0 0 0 1 5 5;",
                                   "QOS 1 0 556 564 1 0 0 0 1 5 5;",
                                   "QOS 1 1 655 663 1 0 0 0 1 5 5;",
                                   
                                   "OPTICAL_SIGNAL_CORRECT 3 3 0 0;",
                                   "OPTICAL_SIGNAL_CORRECT 3 3 1 0;",
                                   "OPTICAL_SIGNAL_CORRECT 3 3 2 0;",
                                   "OPTICAL_SIGNAL_CORRECT 1 3 0 0;",
                                   "OPTICAL_SIGNAL_CORRECT 1 3 1 0;",
                                   "OPTICAL_SIGNAL_CORRECT 2 3 0 0;",
                                   "OPTICAL_SIGNAL_CORRECT 2 3 1 0;",
                                   
                                   "AOS 3 0 0 30;",
                                   "AOS 3 1 1 30;",
                                   
                                   "// LEDs ON;",
                                   "SSCPARAM 0 50 2000 52000 2 500 700;",
                                   "SSCPARAM 1 1 2000 3000 2 500 700;",
                                   "DELAY 500;",
                                   
                                   "SPH;",
                                   "SPSC 0 1 10 2;",
                                   "SPDG 5 0 1;",
                                   "DELAY 500;",
                                   
                                   "SPH;",
                                   "SPSC 1 1 10 2;",
                                   "SPDG 5 1 1;",
                                   "DELAY 500;",
                                   
                                   "SPH;",
                                   "// LEDs OFF;",
                                   "// PLOT QOS True;",
                                   "// CSV True;",
                                   "QOS 0 0 556 564 1 0 0 0 1 5 5;",
                                   "QOS 0 1 655 663 1 0 0 0 1 5 5;",
                                   "QOS 0 2 526 534 1 0 0 0 1 5 5;",
                                   "QOS 1 0 556 564 1 0 0 0 1 5 5;",
                                   "QOS 1 1 655 663 1 0 0 0 1 5 5;",
                                   "QOS 1 2 526 534 1 0 0 0 1 5 5;",
                                   "// PLOT QOS False;",
                                   
                                   "OPTICAL_SIGNAL_CORRECT 1 3 0 0;",
                                   "OPTICAL_SIGNAL_CORRECT 1 3 1 0;",
                                   "OPTICAL_SIGNAL_CORRECT 1 3 2 0;",
                                   "OPTICAL_SIGNAL_CORRECT 2 3 0 0;",
                                   "OPTICAL_SIGNAL_CORRECT 2 3 1 0;",
                                   "OPTICAL_SIGNAL_CORRECT 2 3 2 0;",
                                   
                                   "CHANNEL_SUBTRACTION 0 3 0 0 0 0 0.26 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 0 1 0 0 0 0.74 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 3 0 0 0 0 1 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 0 2 0 0 0 1 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 3 0 1 0 1 0.26 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 1 1 1 0 1 0.74 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 3 0 1 0 1 1 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 1 2 1 0 1 1 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 3 0 2 0 2 0.26 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 2 1 2 0 2 0.74 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 3 0 2 0 2 1 1 0 0;",
                                   "CHANNEL_SUBTRACTION 0 2 2 2 0 2 1 1 0 0;",
                                   
                                   "// PLOT CHAN_SUBTRACT True;",
                                   "// ASSAY_RESULT True;",
                                   "CHANNEL_SUBTRACTION 0 0 0 2 0 0 0.5 1 0 10000;",
                                   "CHANNEL_SUBTRACTION 0 1 0 3 0 1 0 1 0 500;",
                                   "CHANNEL_SUBTRACTION 0 2 0 2 0 2 0 1 0 10000;",
                                   "// PLOT CHAN_SUBTRACT False;",
                                   
                                   "CHANNEL_SUBTRACTION 2 0 0 3 0 3 0 1 0 0;",
                                   "// CSV False;",
                                  ]
    
    
    def __set_handlers(self):
        self.handlers = {"OPTICAL_SIGNAL_CORRECT":{"action":self.optical_signal_correct,
                                                   "extract":self.extract_optical_signal_correct_values,
                                                   "plot":None, "csv":None},
                         
                         "CHANNEL_SUBTRACTION":{"action":self.channel_subtraction,
                                                "extract":self.extract_channel_subtraction_values,
                                                "plot":None, "csv":True},
                         
                         "EDGEDETECT":{"action":self.spectrometer_edge_detect,
                                       "extract":None, "plot":None, "csv":None},
                         
                         "OCCONFIG":{"action":self.optical_channel_define,
                                     "extract":None, "plot":None, "csv":None},
                         
                         "SSCPARAM":{"action":self.spectrometer_scan_measurement_parameters,
                                     "extract":None, "plot":None, "csv":None},
                         
                         "DELAY":{"action":self.delay,
                                  "extract":None, "plot":None, "csv":None},
                         
                         "SPSC":{"action":self.scan_spectrometer_channel,
                                 "extract":None, "plot":None, "csv":None},
                         
                         "SPDG":{"action":self.spdg_data_if.scan,
                                 "extract":None, "plot":None, "csv":None},
                         
                         "SPH":{"action":self.move_spectrometer_head,
                                "extract":None, "plot":None, "csv":None},
                         
                         "AOS":{"action":self.calculate_average_of_signal,
                                "extract":None, "plot":None, "csv":None},
                         
                         "QOS":{"action":self.quantify_optical_signal,
                                "extract":self.return_qos_calculations_params,
                                "plot":None, "csv":True},
                         
                         "//":{"action":self.user_action,
                               "extract":None, "plot":None, "csv":None},
                         }


    def ex_init(self) :
        self.config_calibration_params()
        
        self.led_start = int(os.getenv("LED_START",     25))
        self.led_end   = int(os.getenv("LED_END",       201))
        
        self.activation_leds = self.get_activation_leds()
        self.prescan_lvl = None
        self.test_point = None
        self.assay_result = None
        
        self.qos_plot = False
        self.channel_subtraction_plot = False
        self.capture_csv = False
        self.capture_result = False
        
        self.calibration_script = None
        self.handlers = None
        
        self.cal_index = None
        
        self.__set_calibration_script()
        self.__set_handlers()
    
    
    def setup(self):
        self.ex_init()
        super(TestCalibrateCovidUltraLeds, self).setup()
        BaseTestCase.serial_verbose_default=False
        
        self.csv_data = []
        self.csv_data.append(["test_point",
                              "0Ye", "0Re", "0Gr", "1Ye", "1Re", "1Gr",
                              "-.26(0Ye)", "-.26(0Ye)-.74(1Ye)", "Combined Ye", "Delta Ye",
                              "-.26(0Re)", "-.26(0Re)-.74(1Re)", "Combined Re", "Delta Re",
                              "-.26(0Gr)", "-.26(0Gr)-.74(1Gr)", "Combined Gr", "Delta Gr",
                              "Yellow", "Red", "Green", "2Ye"])
        self.csv_line = []
    
    
    def teardown(self):
        self.report_results()
        BaseTestCase.serial_verbose_default=True
    
    
    def set_all_leds(self, lvl):
        if lvl is None:
            lvl = 125
        
        for led in self.activation_leds:
            self._set_led_level(led, lvl)
        
        self.sleep(0.5)
    
    def user_action(self, cmd, *params):
        supported_cmds = ("ASSAY_RESULT", "CSV", "LEDs", "PLOT")
        assert cmd in supported_cmds, "user_action:: cmd {} is not supported".format(cmd)
        
        def set_flag(idx, *params):
            try:
                flag = params[idx].upper() == "TRUE"
            except:
                flag = False
            
            return flag
        
        if (cmd == "LEDs"):
            if params[0].upper() == "ON":
                self.set_all_leds(self.test_point)
            else:
                self._reset_all_leds()
        
        elif (cmd == "PLOT"):
            if params[0].upper() == "QOS":
                self.qos_plot = set_flag(1, *params)
            elif params[0].upper() == "CHAN_SUBTRACT":
                self.channel_subtraction_plot = set_flag(1, *params)
        
        elif (cmd == "ASSAY_RESULT"):
            self.capture_result = set_flag(0, *params)
        
        elif (cmd == "CSV"):
            self.capture_csv = set_flag(0, *params)
            if (self.capture_csv and len(self.csv_line) == 0):
                self.csv_line.append(self.test_point)
    
    
    def report_results(self):
        # Export the csv data collected
        csv_filename = os.path.join(workspace, "covid_ultra_caldata.csv")
        with open(csv_filename, "wb") as csvf:
            data_writer = csv.writer(csvf, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
            for csv_line in self.csv_data:
                data_writer.writerow(csv_line)
    
    
    def extract_result_data(self, cmd_output, hook, regex, groups):
        output_lines = cmd_output.replace("\r", "").split("\n")
        retVal = [None for x in groups]
        
        for line in output_lines:
            if hook in line:
                m = re.search(regex, line)
                if m:
                    retVal = [float(m.group(x)) for x in groups]
                    break
                else:
                    self.logging.warning("extract_result_data:: found hook '{}' in line '{}', but regex failed".format(hook,
                                                                                                                    line))
                    break
        
        return retVal
    
    
    def extract_channel_subtraction_values(self, cmd_output):
        chan_subtraction_params = ", ".join([r"Minuend\[\d\]\[\d\] = " + frg,
                                             r"Subtrahend\[\d\]\[\d\] = " + frg,
                                             r"Ratio = " + frg,
                                             r"Result\[\d\]\[\d\] = " + frg])
        
        return self.extract_result_data(cmd_output, "Subtrahend",
                                        chan_subtraction_params,
                                        list(range(1,5)))
    
    
    def extract_optical_signal_correct_values(self, cmd_output):
        optical_signal_correction_params = ", ".join(["Previous " + frg,
                                                      "Correction " + frg,
                                                      "Offset " + frg,
                                                      "Updated " + frg])
        
        return self.extract_result_data(cmd_output, "Correction",
                                        optical_signal_correction_params,
                                        list(range(1,5)))
    
    
    def cmd_handler(self, line):
        cmd_extract = None
        
        if not line.startswith("#"):
            cmd_line = line.split(";")[0].strip()
            params = tuple(cmd_line.split()[1:])
            cmd = cmd_line.split()[0]
            
            if cmd == "//":
                self.user_action(*params)
            
            elif cmd in self.handlers:
                self.logging.info("Calling handler for {} with params {}".format(cmd, params))
                serial_out = self.handlers[cmd]["action"](*params)
                
                if self.handlers[cmd]["extract"] is not None:
                    cmd_extract = {"cmd":cmd_line, "res":None}
                    self.logging.info("Calling extracter for {} with serial data".format(cmd))
                    cmd_extract["res"] = self.handlers[cmd]["extract"](serial_out)
                    
                    if self.capture_result:
                        self.assay_result = cmd_extract["res"][-1]
                        self.capture_result = False
                    
                    # Can only plot if there is data to plot
                    if self.handlers[cmd]["plot"] is not None:
                        self.logging.info("Calling plotter for {} with result and params".format(cmd))
                        self.handlers[cmd]["plot"](cmd_extract["res"], *params)
                    
                    # Can only add to csv data if there is data to store
                    if self.handlers[cmd]["csv"]:
                        if self.capture_csv:
                            self.logging.info("Storing result for {} {} in csv data".format(cmd, params))
                            self.csv_line.append(cmd_extract["res"][-1])
        
        return cmd_extract
    
    
    def calibration_section(self):
        script_results = []
        self.csv_line = []
        self.assay_result = None
        self.logging.info("*** Step(s) : Performing Calibration @ LED Level {}".format(self.test_point))
        for line in self.calibration_script[self.cal_index:]:
            cmd_res = self.cmd_handler(line)
            if cmd_res is not None:
                script_results.append(cmd_res)
        
        self.csv_data.append(self.csv_line)
        
        self.logging.info("*** Result(s) : Calibration @ LED Level {} produced the following:".format(self.test_point))
        for cmd_res in script_results:
            self.logging.info("------- Cmd: {} gave results: {}".format(cmd_res["cmd"], cmd_res["res"]))
    
    
    def test_calibrate_covid_ultra_leds_avg(self):
        ''' 
            This test calibrates the on strip LEDs for a CoVid Ultra Assay test
            to get a consistent optical signal at all channels.
        '''
                
        self.logging.info(
            '*** Test Start: Calibrating on strip LEDs for Covid Ultra - using AVG_with_SUBTRACTION')
        
        self.logging.info("*** Perform any setup required")
        
        idx = 0
        
        for idx, line in enumerate(self.calibration_script):
            if line == "#Calibration Section":
                # Setup Section finished
                idx += 1
                break
            
            cmd_res = self.cmd_handler(line)
            if cmd_res is not None:
                self.logging.info("------- Setup step: {} gave results: {}".format(cmd_res["cmd"], cmd_res["res"]))
        
        self.cal_index = idx
        
        # Since the 5min Covid Results start as high as they go, and decrease and the LEDs are activated
        # The HIGH value should not be set higher than the Assay Result at LED Value 0
        self.test_point = 0
        self.calibration_section()
        self.OPTICAL_HIGH_SIGNAL_HIGH = int(self.assay_result)
        
        test_sets = ((self.OPTICAL_HIGH_SIGNAL_LOW, self.OPTICAL_HIGH_SIGNAL_HIGH),
                     (self.OPTICAL_LOW_SIGNAL_LOW,  self.OPTICAL_LOW_SIGNAL_HIGH))
        
        chan_cal_values = [[0]*4, [0]*4]
        
        for idx, (limit_low, limit_high) in enumerate(test_sets):
            self._get_the_ideal_target_range(limit_low, limit_high)
            
            bc = Binary_Chop()
            best_yet = None
            search_finished = False
            
            for self.test_point in bc.values_via_bisection(self.led_start, self.led_end):
                self.calibration_section()
                
                search_finished, best_yet = self.check_qos_result(self.test_point, self.assay_result,
                                                                  limit_low, limit_high, best_yet)
                
                if not search_finished:
                    if self.assay_result < self.centre_point:
                        bc.too_high = True
                    else:
                        bc.too_low = True
            
            err_msg = "Covid Ultra {} failed to provide any result".format("High" if idx==0 else "Low")
            assert best_yet["led_level"] is not None, err_msg
            
            # Set the LED Levels for each of the channels required
            for led in self.activation_leds:
                chan_cal_values[idx][3 - led] = best_yet["led_level"]
        
        self.logging.info("*** Writing the following values for Positive Covid Result: {}".format(chan_cal_values[0]))
        self.logging.info("*** Writing the following values for Negative Covid Result: {}".format(chan_cal_values[1]))
        
        self._update_ini_file(*chan_cal_values)

