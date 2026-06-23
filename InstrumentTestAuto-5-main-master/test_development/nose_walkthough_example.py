'''
Created on 12 Dec 2018

@author: NHO

Description:

This is a nosetest which does nothing, except to print the functions as they're called
It's purpose is solely to demonstrate the calling order when executed.

'''

from __future__ import print_function
class Framework(object):
    
    def __init__(self):
        print ("Framework.__init__()")
    
    
    @classmethod
    def setup_class(cls):
        '''Always run once per class at the start'''
        print ("Framework setup_class running")
    
    @classmethod
    def teardown_class(cls):
        '''Always run once per class at the end'''
        print ("Framework teardown_class running")


class TestRawObject(Framework):
    
    def __init__(self):
        super(TestRawObject, self).__init__()
        print ("TestRawObject.__init__()")
    
    
    @classmethod
    def setup_class(cls):
        print ("\nTestRawObject setup_class running")
        super(TestRawObject, cls).setup_class()
    
    
    @classmethod
    def teardown_class(cls):
        print ("\nTestRawObject teardown_class running")
        super(TestRawObject, cls).teardown_class()
    
    
    def test_000_null(self):
        print ("\nTestRawObject.test_000_null()")
    
    
    def test_001_one(self):
        print ("TestRawObject.test_001_one()")
    
    
    def test_010_two(self):
        print ("TestRawObject.test_010_two()")
    
    
    def test_100_four(self):
        print ("TestRawObject.test_100_four()")
