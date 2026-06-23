# -*- coding: utf-8 -*-
from __future__ import absolute_import

from parameterized import parameterized

from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SETTINGS_SCREEN, LANGUAGE_SCREEN, HOME_SCREEN_INDICATOR, \
    LOT_DIRECTORY, TR_SHOW_OK
from framework.page_objects.settings_po import dansk_tick, deutsch_tick, english_tick, espanol_tick, francais_tick, \
    nederlands_tick, italiano_tick, norsk_tick, brasil_tick, portugal_tick, suomi_tick
from framework.test.base_constants import ASSERTION_ERROR
from framework.test.gui_translatable_strings import (GuiTranslatableStrings, PATIENT_TEST_WORKFLOW_STRING_IDS,
                                                     SAMPLE_APPLICATION_MODAL_IDS)

SUPPORTED_LANGUAGES_MENU_ITEMS = {
    "Danish": dansk_tick,
    "German": deutsch_tick,
    "English": english_tick,
    "Spanish": espanol_tick,
    "French": francais_tick,
    "Italian": italiano_tick,
    "Dutch": nederlands_tick,
    "Norwegian": norsk_tick,
    "Portuguese Brasil": brasil_tick,
    "Portuguese Portugal": portugal_tick,
    "Finnish": suomi_tick,
}  # Japanese and swedish omitted as can't be selected from GUI without scrolling

TEST_PARAMS = [
    ("French", "FR-2", u"Élodie", u"Lévesque"),
    ("German", "DE-3", u"Günther", u"Schröder"),
    ("Italian", "IT-4", u"Alessia", "Ferraro"),
    ("Spanish", "ES-5", u"Sofía", u"Guzmán"),
    ("Danish", "DA-6", u"Astrid", u"Ørsted"),
    ("Finnish", "FI-7", u"Päivi", u"Määttä"),
    ("Norwegian", "NO-8", u"Solveig", "Aasgaard"),
    ("Dutch", "NL-9", "Hendrik", "Van der Velde"),
    ("Portuguese Portugal", "PT-0", u"Inês", u"Figueiredo"),
    ("Portuguese Brasil", "PT-BR-1", u"Cássio", u"Gusmao")  # TODO Change last name to Gusmão when POC-19913 is fixed
]
class TestPTQCLanguages(BaseTestGeneral):
    """
    Test the positive case workflow to perform a patient test then perform a qc test.
    Verify modal strings are translated.
    Duration: ~30m
    """
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestPTQCLanguages, cls).setup_class(**kwargs)

        cls.gui_strings = GuiTranslatableStrings()
        cls.lot_file = "dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct"
        cls.do_login_admin()

    @classmethod
    def teardown_class(cls, **kwargs):
        # Format SD card to reset language to English
        super(TestPTQCLanguages, cls).teardown_class(format_sd=True)

    def teardown(self):
        # Delete the lot file after each test so we can check the 'Install LCF' modal text in each language.
        self.delete_file(r"{}\{}".format(LOT_DIRECTORY, "1000005.LCF"))
        self.delete_file(r"{}\{}".format(LOT_DIRECTORY, "1000005.LSC"))

    @classmethod
    def change_language(cls, language):
        """
        From the home screen of a standalone instrument, set the language then return to home screen.
        :param language: str: language to change to. Must be a key from SUPPORTED_LANGUAGES_MENU_ITEMS.
        :return: None
        """
        cls.touch_ui_object(cls.po.home_screen.settings_button, SETTINGS_SCREEN, test_step=True)
        cls.touch_ui_object(cls.po.settings_po.language_admin_detail, LANGUAGE_SCREEN, test_step=True)
        cls.touch_ui_object(SUPPORTED_LANGUAGES_MENU_ITEMS[language])
        cls.touch_ui_object(cls.po.settings_po.done_button, SETTINGS_SCREEN, test_step=True)
        cls.touch_ui_object(cls.po.settings_po.home_button, HOME_SCREEN_INDICATOR, test_step=True)


    def check_log_in_order(self, checklist, log_lines=None):
        """
        Check for various items that should or should not appear in the provided list of log lines. Raise assertion
        error if any are not found, or not found in the expected order.
        @param checklist: list of (str, str): (message to check, error if check fails)
        @param log_lines: list of str: Log lines to search.
        @return: None
        """
        self.logging.info("Check log in order")
        msg_to_check, error = checklist.pop(0)
        for (lineno, logline) in list(enumerate(log_lines)):
            if msg_to_check.encode('utf-8') in logline.encode('utf-8'):
                self.logging.info(
                    f"Found ordered checklist item {msg_to_check.encode('utf-8')} on line {lineno + 1} of log")
                if checklist:
                    msg_to_check, error = checklist.pop(0)
                else:
                    self.logging.info("Ordered log checklist complete")
                    return
        self.logging.info(
            f"Reached start of log without finding {msg_to_check.encode('utf-8')}, "
            f"{len(checklist)} items remaining to be found")
        assert not checklist, error

    @parameterized.expand(TEST_PARAMS)
    def test_pt_languages(self, language, patient_id, first_name, last_name):
        """
        Perform a patient test with instrument set to specified language
        """
        self.log_start(f"Test patient and qc test workflow in {language}")

        self.logging.info(self.gui_strings.text_dictionary)

        self.patient_test_strings = [self.gui_strings.translated_string(text_tag, language) for text_tag in
                                     PATIENT_TEST_WORKFLOW_STRING_IDS]
        self.sample_application_strings = [self.gui_strings.translated_string(text_tag, language) for text_tag in
                                           SAMPLE_APPLICATION_MODAL_IDS]
        self.change_language(language)
        # Run patient test
        patient_log = self.run_dry_patient_test("hba1c", "capillary", "1000005",
                                                lot_file=self.lot_file, patient_id=patient_id, first_name=first_name,
                                                last_name=last_name)
        assert patient_log, ASSERTION_ERROR + "Patient test did not generate a result"


        strings_to_check = self.patient_test_strings + self.sample_application_strings
        # Generate an error per string being searched for, to be displayed if the string isn't found in the log.
        checklist_errors = [f"{string_id} wasn't found" for string_id in
                            PATIENT_TEST_WORKFLOW_STRING_IDS + SAMPLE_APPLICATION_MODAL_IDS]
        # Pair each string with its error message so the pairs can be passed into the check_log_in_order method
        checklist = list(zip(strings_to_check, checklist_errors))
        # Verify strings in patient test workflow
        self.check_log_in_order(checklist, patient_log.replace("\r", "").split("\n")[:-1])

        # Verify patient details in test result
        test_result_list = self.wait_for_serial_output(TR_SHOW_OK, wrapped_command='tr list')
        assert first_name.encode('utf-8') in test_result_list.encode('utf-8'), ASSERTION_ERROR + "First name not in test result"
        assert last_name.encode('utf-8') in test_result_list.encode('utf-8'), ASSERTION_ERROR + "Last name not in test result"


        # Run QC test
        QC_LOT_NUMBER = "1000-0000-0000-0052"
        qc_log = self.run_dry_qc_test(QC_LOT_NUMBER)
        assert qc_log, ASSERTION_ERROR + "QC test did not generate a result"

        # Generate an error per string being searched for, to be displayed if the string isn't found in the log.
        checklist_errors = [f"{string_id} wasn't found" for string_id in SAMPLE_APPLICATION_MODAL_IDS]
        # Pair each string with its error message so the pairs can be passed into the check_log_in_order method
        checklist = list(zip(self.sample_application_strings, checklist_errors))
        # Verify strings in qc test workflow
        self.check_log_in_order(checklist, qc_log.replace("\r", "").split("\n")[:-1])

        # Verify full QC lot number in test result
        qc_result = TestResultList().get_last_result()
        assert qc_result.full_qc_number == QC_LOT_NUMBER, ASSERTION_ERROR + "QC lot number not in test result"

        self.log_complete()
