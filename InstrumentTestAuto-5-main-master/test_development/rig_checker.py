'''
Created on 15 June 2018

@author: rh

@brief Rig_Checker
@details
Test all devices connected between Pi and UUT
supply params
@param param:#1 Loop count if not supplied 0 then run indefinitely
@param param:#2 Select device to exercise number
                0 = all
                1 = door closed
                2 = door open
                3 = strip insert
                4 = strip removed
                5 = bar code read
Assumption #1 the Pi is directly connected to the UUT
'''

from __future__ import absolute_import
from __future__ import print_function

import sys

from framework.assay_general.constants import (STRIP_REMOVED_ACK, XMSG_BARCODE_MISREAD)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr


#from _ast  import Attribute


class Rig_Checker(BaseTestInr):

    def __init__(self):
        super(Rig_Checker, self).__init__()
        self.logging.info("Rig_Checker.__init__()")
        self.loop_count = 0
        self.device = 0

    def process(self):
        ''' all or a specific device '''
        if self.device == 0:
            for i in range(1, 5):

                if i == 1:
                    ''' Door Closed '''
                    self._close_the_door()

                elif i == 2:
                    ''' Door Open '''
                    self._open_the_door()

                elif i == 3:
                    ''' Strip Insert '''
                    self.wait_for_serial_output(
                        UI_STRINGS.ADD_LOT_MODAL,
                        timeout=35,
                        test_step=True,
                        error_condition=XMSG_BARCODE_MISREAD,
                        wrapped_command=self.strip.insert_strip
                    )

                elif i == 4:
                    ''' Strip Remove '''
                    self.wait_for_serial_output(
                        STRIP_REMOVED_ACK,
                        test_step=True,
                        wrapped_command=self.strip.remove_strip
                    )

                elif i == 5:
                    ''' Bar Code Read '''
                    command = 'INS BCRREAD'
                    #self.logging.info('sending command = %s' % (command))
                    result = self.wait_for_serial_output('STATUS:OK_STATUS', timeout=20,
                                                         test_step=False,
                                                         error_condition='ERROR_FILE_OPEN_FAIL',
                                                         wrapped_command=command, verbose=False)
                    self.logging.info(result)

                self.sleep(5)


''' create instance of Rig_Checker'''

RC = Rig_Checker()

''' Process command line arguments '''

if len(sys.argv) == 1:
    pass
if len(sys.argv) == 2:
    RC.loop_count = int(sys.argv[1])
elif len(sys.argv) == 3:
    RC.loop_count = int(sys.argv[1])
    RC.device = int(sys.argv[2])
else:
    print('wrong number of arguments supplied expect [0|1|2]')
    exit(1)
