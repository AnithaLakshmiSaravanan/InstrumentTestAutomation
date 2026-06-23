'''
Created on 2 Jan 2018

@author: lm
'''
from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import ok_button_2line_error, confirm_button_2line_error
from framework.page_objects.ui_object import UIObject

ok_button_error003 = UIObject({UI_OLD: ok_button_2line_error, UI_NEW: confirm_button_2line_error})

ok_button_error031 = (10,502),(470,572)
