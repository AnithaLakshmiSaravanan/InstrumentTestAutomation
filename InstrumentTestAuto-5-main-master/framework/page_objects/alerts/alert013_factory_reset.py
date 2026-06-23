from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

confirm_factory_reset_no_button = UIObject((10, 530), (230, 70))
confirm_factory_reset_yes_button = UIObject((240, 530), (230, 70))
confirm_factory_reset_no_button.alt(24, 548, 78, 48, version=UI_NEW)
confirm_factory_reset_yes_button.alt(366, 548, 90, 48, version=UI_NEW)
