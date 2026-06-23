from framework.config.ui_version import UI_NEW
from framework.page_objects.ui_object import UIObject

cancel_qc_expired_mandatory = UIObject((10, 505), (230, 70))
confirm_qc_expired_mandatory = UIObject((240, 505), (230, 70))

cancel_qc_expired_mandatory.alt((25, 507), (170, 48), version=UI_NEW)
confirm_qc_expired_mandatory.alt((324, 507), (130, 48), version=UI_NEW)
