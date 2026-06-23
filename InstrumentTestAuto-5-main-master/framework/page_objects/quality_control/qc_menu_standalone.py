'''
Created on 2 Jan 2018

@author: lm
'''
from __future__ import absolute_import
from framework.page_objects.shared_objects.shared_page_objects import home_button


qc_test = (453, 141), (12, 17)
qc_result_history_detail = (453, 211), (12, 17)
qc_status_if_policy_set = (453, 281), (12, 17)

# Quality Control Level w/ Policy enabled
qc_level_1 = (453, 251), (12, 39)
qc_level_2 = (453, 332), (12, 39)
qc_level_3 = (453, 413), (12, 39)
qc_level_4 = (453, 473), (12, 39)
qc_level_5 = (453, 552), (12, 39)

# Quality Control Level w/o Policy enabled
v_low_level_no_policy = (453, 251), (12, 17)
low_level_no_policy = (453, 310), (12, 17)
medium_level_no_policy = (453, 391), (12, 17)
high_level_no_policy = (453, 451), (12, 17)
v_high_level_no_policy = (453, 530), (12, 17)

home_button
