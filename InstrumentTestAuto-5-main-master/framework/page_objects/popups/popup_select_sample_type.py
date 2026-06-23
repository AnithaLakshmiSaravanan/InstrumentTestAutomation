'''
Created on 2 Jan 2018

@author: lm
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

select_fingerstick = (443, 381), (12, 17)
select_plasma = (443, 451), (12, 17)
cancel_button_select_sample_type = UIObject((25, 516), (430, 28.7))
cancel_button_select_sample_type.alt((25, 516), (212, 47), version=UI_NEW)

select_capillary_ddimer = UIObject((443, 341), (12, 17))
select_plasma_ddimer = UIObject((443, 421), (12, 17))
select_venous_ddimer = UIObject((443, 495), (12, 17))
select_capillary_ddimer.alt(10, 315, 460, 70, version=UI_NEW)
select_plasma_ddimer.alt(10, 385, 460, 70, version=UI_NEW)
select_venous_ddimer.alt(10, 455, 460, 70, version=UI_NEW)

select_capillary_covid_sero = UIObject((443, 341), (12, 17))
select_plasma_covid_sero = UIObject((443, 400), (12, 17))
select_serum_covid_sero = UIObject((443, 430), (12, 17))
select_venous_covid_sero = UIObject((443, 500), (12, 17))
select_capillary_covid_sero.alt(10, 275, 460, 70, version=UI_NEW)
select_plasma_covid_sero.alt(10, 345, 460, 70, version=UI_NEW)
select_serum_covid_sero.alt(10, 415, 460, 70, version=UI_NEW)
select_venous_covid_sero.alt(10, 485, 460, 70, version=UI_NEW)

select_nasal_covid_anti_ultra = (443, 410), (12, 17)

select_nasal_covid_anti_flu = UIObject((443, 410), (12, 17))
select_np_covid_anti_flu = UIObject((443, 451), (12, 17))
select_nasal_covid_anti_flu.alt(15, 350, 450, 70, version=UI_NEW)
select_np_covid_anti_flu.alt(15, 420, 450, 70, version=UI_NEW)

select_nasal_covid_anti_rsv = (443, 410), (12, 17)

select_nasal_covid_anti = (443, 381), (12, 17)
select_np_covid_anti = (443, 451), (12, 17)

select_capillary_HbA1c = (443, 381), (12, 17)
select_venous_HbA1c = (443, 451), (12, 17)

# For future use on any test with 3 sample options
select_sample_1of3 = (443, 341), (12, 17)
select_sample_2of3 = (443, 421), (12, 17)
select_sample_3of3 = (443, 495), (12, 17)

select_throat_swab_StrepA = (443, 410), (12, 17)

#select_nasal_covid_anti = (443, 310), (12, 17)
#select_np_covid_anti = (443, 371), (12, 17)
#select_throat_covid_anti = (443, 420), (12, 17)
#select_tn_covid_anti = (443, 501), (12, 17)
