'''
Created on 2 Jan 2018

@author: lm
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.errors import confirm_button_3line_error
from framework.page_objects.ui_object import UIObject

ok_button_error002 = UIObject((25, 536), (430, 28.7))
ok_button_error002.alt(confirm_button_3line_error, version=UI_NEW)
