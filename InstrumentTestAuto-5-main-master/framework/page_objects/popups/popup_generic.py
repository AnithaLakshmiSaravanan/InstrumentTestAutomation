'''
Created on 11 Dec 2018

@author: NHO
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

cancel_button_1line_generic = (18, 485), (215, 30)
confirm_button_1line_generic = UIObject((248, 485), (215, 30))
confirm_button_1line_generic.alt((329, 472), (125, 40), version=UI_NEW)
ok_button_4line_generic = (18, 525), (438, 28.7)
