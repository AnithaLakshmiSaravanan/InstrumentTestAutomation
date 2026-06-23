"""
Created on 7 November 2019

@author: RIH

Check hardware POST (Power On Self Test) successful completion

"""

from __future__ import absolute_import
import re
from unittest import skip
from framework.test.test import BaseTestCase

class TestPOST(BaseTestCase):
    
    def test_post2_TC_685(self):
        self.logging.info('TEST STEP: verify startup log contains expected strings')

        patterns = ["Powering ON", "Hardware POST #2 Complete", "Watchdog enabled"]
        for line in self.powerup_serial.splitlines():
            if patterns[0] in line:
                patterns.pop(0)
            if not patterns:
                break

        assert not patterns, 'FAIL: Expected strings not found in startup log'

        self.logging.info('*** Test Complete: Power On Self Test completion')


    @skip("TC686: Pattern is obsolete")
    def test_post_ram_TC_686(self):
        self.logging.info('TEST STEP: verify startup log contains expected strings')

        pattern = ".*Full RAM Test OK.*Clock frequency OK.*Hardware POST #2 Complete"

        assert re.match(pattern, self.powerup_serial, re.MULTILINE), 'FAIL: Expected strings not found in startup log'

        self.logging.info('*** Test Completion: Power On Self Test RAM test completion')
