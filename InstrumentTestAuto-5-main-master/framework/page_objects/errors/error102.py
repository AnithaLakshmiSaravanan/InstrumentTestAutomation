from framework.config.ui_version import UI_NEW
from framework.page_objects.errors import ok_button_4line_error, confirm_button_4line_error
from framework.page_objects.ui_object import UIObject

ok_button_102_error = UIObject((10, 523), (460, 70))
ok_button_102_error.alt(confirm_button_4line_error, version=UI_NEW)
