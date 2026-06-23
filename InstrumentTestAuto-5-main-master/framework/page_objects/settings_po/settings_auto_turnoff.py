from framework.page_objects.settings_po import display_admin_detail
from framework.page_objects.shared_objects import finish_button

time_until_turnoff = display_admin_detail # First menu item
turnoff_wheel = (190, 390), (115, 360)  # Selection wheel area for time until turn off
turnoff_wheel_cancel = (12, 772), (225, 65)  # Cancel button
turnoff_wheel_enter = (244, 772), (225, 65)  # Enter/Confirm
turnoff_modal_cancel = (25, 470), (122, 45)  # Cancel button on confirmation modal
turnoff_modal_confirm = (325, 470), (122, 45)  # Confirm button on confirmation modal

finish_button
