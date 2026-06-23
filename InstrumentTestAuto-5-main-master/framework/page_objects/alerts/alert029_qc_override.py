# (Top left x, top left y), (width, height)
from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

perform_quality_control_test_button_alert029 = UIObject((13, 452), (460, 70))
override_button_alert029 = UIObject((13, 520), (460, 70))
cancel_test_button_alert029 = UIObject((13, 590), (460, 70))
perform_quality_control_test_button_alert029.alt(26, 456, 430, 50, version=UI_NEW )
override_button_alert029.alt(26, 523, 430, 50, version=UI_NEW)
cancel_test_button_alert029.alt(26, 587, 430, 50, version=UI_NEW)
