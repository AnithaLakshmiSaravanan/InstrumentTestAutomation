'''
Created on 14 Aug 2017

@author: jgf

This is a trivial example test class.

For full detail on writing tests:

http://nose.readthedocs.io/en/latest/writing_tests.html

The tests here are based on the test class model, they inherit from 
BaseTestCase. No other import should be required in a published test.

This is a an example of default structure for tests however it may
be worth considering the additional functionality provided by plugins::
    
    http://nose.readthedocs.io/en/latest/plugins/builtin.html
    

'''

from __future__ import absolute_import
from framework.test.test import BaseTestCase


class TestExample(BaseTestCase):

    def test_demo_one(self):
        '''This is demo test one, this text should be the test summary.

        The test description goes here and will appear in documentation'''
        self.logging.info("test_demo_one")
        output = self.get_uut_commands_list()
        assert 'SSCPARAM' in str(output), "test_demo_one: failed"

    def test_demo_two(self):
        '''Demonstrate a test that is complete and is documented.

        This test is demonstrating a documented test the documentation is 
        generated from the comments in the test so that the description can be
        set once or can even be a link to the relevant docs.'''

        self.logging.info("test_demo_two")
        output = self.get_version()
        assert 'CPLD_VER' in str(output), "test_demo_two: failed"
