# Error modal has a cancel test button when displayed during test workflow.  LOTCHCK16-ERROR067
from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import ok_button_3line_error, confirm_button_3line_error
from framework.page_objects.home_screen import home_screen_date_error_dismiss
from framework.page_objects.ui_object import UIObject

dismiss_button_067_error = home_screen_date_error_dismiss
cancel_test_button_067_error = UIObject({UI_OLD: ok_button_3line_error, UI_NEW: None})
# Error modal has a cancel test button when displayed during settings lot file installation. LOTCHCK16-ERROR067
ok_button_067_error = UIObject({UI_OLD: ok_button_3line_error, UI_NEW: confirm_button_3line_error})
