'''
Created on 20 Dec 2017

@author: lm
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

# todo:keyboard, date scrolling menu, gender scrolling manu, field reset cross


patient_id_field_pd_stand = (185, 202), (280, 46)
scan_barcode_pd_stand = (414, 211), (41, 28)
first_name_field_pd_stand = UIObject((185, 272), (280, 46))
last_name_field_pd_stand = UIObject((185, 342), (280, 46))
dob_field_pd_stand = (185, 412), (280, 46)
gender_field_pd_stand = (185, 482), (280, 46)
first_name_field_pd_stand.alt((180, 330), (285, 48), version=UI_NEW)
last_name_field_pd_stand.alt((180, 260), (285, 48), version=UI_NEW)
