'''
Created on 25 Sep 2017

@author: jgf
'''

from __future__ import absolute_import

import os
import re
from datetime import datetime

from framework.test.base_constants import (ALLOW_LISTED_ERRORS, ALLOW_LISTED_WARNINGS)
from framework.test.test import BaseTestCase

CPLD_VERSION_SEARCH_STRING = '(.*CPLD Version.*):(?P<version_info>.*)'
HARDWARE_VERSION_SEARCH_STRING = '(.*Hardware Version.*):(?P<version_info>.*)'
FITLINXX_VERSION_SEARCH_STRING = '(.*Fitlinxx firmware Version.*):(?P<version_info>.*)'

ALLOW_LIST_ERRORS_KEY = 'ALLOW_LISTED_ERRORS'
ALLOW_LIST_WARNINGS_KEY = 'ALLOW_LISTED_WARNINGS'


class TestStartup(BaseTestCase):

    output = ' '

    def setup(self):
        super(TestStartup, self).setup()
        self.logging.debug("TestStartup.setup()")
        self.list_of_errors = set()
        self.list_of_warnings = set()
        
        self._setup_allowlist(self.list_of_errors, ALLOW_LIST_ERRORS_KEY, ALLOW_LISTED_ERRORS)
        self._setup_allowlist(self.list_of_warnings, ALLOW_LIST_WARNINGS_KEY, ALLOW_LISTED_WARNINGS)
    
    @classmethod
    def setup_class(cls):
        '''Power cycles the device ready for testing
           and stores the output in a class variable ready for further tests
           
           initialises the target date and time

        can be overriden in the test
        '''
        cls.logging.info("{} : setup_class() ------------------------".format(__name__))

        cls.output = cls.power_on_uut()

        time_set_cmd = "ins time {} {} {} {} {} {}".format(*datetime.now().timetuple()[:6])

        # use the correct time as some of the tests later check log date times
        cls.wait_for_serial_output("STATUS:OK_STATUS",
                                            timeout=5,
                                            wrapped_command=time_set_cmd)
        cls.logging.info( "setup_class completed" )
        
    
    @classmethod
    def teardown_class(cls):
        super(TestStartup, cls).teardown_class(format_sd=False)
    
    
    def _setup_allowlist(self, allowlist, env_variable, system_value):
        values = [system_value]
        
        if env_variable in os.environ:
            values.append(os.environ[env_variable])
        
        for val in values:
            val = val.strip('"\'')
            allowlist.update(val.split(','))
        
        
    def _extract_and_verify_version_info(self, StrVersion, version_info_param):
        '''Extract firmware and hardware version infomration
            from the serail data'''
        pattern = re.compile(StrVersion, re.IGNORECASE)
        assert pattern is not None, "PATTERN NOT SET"
        match = re.search(pattern, TestStartup.output)
        assert match is not None, "PATTERN NOT FOUND"
        version_got = match.group('version_info').strip()
        assert version_got == version_info_param, 'WRONG VERSION FOUND. Expected {} got {}'.format(version_info_param, version_got)
    
    
    def _remove_known_notifications_from_startup_msgs(self, list_of_phrases, search=None):
        found_search_lines = []
        outputList = TestStartup.output.splitlines()
        
        if len(list_of_phrases) > 0:
            for line in outputList:
                if any (phrase in line for phrase in list_of_phrases ):
                    TestStartup.output = TestStartup.output.replace(line,'')
        
        if search is not None:
            outputList = TestStartup.output.splitlines()
            for line in outputList:
                if search in line:
                    found_search_lines.append(str(line))
        
        if len(found_search_lines) > 0:
            self.logging.info("Found the following instances of {}:\n{}".format(search, "\n".join(found_search_lines)))

    
    def test_for_startup_error_msgs(self):
        '''
        Simple log check for keyword "ERROR" 
        '''
        self.logging.info('*** Test Start: Test for Errors in Startup messages')
        self.logging.info("*** White listed Errors: {}".format(self.list_of_errors))
        self._remove_known_notifications_from_startup_msgs(self.list_of_errors, 'ERROR')
        assert 'ERROR' not in TestStartup.output, 'startup contains error(s)'
        self.logging.info('*** Test Complete: Test for Errors in Startup messages')
                        
    
    def test_for_startup_warning_msgs(self):
        '''
        Simple log check for keyword "WARN"
        '''
        self.logging.info('*** Test Start: Test for Warnings in Startup messages')
        self.logging.info("*** White listed Warnings: {}".format(self.list_of_warnings))
        self._remove_known_notifications_from_startup_msgs(self.list_of_warnings, 'WARN')
        assert 'WARN' not in TestStartup.output, 'startup contains warning(s)'
        self.logging.info('*** Test Complete: Test for Warnings in Startup messages')

    
    def test_for_filesystem_errors(self):
        '''
        Simple log check for filesystem errors
        '''
        self.logging.info(
            '*** Test Start: Test for Filesystem Errors in Startup messages')
        assert 'RAMDISK Format error' not in TestStartup.output, 'filesystem - startup contains error(s)'
        assert 'File system SDMMC FORMAT error' not in TestStartup.output, 'filesystem - startup contains error(s)'
        assert 'File system RAMDISK FORMAT error' not in TestStartup.output, 'filesystem - startup contains error(s)'
        assert 'error sending to fileSystemWriteQueue error code:' not in TestStartup.output, 'filesystem - startup contains error(s)'
        self.logging.info(
            '*** Test Complete: Test for Filesystem Errors in Startup messages')

