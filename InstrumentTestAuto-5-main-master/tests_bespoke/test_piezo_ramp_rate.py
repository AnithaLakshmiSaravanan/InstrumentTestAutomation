'''
Created on 14 Mar 2018

@author: jgf
'''

from __future__ import absolute_import
import numpy as np
from time import time


from framework.test.test import BaseTestCase



MAX_NUM_TESTS = 10
OK_COMMAND_ACCEPTED = 'OK_COMMAND_ACCEPTED'
XMSG_COMMAND_COMPLETE = 'XMSG_COMMAND_COMPLETE'


class TestPiezoRampRate(BaseTestCase):

    def test_piezo_ramp_rate(self):
        '''TEST CASE - Piezo Ramp Rate

            Applies variable ramp rate to the Piezo to 
            ensure consistent up / down ramp rate.

        '''

        def ramp_rate(duration, direction):
            effective_ramp_rate = 60 / duration
            msg = '{!s} Completed in {!s} Seconds'.format(direction, duration)
            self.logging.info(msg)
            msg = 'Effective Ramp Rate: {!s} V/s'.format(
                effective_ramp_rate)
            self.logging.info(msg)
            return effective_ramp_rate

        speeds = ['60', '45', '30', '15', '10', '5', '2.5', '1']

        for speed in iter(speeds):
            down_ramps = []
            up_ramps = []
            for _ in range(MAX_NUM_TESTS):

                start_time = time()
                self.application.piezo_voltage(1, 0, speed)
                end_time = time()
                duration = end_time - start_time
                down_ramps.append(ramp_rate(duration, 'down_ramps'))

                start_time = time()
                self.application.piezo_voltage(1, 60, speed)
                end_time = time()
                duration = end_time - start_time
                up_ramps.append(ramp_rate(duration, 'up_ramps'))

            msg = 'Target Speed = {!s}'.format(speed)
            self.logging.info(msg)

            msg = 'Up Speed =:  {!s} +/- {!s}'.format(
                np.mean(up_ramps), np.std(up_ramps))
            self.logging.info(msg)

            msg = 'Down Speed = {!s} +/- {!s}'.format(
                np.mean(down_ramps), np.std(down_ramps))
            self.logging.info(msg)
