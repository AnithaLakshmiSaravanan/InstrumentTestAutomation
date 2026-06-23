"""
Created on 20 Dec 2017

@author: lm
"""
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

# (Top left x, top left y), (width, height)
password_field_log1stand = UIObject((50, 350), (380, 50))
forgotten_pwd_button_log1stand = UIObject((190, 410), (240, 40))

password_field_log1stand.alt((50, 320), (380, 50), version=UI_NEW)
forgotten_pwd_button_log1stand.alt((145, 400), (186, 40), version=UI_NEW)
