"""
Created on 22 Mar 2023

@author: DKN

"""
from __future__ import absolute_import

from framework.config.ui_version import UI_NEW
from framework.page_objects.errors import confirm_button_4line_error
from framework.page_objects.popups import confirm_button_1line_generic, cancel_button_1line_generic
from framework.page_objects.shared_objects.shared_page_objects import back_button, done_button
from framework.page_objects.ui_object import UIObject

# test management page
install_lcf = (453, 141), (12, 17)
assay_units = (453, 231), (12, 17)
number_format_tm = (453, 301), (12, 17)
enable_pooled_test_button_tm = (453, 391), (12, 17)

# assay page
assay_1 = (453, 211), (12, 17)
assay_2 = (453, 281), (12, 17)
assay_3 = (453, 351), (12, 17)
assay_4 = (453, 421), (12, 17)
assay_5 = (453, 491), (12, 17)
assay_6 = (453, 561), (12, 17)
assay_7 = (453, 631), (12, 17)
assay_8 = (453, 701), (12, 17)
assay_9 = (453, 771), (12, 17)
assay_10 = (453, 841), (12, 17)

# units page
unit_1 = (453, 141), (12, 17)
unit_2 = (453, 211), (12, 17)
unit_3 = (453, 281), (12, 17)
unit_4 = (453, 351), (12, 17)
unit_5 = (453, 421), (12, 17)
unit_6 = (453, 491), (12, 17)

# number format page
# STGNUM1 (options)
point_separator = (453, 161), (12, 17)
comma_separator = (453, 231), (12, 17)
# STGNUM2 (confirm/cancel selection)
confirm_num_format_button = confirm_button_1line_generic
cancel_num_format_button = cancel_button_1line_generic

# confirmation modal (depends on number of units)
uom_confirm = UIObject((350, 603), (12, 17))
uom_confirm.alt((327, 545), (124, 44), version=UI_NEW)
uom_cancel = (180, 603), (12, 17)

uom_ok_button = UIObject((240, 540), (12, 17))
uom_ok_button.alt(confirm_button_4line_error, version=UI_NEW)
uom_cancel_test_button = (240, 640), (12, 17)

back_button
done_button
