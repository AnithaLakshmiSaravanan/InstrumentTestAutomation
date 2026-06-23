'''
Created on 12 Mar 2018

@author: jgf
'''


from __future__ import absolute_import
import numpy as np
from time import time

from framework.inr.base_test_inr import BaseTestInr


MAX_NUM_TESTS = 5
PAYLOAD_SUB_STRING = 'PAYLOAD:'
FLUID_MOVE_COMPLETE_SUB_STRING = 'NAME:XMSG_FMOVE_CMPLT'
UUT_LOOP_DELAY_TIME = 2000


class TestBladderDown(BaseTestInr):

    def test_bladder_down_all_4_channels(self):
        '''Bladder Down: 4 Channel.

            Moves all four channels to bladder down,
            lift-up, and back to bladder down.
            Measures the piezo voltages at the end of each movement
            and reports the std deviation, mean, max, and min of each.'''

        initialDownVolts = [[], [], [], []]
        liftupVolts = [[], [], [], []]
        secondDownVolts = [[], [], [], []]

        def get_volts_from_payload(output, container):
            '''Clean the result and return the voltage

            '''

            output = output.split('\n')
            payload = PAYLOAD_SUB_STRING
            return_volts = []

            for item in output:

                if FLUID_MOVE_COMPLETE_SUB_STRING in item:
                    try:
                        item = item[item.rfind(payload) + len(payload):]
                    except ValueError:
                        self.logging.error('no payload was returned')
                        return 999

                    item = item.replace('{', '')
                    item = item.replace('}', '')
                    line_tokens = item.split(',')
                    value_tokens = line_tokens[-1]
                    value_tokens = value_tokens.split(':')
                    ret_value = float(value_tokens[1])
                    return_volts.append(ret_value)

            for indx, measure in enumerate(return_volts):
                container[indx].append(measure)

        for indx in range(MAX_NUM_TESTS):
            # Simulate strip removal
            self.strip.remove_strip()
            self.sleep(1)

            self.wait_for_serial_output("NAME:XMSG_STRIP_DETECTED", timeout=10, test_step=True,
                                        wrapped_command=self.strip.insert_strip())

            self.wait_for_serial_output("NAME:XMSG_SAMPLE_DETECTED", timeout=10, test_step=True,
                                        wrapped_command=self.strip.add_sample())

            start_time = time()

            # Bladder home
            self.wait_for_serial_output("NAME:XMSG_COMMAND_COMPLETE", timeout=20, test_step=True,
                                        wrapped_command=self.application.fluid_move(15, 0))

            self.application.piezo_voltage(15, 30, 6)
            self.application.piezo_voltage(15, 30, 6)

            # Bladder down
            response = self.wait_for_serial_output("STATUS:OK_COMMAND_ACCEPTED", timeout=10, test_step=True,
                                                 wrapped_command=self.application.fluid_move(15, 1, 5))

            self.logging.info(response)

            get_volts_from_payload(response, initialDownVolts)

            # Release needs to be done following successful fluid move complete
            self.wait_for_serial_output("NAME:XMSG_EC_A1_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH1_BLADDER"))
            self.wait_for_serial_output("NAME:XMSG_EC_B2_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH2_BLADDER"))
            self.wait_for_serial_output("NAME:XMSG_EC_A3_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH3_BLADDER"))
            self.wait_for_serial_output("NAME:XMSG_EC_B4_BLDR_DOWN", timeout=10, test_step=True,
                                        wrapped_command=self.strip.set_bladder_down("CH4_BLADDER"))

            self.strip.clear_bladder_down("CH1_BLADDER")
            self.strip.clear_bladder_down("CH2_BLADDER")
            self.strip.clear_bladder_down("CH3_BLADDER")
            self.strip.clear_bladder_down("CH4_BLADDER")

            #:TODO:: Command refactor out
            output = self.wait_for_serial_output(
                                'XMSG_COMMAND_COMPLETE',
                                timeout=20,
                                wrapped_command='INS FLIFTUP 15 0.5 600')
            get_volts_from_payload(output, liftupVolts)

            get_volts_from_payload(
                self.application.fluid_move(15, 1, 0.1), secondDownVolts)

            self.application.delay_uut(UUT_LOOP_DELAY_TIME)

            end_time = time()

            msg = '{!s}% Completed in {!s} seconds'.format(
                (100 * (indx + 1) / MAX_NUM_TESTS), (end_time - start_time))
            self.logging.info(msg)

        msg = 'Initial Down Voltages: {!s}'.format(initialDownVolts)
        self.logging.info(msg)
        msg = 'liftupVolts: {!s}'.format(liftupVolts)
        self.logging.info(msg)
        msg = 'secondDownVolts: {!s}'.format(secondDownVolts)
        self.logging.info(msg)

        for indx, item in enumerate(initialDownVolts):
            msg = 'Channel {!s}'.format(indx)
            self.logging.info(msg)
            msg = 'Initial Down Voltages: {!s} +/- {!s}'.format(
                np.mean(item), np.std(item))
            self.logging.info(msg)
            msg = 'liftupVolts: {!s} +/- {!s}'.format(
                (np.mean(liftupVolts[indx])),
                str(np.std(liftupVolts[indx]))
            )
            self.logging.info(msg)
            msg = 'secondDownVolts: {!s} +/- {!s}'.format(
                str(np.mean(secondDownVolts[indx])),
                str(np.std(secondDownVolts[indx]))
            )
            self.logging.info(msg)
