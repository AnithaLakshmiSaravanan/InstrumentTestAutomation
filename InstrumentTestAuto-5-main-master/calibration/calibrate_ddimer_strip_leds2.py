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

class TestCalibrateQOSDdimer(CalibrateImmunoLeds):
    
    def config_calibration_params(self):
        super(TestCalibrateQOSDdimer, self).config_calibration_params()
        
        self.CHANNEL_EDGES = [
                             (700, 1700),
                             (1700, 2700),
                             (2500, 3500),
                             (3400, 4100),
                            ]
        
        
        self.OPTICAL_HIGH_SIGNAL_LOW = 8000
        self.OPTICAL_HIGH_SIGNAL_HIGH = 13000
        
        self.OPTICAL_LOW_SIGNAL_LOW = 500
        self.OPTICAL_LOW_SIGNAL_HIGH = 6000
        
        WORKSPACE = os.environ["WORKSPACE"]
        self.FILENAME = os.path.join(WORKSPACE, 'QOS_and_LED_ddimer_cal_values.csv')
        
        self.INDEX = [0]
        self.INT_TIME = [5]
        self.EX_TIME = [7000]
        
        self.WAVELENGTH_MIN = 500
        self.WAVELENGTH_MAX = 550
        
        self.NUM_OF_SPECTRA_PER_POS = 1
        
        self.START_OF_BAND = 525
        self.END_OF_BAND = 540
    
    
