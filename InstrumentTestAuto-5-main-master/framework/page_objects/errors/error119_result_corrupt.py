from framework.page_objects.errors import ok_button_5line_error

from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.errors import ok_button_5line_error, confirm_button_5line_error
from framework.page_objects.ui_object import UIObject

ok_button_error119 = UIObject({UI_OLD: ok_button_5line_error, UI_NEW: confirm_button_5line_error})
