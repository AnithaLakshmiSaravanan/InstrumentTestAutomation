'''
Calibrating the LEDs on the D-Dimer assay strip to get
a consistent optical signal at all channels.

Created on 19th November 2019
Updated on 12th January  2021

@author: TP / NH

Check API implementation

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00141 D-dimer Assay Proc Spec

'''

from __future__ import absolute_import
import os
from .calibrate_immuno_leds import CalibrateImmunoLeds

class TestCalibrateCovidLeds(CalibrateImmunoLeds):
    
    def config_calibration_params(self):
        super(TestCalibrateCovidLeds, self).config_calibration_params()
        
        self.CHANNEL_EDGES = [
                             (1200, 1900),
                             (1900, 2700),
                             (2700, 3500),
                             (3500, 4100),
                            ]
        
        self.OPTICAL_HIGH_SIGNAL_LOW = 10000
        self.OPTICAL_HIGH_SIGNAL_HIGH = 80000
        
        self.OPTICAL_LOW_SIGNAL_LOW = 0
        self.OPTICAL_LOW_SIGNAL_HIGH = 750
        
        WORKSPACE = os.environ["WORKSPACE"]
        self.FILENAME = os.path.join(WORKSPACE, 'QOS_and_LED_covid_cal_values.csv')
        
        self.WHITE_VALUE_STR = 'WHITE_VALUE_COVID_{}'
        self.WHITE_VALUE_LOW_STR = 'WHITE_VALUE_COVID_LOW_{}'
        
        self.INDEX = [0, 1, 2]
        self.INT_TIME = [50, 25, 5]
        self.EX_TIME = [52000, 27000, 7000]
        
        self.WAVELENGTH_MIN = 520
        self.WAVELENGTH_MAX = 570
        
        self.NUM_OF_SPECTRA_PER_POS = 3
        
        self.START_OF_BAND = 557
        self.END_OF_BAND = 563
    
    
