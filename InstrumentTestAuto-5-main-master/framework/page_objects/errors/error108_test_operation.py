'''
Created on 2 Jan 2018

@author: lm
'''
from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import confirm_button_3line_error, ok_button_3line_error
from framework.page_objects.ui_object import UIObject

ok_button_error108 = UIObject({UI_OLD: ok_button_3line_error, UI_NEW: confirm_button_3line_error})
