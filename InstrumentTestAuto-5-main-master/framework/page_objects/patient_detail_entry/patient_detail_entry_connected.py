'''
Created on 22 Dec 2017

@author: lm
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

# todo:keyboard, date scrolling menu, gender scrolling menu
# todo: reset field button

mrn_field = (185, 200), (280, 46)
scan_icon_pd_conn = (414, 209), (41, 28)
nhs_nb_field = (185, 270), (280, 46)
# These may be just wrong, need to check on old UI versions
first_name_field = UIObject((185, 340), (280, 46))
first_name_field.alt((180, 330), (285, 48), version=UI_NEW)
last_name_field = UIObject((185, 410), (280, 46))
last_name_field.alt((180, 260), (285, 48), version=UI_NEW)
last_name_clear_x = (428, 266), (35, 33)
dob_field = (185, 480), (280, 46)
gender_field = (185, 550), (280, 46)
