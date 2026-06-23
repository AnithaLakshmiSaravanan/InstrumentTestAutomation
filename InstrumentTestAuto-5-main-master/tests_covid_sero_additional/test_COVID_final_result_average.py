'''
Created on 25th May 2020

Test for COVID Serology assay - Using Capillary sample type.

Standard test - This test verifies that result index 6 stores the average of the
final calibrated optical signals from channels 1, 2 & 3 (assays 2, 3 and 4)
and that the software compares the average with the threshold values for the
appropriate zone (zone 1 = below lower threshold, zone 2 = between lower and
upper thresholds, zone 3 = above upper threshold).

EUA test - This test verifies that result index 6 stores the average of the
final calibrated optical signals from channels 1 & 2 (assays 2 & 3)
and that the software compares the average with the threshold values for the
appropriate zone (zone 1 = below lower threshold, zone 2 = between lower and
upper thresholds, zone 3 = above upper threshold).

Ref: S-RD-DOUT-00230 SARS-CoV-2 Ab Assay Proc Spec

@author: TP
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.immuno.base_test_covid_sero import BaseTestCovidSero
from framework.immuno.immuno_constants import COVID_NEGATIVE, COVID_POSITIVE

COVID_SERO_EUA_MASTER_FILE1 = 'covid_binaries/covid_sero//Master_Covid_Sero_EUA_1000243.lct'

AB_ASSAYS = [0, 1, 2]  # Corresponds to assays 2, 3 and 4
AB_EUA_ASSAYS = [0, 1]  # Corresponds to assays 2 and 3
NUMBER_OF_CHANNELS = 2
HIGH_LIMIT = 6000
LOW_LIMIT = 1


class TestCovidSeroAverageOfAssays(BaseTestCovidSero):

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestCovidSeroAverageOfAssays, self).setup_class()
        super(TestCovidSeroAverageOfAssays, self).setup()

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestCovidSeroAverageOfAssays, self).teardown_class()

    def _calculate_final_average_result(self, calibrated_signals, assay_list):
        calibrated_signal_list = []

        for val in assay_list:
            calibrated_result = calibrated_signals[val]
            calibrated_signal_list.append(calibrated_result)

        # calculate average of signals from assay 3 (SARS-CoV-2-RBD-S1-1) and assay 4 ((SARS-CoV-2-RBD-S1-2)
        average_of_RBD_S1_assays = (calibrated_signal_list[1] + calibrated_signal_list[2]) / NUMBER_OF_CHANNELS

        #calculate the average between the above average of SARS-CoV-2-RBD-S1 and assay 2 (SARS-CoV2-S1) to get the result stored in Result index 6
        average_of_assay = (average_of_RBD_S1_assays + calibrated_signal_list[0]) / NUMBER_OF_CHANNELS

        return average_of_assay, calibrated_signal_list

    def _calculate_final_average_result_EUA(self, calibrated_signals, assay_list):
        calibrated_signal_list = []

        for val in assay_list:
            calibrated_result = calibrated_signals[val]
            calibrated_signal_list.append(calibrated_result)

        # calculate the average between SARS-CoV2-S1-S1 (assay 2) and SARS-CoV-2-RBD-S1 (assay 3) to get the result stored in Result index 6
        average_of_assay = (calibrated_signal_list[0] + calibrated_signal_list[1]) / NUMBER_OF_CHANNELS

        return average_of_assay, calibrated_signal_list

    def _verify_final_qualitative_result(self, ab_result_uut, ab_qual_result_uut):

        result = False

        if ab_result_uut <= LOW_LIMIT:
            self.logging.info('Final result {} is under Low Limit {} and is {}' \
                              .format(ab_result_uut, LOW_LIMIT, COVID_NEGATIVE))
            result = ab_qual_result_uut == COVID_NEGATIVE
        elif LOW_LIMIT < ab_result_uut <= HIGH_LIMIT:
            self.logging.info('Final result {} is between Low Limit {} and High Limit {} and is {}' \
                              .format(ab_result_uut, LOW_LIMIT, HIGH_LIMIT, COVID_POSITIVE))
            result = ab_qual_result_uut == COVID_POSITIVE
        elif ab_result_uut > HIGH_LIMIT:
            self.logging.info('Final result {} is over High Limit {} and is {}' \
                              .format(ab_result_uut, HIGH_LIMIT, COVID_POSITIVE))
            result = ab_qual_result_uut == COVID_POSITIVE
        else:
            self.logging.error('Final qualitative result is not NEGATIVE or POSITIVE.')

        return result

    def test_Covid_Sero_average_of_assays_final_result(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        getting a result on screen and verifies that the final result
        stored in result index 6 is the average of assays 2, 3 and 4
        or optical signals in channels 1, 2 and 3.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure serology
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            then the final result index 6 stores the calibrated
            optical signal average of channels 1, 2 and 3 which
            corresponds to the average of assays 2, 3 and 4.
            This final result is SARS-CoV-2 Ab.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        self.logging.info(
            '*** Test Start: Covid serology simulated system test - Verifying average of channels.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        calibrated_values = self.get_calibrated_covid_sero_assay_values()

        ab_assay_result, ab_calibrated_signals = self._calculate_final_average_result(
            calibrated_values, AB_ASSAYS)

        self.logging.info('Final calibrated optical signals used in Ab Assay Average: {}'.format(ab_calibrated_signals))

        ab_result_uut = self.get_final_covid_result_from_TR()

        ab_qual_result_uut = self.get_final_qualitative_covid_result_from_TR()

        assert self.verify_final_test_result(ab_assay_result, ab_result_uut), 'FAIL: Wrong final result chosen'

        assert self._verify_final_qualitative_result(ab_result_uut,
                                                     ab_qual_result_uut), 'FAIL: Final result not displaying correct Zone text.'

        self.logging.info(
            '*** Test Complete: Covid serology simulated system test - Verifying average of channels.')

    def test_Covid_Sero_EUA_average_of_assays_final_result(self):
        '''Covid serology simulated system test.

        This test steps through the serology process to the point of
        getting a result on screen and verifies that the final result
        stored in result index 6 is the average of assays 2 and 3
        or optical signals in channels 1 and 2.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure serology
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            then the final result index 6 stores the calibrated
            optical signal average of channels 1 and 2 which
            corresponds to the average of assays 2 and 3.
            This final result is SARS-CoV-2 Ab.

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''

        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=COVID_SERO_EUA_MASTER_FILE1), ('Error programming '
                                                                                                    'new tag.')

        self.logging.info(
            '*** Test Start: Covid serology EUA simulated system test - Verifying average of channels.')

        self.covid_sero_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        verdict = self.run_covid_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        calibrated_values = self.get_calibrated_covid_sero_assay_values()

        ab_assay_result, ab_calibrated_signals = self._calculate_final_average_result_EUA(
            calibrated_values, AB_EUA_ASSAYS)

        self.logging.info('Final calibrated optical signals used in Ab Assay Average: {}'.format(ab_calibrated_signals))

        ab_result_uut = self.get_final_covid_result_from_TR()

        ab_qual_result_uut = self.get_final_qualitative_covid_result_from_TR()

        assert self.verify_final_test_result(ab_assay_result, ab_result_uut), 'FAIL: Wrong final result chosen'

        assert self._verify_final_qualitative_result(ab_result_uut,
                                                     ab_qual_result_uut), 'FAIL: Final result not displaying correct Zone text.'

        self.logging.info(
            '*** Test Complete: Covid serology EUA simulated system test - Verifying average of channels.')
