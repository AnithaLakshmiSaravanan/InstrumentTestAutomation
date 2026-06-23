from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import ok_button_3line_error, confirm_button_3line_error, ok_button_4line_error
from framework.page_objects.home_screen import home_screen_date_error_dismiss
from framework.page_objects.ui_object import UIObject

ok_button_error066 = UIObject({UI_OLD: ok_button_4line_error, UI_NEW: confirm_button_3line_error})
