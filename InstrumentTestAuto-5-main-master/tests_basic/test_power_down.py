'''
Created on 14 Dec 2018

@author: NHO

Smoke test for S/W mediated Power Off

'''
from __future__ import absolute_import
import os
from framework.inr.base_test_inr import BaseTestInr

ALLOW_LIST_ERRORS_KEY = 'ALLOW_LISTED_ERRORS'

class TestPowerDown(BaseTestInr):

    output = ' '

    def setup(self):
        super(TestPowerDown, self).setup()
        self.logging.debug("TestPowerDown.setup()")
        self.list_of_acceptable_errors = []
        
        self._setup_allowlist(self.list_of_acceptable_errors, ALLOW_LIST_ERRORS_KEY)

    @classmethod
    def teardown_class(cls, format_sd=True):
        pass # No teardown wanted (Target is already powered off)
    
    @classmethod
    def _remove_known_notifications_from_output_log(cls, list_of_phrases):
        output_list = cls.output.splitlines()
        
        if len(list_of_phrases) > 0:
            for line in output_list:
                if any (phrase in line for phrase in list_of_phrases ):
                    cls.output = cls.output.replace(line,'')


    def _setup_allowlist(self, allowlist, env_variable):
        if env_variable in os.environ:
            env_value = os.environ[env_variable]
            
            env_value.strip('"\'')
            allowlist.extend(env_value.split(','))


    def test_power_down(self):
        '''This tests does a s/w mediated power off and checks for errors

           This tests passes if the target powers down without any errors,
           exceptions or assertions.
        '''

        self.logging.info('*** Test Start: Power Down Test')
        
        TestPowerDown.output = self.power_off_uut()
        
        if TestPowerDown.output:
            TestPowerDown._remove_known_notifications_from_output_log(self.list_of_acceptable_errors)
            msg = "Assertion or Error during S/w shutdown"
            assert "AssertionError" not in TestPowerDown.output, msg
            assert "CRITICAL" not in TestPowerDown.output, msg
            assert "ERROR" not in TestPowerDown.output, msg
        
        else:
            assert False, "Failure: performed a Hardware shutdown. Shutdown prompt not seen"
