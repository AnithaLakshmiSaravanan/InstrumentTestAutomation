from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest


from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.test.base_constants import ANIM_MIN_WAIT


class BaseTestMolecular(BaseTestImmuno):


    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='immuno'):
        super(BaseTestMolecular, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay=assay)

    @nottest
    def _select_test_sample_type_strep_a(self, sample='Throat swab') :
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        if sample == 'Throat swab' :
            self.touch_ui_object(self.po.popups.select_throat_swab_StrepA)
        else :
            message = "Incorrect sample type passed: '{}'".format(sample)
            self.logging.error(message)
            raise ValueError(message)

        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)

