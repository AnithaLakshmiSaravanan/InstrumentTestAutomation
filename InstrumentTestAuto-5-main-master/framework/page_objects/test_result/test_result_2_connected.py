'''
Created on 2 Jan 2018

@author: lm
'''

from __future__ import absolute_import
from framework.page_objects.test_result.test_result_1_standalone import comment_button
from framework.page_objects.test_result.test_result_1_connected import patient_test_testType_info_conn
from framework.page_objects.test_result.test_result_1_standalone import qc_testType_info
from framework.page_objects.shared_objects.shared_page_objects import finish_button

assay_unit_patient_test_detail_1 = (453, 335), (12, 17)
assay_unit_patient_test_detail_2 = (453, 455), (12, 17)
assay_unit_patient_test_detail_3 = (453, 575), (12, 17)
assay_unit_patient_test_detail_4 = (453, 695), (12, 17)

assay_unit_qc_detail_1 = (453, 293), (12, 17)
assay_unit_qc_detail_1 = (453, 413), (12, 17)
assay_unit_qc_detail_1 = (453, 533), (12, 17)
assay_unit_qc_detail_1 = (453, 653), (12, 17)

finish_button
comment_button
qc_testType_info
patient_test_testType_info_conn
