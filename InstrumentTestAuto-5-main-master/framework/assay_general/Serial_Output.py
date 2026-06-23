from __future__ import absolute_import
from framework.test.test import BaseTestCase

class SerialOutput(object):
    ''' This is a baseline class which takes in a serial data string from
        the serial driver, and parses it to remove control characters and
        the output markers separating the data blocks
    '''
    
    def __init__(self, serial_string):
        self.serial_string = self.clean_serial_output(serial_string)
        self.logging = BaseTestCase.logging

    def clean_serial_output(self, inStr):
        ''' clean control characters, and extra "wait_for_serial_output" from the input

            input : serial_output string

            returns: string with no STX, ETX, or NULL characters
        '''
        
        stx = "\x02"
        etx = "\x03"
        nul = "\x00"
        
        # remove control characters
        inStr = inStr.replace(stx, "").replace(etx,"").replace(nul, "").replace("\r","").strip()
        
        # remove "wait_for_serial_output" breaks in the output
        line_list = inStr.split("\n")
        str_l = []
        
        for line in line_list:
            if "wait_for_serial_output : " in line:
                tkn = line.split("wait_for_serial_output : ",1)[1]
                str_l[-1] += str(tkn)
            else:
                str_l.append(str(line))
                
        outStr = "\n".join(str_l)
        return outStr

