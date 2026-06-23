'''
Created on 21 Dec 2017

@author: lm
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

user_id_field_log1conn = UIObject((50, 360), (380, 50))
barcode_icon_log1conn = UIObject((379, 371), (41, 28))
password_field_log1conn = UIObject((60, 436), (260, 26.6))

user_id_field_log1conn.alt((50, 320), (380, 50), version=UI_NEW)
barcode_icon_log1conn.alt((379, 330), (41, 28), version=UI_NEW)
password_field_log1conn.alt((50, 386), (380, 50), version=UI_NEW)
