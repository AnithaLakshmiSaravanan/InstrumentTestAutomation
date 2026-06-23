'''
Created on 2 Jan 2018

@author: lm
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

patient_test_testType_info_stand = (432, 213), (31, 31)
qc_testType_info = (432, 111), (31, 31)
comment_button = UIObject((15, 800), (45, 28.7))
comment_button.alt((315, 785), (150, 60), version=UI_NEW)
