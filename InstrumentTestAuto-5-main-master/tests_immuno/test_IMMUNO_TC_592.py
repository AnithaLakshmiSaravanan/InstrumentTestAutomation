"""
Created on 7 October 2019

@author: RIH

Verify thresholding block is correctly read to RAM

"""

from __future__ import absolute_import
import pprint
import re
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.constants import LOT_FILE
from framework.immuno.base_test_ddimer import BaseTestDDimer


MAX_RESULT_SECTIONS = 2

class TestThresholdBlock(BaseTestDDimer):

    '''
     TC_592 - Verifies that the quantitative thresholding parameters are correctly read from the lot file to RAM
     by using the extended lotfile logging
    '''
    def test_thresh_block_quantitative_params_read(self):

        self.logging.info('PRECONDITION: enable debug, read lotfile to RAM')

        self.do_login_user()

        # Select test
        self._select_patient_test_from_home_screen()

        # Add No patient details
        self._add_patient_details()

        self._open_door_and_insert_strip()

        response = self.file_dir('\\lot')

        self.logging.info(response)

        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command='file lfopen ' + LOT_FILE)

        self.logging.info('STEP: verify RAM contents from log match expected')

        # Expected data below must match lot file content
        expected_data_lst = [
                            {
                             'rangeThresh': '0.000000',
                             'highSensitivityAssayBitfield': '2',
                             'maxDifferenceHighAssays': '10000000.000000',
                             'rangeAssayBitfield': '2',
                             'maxDifferenceRange': '10000000.000000',
                             'displayable': '1'
                            },
                            {
                             'rangeThresh': '0.000000',
                             'highSensitivityAssayBitfield': '1',
                             'maxDifferenceHighAssays': '0.000000',
                             'rangeAssayBitfield': '1',
                             'maxDifferenceRange': '0.000000',
                             'displayable': '0'
                            },
                        ]

        # Create empty structure for extracted data
        actual_data_lst = [{} for _ in range(MAX_RESULT_SECTIONS)]

        # Parse log for each result index
        #      Relevant log section is as follows...
        #          LOG: LOT_ID_QUANTITATIVE_RESULT_PARAMS_THRESHOLDING
        #          LOG:   resultIndex:1
        #          LOG:   ...
        #          LOG:   structLength:22
        for current_result_index in range(1, (MAX_RESULT_SECTIONS + 1)):
            valid_section = False
            valid_index = False

            # Find quantitative thresholding section
            for line in lf.lf_data:
                # Start of section found
                match_pattern = '.*LOT_ID_QUANTITATIVE_RESULT_PARAMS_THRESHOLDING.*'
                match = re.match(match_pattern,line)
                if not valid_section and not valid_index and match:
                    valid_section = True

                # Index found
                match_pattern = '.*resultIndex:' + str(current_result_index)
                match = re.match(match_pattern,line)
                if valid_section and match:
                    valid_index = True

                # End of section found
                match_pattern = '.*structLength.'
                match = re.match(match_pattern,line)
                if valid_index and match:
                    valid_section = False
                    valid_index = False

                #  Extract actual data matches for all expected keys
                if valid_index:
                    for key, value in expected_data_lst[current_result_index - 1].items():
                        # If item found, store it
                        match_pattern = '.*(' + str(key) + '):' + '(.*)'
                        match = re.match(match_pattern, line)
                        if match:
                            actual_data_lst[current_result_index - 1].update({str(match.group(1)): str(match.group(2))})

        # Compare actual data with expected data
        set_list_expected = set(tuple(sorted(expected_data.items())) for expected_data in expected_data_lst)
        set_list_actual = set(tuple(sorted(actual_data.items())) for actual_data in actual_data_lst)

        set_difference = set_list_expected.symmetric_difference(set_list_actual)

        if len(set_difference):
            formatted_string = pprint.pformat(set_difference)
            self.logging.info('Unexpected difference(s) between actual and expected data: \n\t' + formatted_string)

        assert not len(set_difference), 'actual data does not match expected - RAM vs. lot file'
