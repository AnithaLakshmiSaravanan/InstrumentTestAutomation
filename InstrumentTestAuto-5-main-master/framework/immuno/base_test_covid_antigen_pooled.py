'''
Basic class to incorporate methods needed for the new assay tests.
Focusing on Immuno Assay - Covid Antigen

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00128 Immunoassay Workflow Definition Document
Ref: S-RD-DOUT-00230 SARS-CoV-2 IgGIgM Assay Proc Spec

Created on 22nd of April 2020

@author: VB
'''
from __future__ import absolute_import
from time import time

from framework.assay_general.constants import (DOOR_CLOSE_TIMEOUT, DCLOSE_TOL)
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti


MINIMAL_PAUSE = 1.5


class BaseTestCovidAntiPooled(BaseTestCovidAnti):


    @classmethod
    def setup_class(cls, nfc_tag='valid_covid_anti_pooled_tag_1000243.txt', nfc_fail_hard=False, **kwargs):
        cls.generate_lcf_bin_files(file_path="covid_binaries/covid_anti_pooled/Master_Covid_Anti_Pooled_1000243.lct")
        super(BaseTestCovidAntiPooled, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard)


    def covid_pooled_antigen_setup_with_patient_user_setup(self,
                                                           log_in=True,
                                                           home_screen=True,
                                                           scan_lot_file=True,
                                                           num_of_patients_to_add=2,
                                                           patient_table=[],
                                                           sample='Nasal',
                                                           enable_pooled_test=True):
        if not patient_table:
            for x in range(1, num_of_patients_to_add + 1):
                patient_table.append({
                    "patient_id": "PID {}".format(x),
                    "first_name": "F Name {}".format(x),
                    "last_name": "L Name {}".format(x)
                })
        
        if log_in:
            self.do_login_admin()

        if enable_pooled_test:
            self._enable_pooled_test_in_settings()

        self._select_pooled_test_from_home_screen()

        self._add_pooled_patients_details(patient_table=patient_table)

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_test_sample_type_covid_antigen(sample=sample)


    def covid_pooled_antigen_setup_with_patient_details_no_fluid_move(self,
                                                                      log_in=True,
                                                                      home_screen=True,
                                                                      scan_lot_file=True,
                                                                      num_of_patients_to_add=5,
                                                                      patient_table=[],
                                                                      sample='Nasal',
                                                                      skip_door_close=False,
                                                                      enable_pooled_test=True):

        self.covid_pooled_antigen_setup_with_patient_user_setup(log_in,
                                                                home_screen,
                                                                scan_lot_file,
                                                                sample=sample,
                                                                num_of_patients_to_add=num_of_patients_to_add,
                                                                patient_table=patient_table,
                                                                enable_pooled_test=enable_pooled_test)

        time_before_strip_prep = time()
        self.self_check_before_covid_antigen()
        time_before_add_sample = time()

        self._add_sample_immuno()

        is_within_timeout_tolerance = False

        if skip_door_close:

            time_difference = self.get_response_time_for_dclose_timeout()

            self.logging.info('Timeout is: {}'.format(time_difference))

            if DOOR_CLOSE_TIMEOUT - DCLOSE_TOL < float(time_difference) < DOOR_CLOSE_TIMEOUT + DCLOSE_TOL:
                is_within_timeout_tolerance = True
        else:
            self._close_the_door()

        return is_within_timeout_tolerance, [time_before_strip_prep, time_before_add_sample]


    def covid_pooled_antigen_setup_with_patient_details(self,
                                                        log_in=True,
                                                        home_screen=True,
                                                        scan_lot_file=True,
                                                        num_of_patients_to_add=5,
                                                        patient_table=[],
                                                        sample='Nasal',
                                                        skip_door_close=False,
                                                        enable_pooled_test=True):

        self.logging.info(sample)

        is_within_timeout_tolerance, time_stamps = self.covid_pooled_antigen_setup_with_patient_details_no_fluid_move(
                                                                        log_in=log_in,
                                                                        home_screen=home_screen,
                                                                        scan_lot_file=scan_lot_file,
                                                                        num_of_patients_to_add=num_of_patients_to_add,
                                                                        patient_table=patient_table,
                                                                        sample=sample,
                                                                        skip_door_close=skip_door_close,
                                                                        enable_pooled_test=enable_pooled_test)

        if not skip_door_close:
            self._simulate_fluid_mov_in_channels_to_target_a()

        return is_within_timeout_tolerance, time_stamps


    def covid_pooled_antigen_setup_no_patient_details(self, log_in=True,
                                                      home_screen=True,
                                                      scan_lot_file=True,
                                                      num_of_patients_to_add=5,
                                                      sample='Nasal'):

        patient_table = []

        for x in range(1, num_of_patients_to_add + 1):
            patient_table.append({"patient_id": None, "first_name": None, "last_name": None})

        self.covid_pooled_antigen_setup_with_patient_details(log_in=log_in,
                                                             home_screen=home_screen,
                                                             scan_lot_file=scan_lot_file,
                                                             num_of_patients_to_add=num_of_patients_to_add,
                                                             patient_table=patient_table,
                                                             sample=sample)
