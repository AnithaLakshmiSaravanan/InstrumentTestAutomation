from framework.config.ui_version import UI_NEW
from framework.page_objects.errors import ok_button_3line_error, confirm_button_4line_error, confirm_button_3line_error
from framework.page_objects.ui_object import UIObject

ok_button_error016 = UIObject(ok_button_3line_error)
ok_button_error016.alt(confirm_button_3line_error, version=UI_NEW)
