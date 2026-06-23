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


class TestDelay(BaseTestCase):

    def test_delay(self):
        '''TEST CASE - System Delay

        '''

        delay_list = [1, 2, 5, 10, 20, 60]
        measured_times = []

        for delay in delay_list:
            measured_time = []
            for indx in range(MAX_NUM_TESTS):
                start_time = time()
                self.application.delay_uut(delay * 1000)
                end_time = time()
                duration = end_time - start_time
                msg = 'Completed in {!s} Seconds'.format(duration)
                self.logging.info(msg)
                measured_time.append(duration)
            measured_times.append(measured_time)

        for indx, measured_time in enumerate(measured_times):
            msg = 'Expected: {!s}s.  Measured Average Time: {!s} +/- {!s}'.format(
                delay_list[indx],
                np.mean(measured_times[indx]),
                np.std(measured_times[indx]))
            self.logging.info(msg)
