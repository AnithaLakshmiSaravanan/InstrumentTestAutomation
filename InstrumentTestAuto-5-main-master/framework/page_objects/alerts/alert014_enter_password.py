from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

authenticate_factory_reset_password_field = (50, 205), (380, 50)
authenticate_factory_reset_cancel_button = (10, 285), (230, 70)
authenticate_factory_reset_reset_button = UIObject((240, 285), (230, 70))
authenticate_factory_reset_reset_button.alt((256, 265), (200, 50), version=UI_NEW)

