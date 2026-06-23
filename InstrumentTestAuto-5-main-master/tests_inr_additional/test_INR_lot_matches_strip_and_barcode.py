'''
Created on 21st May 2019

Test to verify:

The software shall extract the final six digits which represent the test strip sequence number.
The software shall read the Test Strip's Lot Number and sequence number from the barcode of the
           test strip inserted into the instrument.
The 'Test Device Sequence Number' results file parameter shall be populated with the sequence number,
          part of the test trip barcode number, used in the test.
The software shall verify that the "LOT Number" parameter matches the Lot Number in the filename
          of the Lot file before using it in a measurement.
The software shall store the lot file with the filename lotNumber.lcf. Where lotNumber is read
          from the lotNumber parameter within the lot file.

INRP 006: The Instrument shall read the lot number and sequence number of the Test from the barcode on the Test Strip.

Ref: S-RD-DOUT-00080 R3

@author: TP
'''

from __future__ import absolute_import

from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, XMSG_BARCODE_MISREAD,
                                               LEN_BARCODE_NR, LEN_TST_SEQ_NR, LEN_TST_LOT_NR, LOT_TYPE)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import DIGIPOT_VALUES, LOWER_INR_TIMES, LED_INITIAL_DROP


class TestInrLotMatchesStripAndBarcode(BaseTestInr):
    '''
        - This test verifies that the test strip number matches the LOT file number.
        - This test verifies that software reads the lot number and sequence number and saves the data
          into the test result file.
        - This test verifies that the LOT number parameter matches the LotNumber in the filename of the
          lot file before using it to run a test.
        - This test verifies that the software extracts the LotNumber parameter from within the LOT file
          and saves the lot file under that name, lotNumber.lcf.
    '''


    @staticmethod
    def _return_test_device_seq_number():
        """ Printing out the latest test result file and parsing it.
            :return: test device sequence number.
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        tst_device_seq_number = tr_file.tst_device_sequence_number

        return tst_device_seq_number


    def _return_latest_lot_file_number(self):
        """ Listing the LOT files in the lot directory and returning
            the latest LOT file that was added.
            :return: LOT file name saved.
        """

        waitfor = "TYPE:file, STATUS:OK_STATUS, PAYLOAD:{}"
        listCmd = "file dir lot"

        lotset = set([])

        lot_dir_output = self.wait_for_serial_output(waitfor,
                                                     timeout=5,
                                                     wrapped_command=listCmd)
        lotlist = lot_dir_output.split("\n")

        for line in lotlist:
            if LOT_TYPE in line:
                lot_file_name = line.split('B)')[1].strip()
                lot_file_name = str(lot_file_name)
                lotset.add(lot_file_name)

        lot_list = list(lotset)

        lot_list.sort(reverse=True)
        lot_file = lot_list[0]

        return lot_file


    def _return_device_lot_number(self, lot_file_number):
        """Open lot file and read out parameters.
        """

        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(lot_file_number))
        device_lot_number = lf.device_lot_number

        return device_lot_number


    def verify_strip_and_device_seq_match(self, barcode_nr, test_device_seq_nr):
        """ The software shall extract the final six digits which
            represent the test strip sequence number.

            The 'Test Device Sequence Number' results file parameter shall be populated
            with the sequence number, part of the test strip barcode number, used in the test.

            :param barcode_nr - barcode number read from the test strip inserted in the instrument.
            :param test_device_seq_nr - Test Device Sequence Number from the result file.

            :return: true if lot_number_saved and lot_number_param are the same
        """

        # Test strip sequence nr is the last 6 digits of the barcode nr.
        test_strip_seq_nr = barcode_nr[-LEN_TST_SEQ_NR:]

        return int(test_strip_seq_nr) == test_device_seq_nr


    def verify_barcode_lot_number_matches_filename(self, barcode_nr, lot_number):
        """ The software shall verify that the "LOT Number" parameter matches the Lot Number
            in the filename of the Lot file before using it in a measurement.

            :param barcode_nr - barcode number read from the test strip inserted in the instrument.
            :param lot_number - lotNumber parameter taken from the LOT file.

            :return: true if barcode_nr and lot_number are the same
        """

        # Test strip LOT nr are the first 7 digits of the barcode nr.
        test_strip_lot_nr = barcode_nr[:LEN_TST_LOT_NR]

        return int(test_strip_lot_nr) == lot_number


    def verify_lot_filename_matches_file_content(self, lot_number_saved, lot_number_param):
        """ The software shall store the lot file with the filename lotNumber.lcf.
            Where lotNumber is read from the lotNumber parameter within the lot file.

            :param lot_number_saved - lot file number that was saved in lot file directory.
            :param lot_number_param - lot file number under lotNumber within the lot file.

            :return: true if lot_number_saved and lot_number_param are the same

        """

        lot_file_name = lot_number_saved.split('.')
        lot_file_nr = lot_file_name[0]
        lot_file_ext = lot_file_name[1]

        return (int(lot_file_nr) == lot_number_param and lot_file_ext == LOT_TYPE)


    def _insert_strip_and_return_barcode_nr(self, waitfor):
        """ Inserting strip and reading the barcode number.

            :param waitfor - wait for message.

            :return: barcode number or fail if barcode read failed.

        """

        serOut = self.wait_for_serial_output(
                        waitfor,
                        timeout=5,
                        error_condition=XMSG_BARCODE_MISREAD,
                        wrapped_command=self.strip.insert_strip)


        if serOut is not None:
            serOut_lines = serOut.replace("\r", "").split("\n")
            for line in serOut_lines:
                if 'XMSG_BARCODE_READ_RESULT' in line:
                    barcode_nr = line.split('#')[1]
                    barcode_nr = barcode_nr[0:LEN_BARCODE_NR]
                    return barcode_nr

        if not serOut:
            assert False, "Failure on strip insert"


    def inr_setup_no_patient_lot_matches_strip_and_barcode(self,
                                                           patient_id=None,
                                                           first_name=None,
                                                           last_name=None,
                                                           use_plasma=False):

        # Log in
        self.do_login_user()

        # Select test
        self._select_patient_test_from_home_screen()

        # Add No patient details
        self._add_patient_details(patient_id, first_name, last_name)

        self._open_the_door()

        # Insert Strip and LOT file
        barcode_nr = self._insert_strip_and_return_barcode_nr(UI_STRINGS.ADD_LOT_MODAL)

        self._read_calibration_lot_file()

        self._turn_on_led_for_edge_detect()

        # select sample type
        self._select_test_sample_type(use_plasma)

        self.self_check_before_inr()

        self._add_sample()

        self._close_the_door()

        self._wait_for_spectro_scan_indication()

        self._turn_on_led_for_edge_detect(LED_INITIAL_DROP)

        self.sleep(0.4)

        self._wait_for_fluid_move_indication()

        self._move_fluid_to_position_1()

        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()

        return barcode_nr


    def test_INR_lot_matches_strip_and_barcode(self):
        '''INR Simulated System Test, Low INR Range

        This test steps through the INR process till a result is generated.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::

            Given the UUT is ready to measure INR
            When a sample is applied
            When the door is closed
            When the fluid detects are triggered
            When a suitable illumination profile is given
            Then an appropriate INR result is displayed

            In order to perform a test the software has to
            read the Test Strip barcode number which includes
            the LOT file nr and Test Sequence Number.
            The software also verifies that the LOT number
            matches the LotNumber parameter in the filename
            of the LOT file before using it.
            The software saves the LOT file with the filename:
            lotNumber.lcf, where lotNumber parameter is read
            from within the LOT file.


        '''

        self.logging.info(
            "***Test Start: Verifying the software shall extract Lot Number and Test Strip Sequence Number.")

        # Verifying INRP 006
        # Software shall read the Test Strip's LOT nr and sequence nr
        # from the barcode of the test strip inserted in the instrument.

        barcode_nr = self.inr_setup_no_patient_lot_matches_strip_and_barcode()

        self.run_inr_sequence_with_ohct(DIGIPOT_VALUES, LOWER_INR_TIMES,
                                        WHOLE_BLOOD_FILTER)

        self.complete_to_end()

        # Get test device sequence number from test result file.
        tst_device_seq_nr = self._return_test_device_seq_number()

        # Get the LOT file number saved in the lot file directory.
        lot_file_number = self._return_latest_lot_file_number()

        # Get the lotNumber parameter from the LOT file saved.
        lot_number_param = self._return_device_lot_number(lot_file_number)

        assert self.verify_strip_and_device_seq_match(barcode_nr, tst_device_seq_nr),\
            "FAIL: strip sequence number does not match test device sequence number"

        assert self.verify_barcode_lot_number_matches_filename(barcode_nr, lot_number_param), \
            "FAIL: barcode LOT Number does not match Number in Lot filename"

        assert self.verify_lot_filename_matches_file_content(lot_file_number, lot_number_param),\
            "FAIL: LOT filename does not match name contained within it"

        self.logging.info(
            "*** Test Complete: Verifying the software shall extract Lot Number and Test Strip Sequence Number.")
