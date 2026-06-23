'''
Created on 18th June 2020

Test to calibrate Magnet.

@author: tp

'''

from __future__ import absolute_import
from framework.immuno.base_test_immuno import BaseTestImmuno


class TestMagnet(BaseTestImmuno):


    def test_magnet(self):
        '''This is a simple test to calibrate the magnet.
        Calibration of magnet is required for RC7 in milestone 1.4.3.'''
        
        self.logging.info(
            '*** Test Start: Calibrating magnet...')
        
        cmd = 'MAG C'
        command = 'INS {}'.format(cmd)
        
        output = self.wait_for_serial_output('OK',
                                             wrapped_command=command,
                                             timeout=30,
                                             test_step=True)
        self.logging.info(output)
