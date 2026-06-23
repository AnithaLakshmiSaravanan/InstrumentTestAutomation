'''
Created on 2 Jan 2018

@author: lm
'''
from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.ui_object import UIObject

no_button_ct = UIObject({UI_OLD: ((18, 499), (215, 28.7)), UI_NEW: None })
yes_button_ct = UIObject({UI_OLD: ((248, 499), (215, 28.7)), UI_NEW: ((25, 480), (170, 50))})
