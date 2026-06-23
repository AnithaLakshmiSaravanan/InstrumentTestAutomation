from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import ok_button_3line_error, confirm_button_3line_error
from framework.page_objects.ui_object import UIObject

cancel_button_126_error = UIObject({UI_OLD: ok_button_3line_error, UI_NEW: ((25, 521), (172, 48))})
ok_button_126_error = UIObject({UI_OLD: ok_button_3line_error, UI_NEW: confirm_button_3line_error})
