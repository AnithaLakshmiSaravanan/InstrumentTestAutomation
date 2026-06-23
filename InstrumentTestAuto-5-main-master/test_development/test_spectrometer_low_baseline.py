"""
Created on 12 Mar 2019

@author: Dan Hagon
"""

from __future__ import absolute_import
from framework.application.application import perform_temporal_spectrometer_scan  # @UnusedImport
from framework.inr.base_test_inr import BaseTestInr


# run 50 loops for approximately 1 hour
NUM_LOOPS = 50

class TestSpectrometerLowBaseline(BaseTestInr):
    """
    We have seen a known intermittent fault on the CI, where the spectrometer reads with a low baseline value. This has
    not impacted the INR processing since it uses relative signal processing, however it will be an issue with the assay
    under development and requires further investigation.
    """
    
    
    def delay_uut(self, millisec):
        _ = self.wait_for_serial_output(
            'NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:dxWaitObject}',
            timeout=(millisec + 2000)/1000,
            wrapped_command='INS DELAY {}'.format(millisec))
    
    
    def extract_raw_pixel_data(self, raw_data_from_ssc):
        pixData = []
        
        raw_data_from_ssc = str(raw_data_from_ssc)
        split_payload = raw_data_from_ssc.split('\n')
        
        for _, output in enumerate(split_payload):
            output = output.replace('>>>', '')
            if 'pixelData' in output:
                output = output[output.find(
                    'pixelData'):-5].replace('pixelData=', '')
                output = output.split(' ')
                pixData.append(output)
        
        return pixData
    
    
    def write_out_csv_file(self, file_name, pixData):
        if len(pixData) == 0:
            return
        
        # create the header row
        pixRow1 = pixData[0]
        header = ['scan time (s)',]
        for idx, _ in enumerate(pixRow1):
            header.append('{}'.format(idx+1)) 
        
        with open(file_name, 'w+') as outfile:
            outfile.write(','.join(header))
            outfile.write('\r\n')
            for idx, item in enumerate(pixData):
                outfile.write('{:.1f},'.format(idx/10.0))
                outfile.write(','.join(item))
                outfile.write('\r\n')
    
    
    def run_spectrometer_low_baseline(self):
        """
        VMON
        CURR
        SPTM 600 100 0 50 500 635 0 2000 50000 0
        DELAY 10000
        VMON
        CURR
        DELAY 10000
        VMON
        CURR
        DELAY 10000
        VMON
        CURR
        DELAY 10000
        VMON
        CURR
        DELAY 10000
        VMON
        CURR
        DELAY 10000
        VMON
        CURR
        DELAY 5000
        SPDG 4 0 0
        """
        
        _ = self.wait_for_serial_output(
            'RSP:{TYPE:VMON, ',
            wrapped_command='INS VMON')
        
        _ = self.wait_for_serial_output(
            'RSP:{TYPE:CURR, ',
            wrapped_command='INS CURR')
        
        self.sleep(1)
        
        # SPTM 600 100 0 50 500 635 0 2000 50000 0
        # perform_temporal_spectrometer_scan()
        _ = self.wait_for_serial_output(
            'RSP:{TYPE:SPTM, ',
            timeout=30,
            wrapped_command='INS SPTM 600 100 0 50 500 635 0 2000 50000 0')
        
        for _ in range(6):
            self.delay_uut(10000)
            
            _ = self.wait_for_serial_output(
                'RSP:{TYPE:VMON, ',
                timeout=30,
                wrapped_command='INS VMON')
            
            _ = self.wait_for_serial_output(
                'RSP:{TYPE:CURR, ',
                timeout=30,
                wrapped_command='INS CURR')
        
        self.delay_uut(5000)
        
        raw_serial_data = self.wait_for_serial_output(
            'NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:Meas Thread Printer}',
            timeout=120,
            wrapped_command='INS SPDG 4 0 0')
        
        return raw_serial_data
    
    
    def test_spectrometer_low_baseline(self):
        self.logging.info('*** Test Start: Spectrometer Low Baseline Test')
        
        for i in range(0, NUM_LOOPS):
            loop_msg  = '\n\n\n    *************************************************'
            loop_msg += '\n    ****                                         ****'
            loop_msg += '\n    ****       Processing Loop {:2d} of {:2d}          ****'.format((i+1), NUM_LOOPS)
            loop_msg += '\n    ****                                         ****'
            loop_msg += '\n    *************************************************\n\n\n'
            self.logging.info(loop_msg)
            
            raw_serial_data = self.run_spectrometer_low_baseline()
            pixData = self.extract_raw_pixel_data(raw_serial_data)
            self.write_out_csv_file("spdg_{:02d}.csv".format((i+1)), pixData)
        
        self.logging.info('*** Test Complete: Spectrometer Low Baseline Test')

