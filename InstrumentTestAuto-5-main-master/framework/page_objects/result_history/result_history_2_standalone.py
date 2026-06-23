'''
Created on 2 Jan 2018

@author: lm
'''

from __future__ import absolute_import
from framework.page_objects.test_result.test_result_1_standalone import patient_test_testType_info_stand
from framework.page_objects.shared_objects.shared_page_objects import finish_button
from framework.page_objects.ui_object import UIObject

# coords of one of the test results buttons to move to detailed view
result_detail = UIObject((54, 333), (393, 141))

finish_button


patient_test_testType_info_stand
