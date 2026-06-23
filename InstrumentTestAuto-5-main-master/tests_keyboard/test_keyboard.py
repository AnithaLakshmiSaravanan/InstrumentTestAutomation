import re

from framework.application.application import test_result_request
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
import random

from framework.immuno.immuno_constants import ERROR
from framework.page_objects.keyboard import key_maps
from framework.test.base_constants import TEST_STEP
from framework.util.type_wrappers import AttriDict


class TestKeyboard(BaseTestGeneral):

    # Exclude uppers for now
    PATIENT_ID_CHARS = ''.join(key_maps['latin_kb_lower'] + key_maps['latin_kb_upper']) + "0123456789.,-/"
    #PATIENT_ID_CHARS = ''.join(key_maps['latin_kb_lower']) + "0123456789.,-/"
    ADDITIONAL_SYMBOLS = "?!'+=%#()~<>@"
    EXTENDED_CHARS = ''.join(key_maps['euro_kb_lower'] + key_maps['euro_kb_upper'])
    #EXTENDED_CHARS = ''.join(key_maps['euro_kb_lower'])
    FULL_SET = PATIENT_ID_CHARS + ADDITIONAL_SYMBOLS + EXTENDED_CHARS

    FIELDS = {
        "patient_id": r"-PATIENT-\s+^ID: (.*) $",
        "first_name": r"^Forename: (.*) $",
        "last_name": r"^Surname: (.*) $",
        "comment": r"^Free Form Comment Text: (.*) $",
        "qc_override": r"^QC Override Comment Text: (.*) $",
        "qc_lot": r"^Full Control Lot Number: (.*) $",
    }

    @staticmethod
    def generate_random_string(input_string, length):
        return ''.join(random.choices(input_string, k=length))

    def get_text_fields(self, result_num):
        output = self.wait_for_serial_output("RSP:{TYPE:TR, STATUS:OK_STATUS",
                                             wrapped_command=test_result_request(result_num),
                                             error_condition=ERROR)
        fields = AttriDict()
        for field, regex in self.FIELDS.items():
            match = re.search(regex, output, flags=re.MULTILINE)
            if match:
                fields[field] = match.group(1)
            else:
                fields[field] = None
        return fields

    def test_keyboard(self):
        self.log_start("Test the different keyboards out")


        patient_id = self.generate_random_string(self.PATIENT_ID_CHARS, 12)
        # Add some additional symbols to check they are not included
        patient_id_with_unavailable = patient_id + self.generate_random_string(self.ADDITIONAL_SYMBOLS, 3)
        first_name = self.generate_random_string(self.EXTENDED_CHARS, 10)
        last_name = self.generate_random_string(self.ADDITIONAL_SYMBOLS, 10)
        comment = self.generate_random_string(self.FULL_SET, 20)

        self.do_login_admin()

        self.logging.info(TEST_STEP + "Test keyboards on patient test fields")

        self.run_dry_patient_test(
            lot_file="dry_lcf_lct/covid_ag_qual_ass_thresh_params.lct",
            test_type="covidanti",
            sample_type="nasal",
            strip_lot=1234567,
            patient_id=patient_id_with_unavailable,
            first_name=first_name,
            last_name=last_name,
            comment=comment
        )

        result_list=TestResultList()
        fields = self.get_text_fields(result_list.get_last_result_number())
        assert fields.patient_id == patient_id
        assert fields.first_name == first_name
        assert fields.last_name == last_name
        assert fields.comment == comment

        self.logging.info(TEST_STEP + "Test keyboard on QC fields")

        qc_lot = "1000000000000122"
        # Add some extra symbol press attempts in the middle
        qc_lot_extras = qc_lot[:8] + self.generate_random_string(self.ADDITIONAL_SYMBOLS, 3) + qc_lot[8:]

        self.run_dry_qc_test(
            qc_lot_number = qc_lot_extras,
        )

        result_list=TestResultList()
        fields = self.get_text_fields(result_list.get_last_result_number())
        assert fields.qc_lot == qc_lot

        self.log_complete()
