'''
Created on 10 Dec 2018

@author: nho
'''
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

cancel_test_progress_no = UIObject((18, 499), (215, 30))
cancel_test_progress_yes = UIObject((248, 499), (215, 30))
cancel_test_progress_no.alt((25, 475), (80, 50), version=UI_NEW)
cancel_test_progress_yes.alt((364, 475), (85, 50), version=UI_NEW)
