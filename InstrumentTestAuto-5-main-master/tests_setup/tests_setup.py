'''
Created on 14 Aug 2017

@author: jgf

These tests are used to flash the UUT, and should be run each time the 
system software is updated.

If these tests fail then there is no reason to continue running tests
as the software is not perfoming even basic tasks.

In Jenkins these should be the first tests to be run in a stand alone Job.

'''

from __future__ import absolute_import
from framework.test.test import BaseTestCase
from framework.assay_general.constants import SPECTRO_COMMAND_COMPLETE, LIST_COMMAND_ACCEPTED


class TestSanity(BaseTestCase):

    @classmethod
    def setup_class(cls):
        BaseTestCase.power_on_flash()
        BaseTestCase.write_meta_data_env_properties()


    def test_sanity_one(self):
        '''This is sanity test one.

        Simple command list call'''
        self.logging.info(
            '*** Test Start: Basic Sanity Test, Console Command List Response')

        cmd = self.get_uut_commands_list()
        self.logging.info(cmd)
        output = BaseTestCase.wait_for_serial_output(
            wait_for_value=SPECTRO_COMMAND_COMPLETE,
            timeout=5,
            test_step=False,
            wrapped_command=cmd
        )

        self.logging.info(output)
        assert LIST_COMMAND_ACCEPTED in str(output), "test_sanity_one: failed"

    def test_sanity_two(self):
        '''Confirm that a version can be read form the device.

        '''
        self.logging.info(
            '*** Test Start: Basic Sanity Test, Version Command Response')

        output = BaseTestCase.wait_for_serial_output(
            wait_for_value='CPLD_VER',
            timeout=5,
            test_step=False,
            wrapped_command=self.get_version,
            verbose=False
        )
        self.logging.info(output)
        assert 'CPLD_VER' in str(output), "test_sanity_two: failed"
