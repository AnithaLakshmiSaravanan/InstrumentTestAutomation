from framework.config.ui_version import UI_NEW
from framework.page_objects.errors import confirm_button_4line_error, ok_button_3line_error
from framework.page_objects.ui_object import UIObject

ok_button_error115 = UIObject(ok_button_3line_error)
ok_button_error115.alt(confirm_button_4line_error, version=UI_NEW)
