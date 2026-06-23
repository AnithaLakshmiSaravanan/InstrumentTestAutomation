'''
Created on 22 Dec 2017

@author: lm
'''

from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import ok_button_2line_error, confirm_button_2line_error
from framework.page_objects.ui_object import UIObject

ok_button_error008 = UIObject({UI_OLD: ok_button_2line_error, UI_NEW: confirm_button_2line_error})
