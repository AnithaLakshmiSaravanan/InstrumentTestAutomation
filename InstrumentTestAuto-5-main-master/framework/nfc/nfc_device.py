"""
Top level functions for programming tags using idtronic M890 NFC module

Author: MPG

Example usage shown below.
Also see:
~/test_development/windows_nfc_test.py
For an example script to test an nfc module connected to a Windows pc.

from framework.nfc.nfc_device import nfc_device
from framework.nfc.nfc_device import nfc_params
...
nfc = nfc_device('hello nfc')                        # create an instance (singleton so you recreate as many as you like, will always point to the one instance)
result = nfc.initialise_driver(nfc_params.nfc_port)  # initialise the serial port.

# format a tag
result = nfc.program_tag('f')

# write file to tag - make sure it is formatted first. 
target_tag_filename = "some_template_file.txt"
result = nfc.program_tag('w', target_tag_filename)

# verify (read) tag contents vs a file, true = same. 
target_tag_filename = "some_template_file.txt"
result = nfc.program_tag('v', target_tag_filename)

# read a tag - unlikely to be used, read data is only output to the logger. 
result = nfc.program_tag('r', target_tag_filename)

# m890 to sleep (power down) - unlikely to be used, the m890 is powered down after above uses anyway. 
result = nfc.program_tag('s')
"""

from __future__ import absolute_import
import os
from .m890_driver import M890ErrorCodes
from .m890_driver import M890KeySettings
from .m890_driver import M890LowlevelDriver
from .FileReader_NfcTemplateFile import FileReader_NfcTemplateFile
from . import FileReader_FlatBinary
import serial
import time
from framework.helpers.to_string import to_string
from framework.logger.logger import get_logger
import framework.config.config

CONFIG = framework.config.config.Configuration()
READ_MAX_BLOCK_SIZE = 16  # read 16 bytes at a time

nfc_device_logger = get_logger(__name__, file_location=__name__ + '.log')


class SerialWrapper:
    """serial_wrapper class wraps around a py serial port to provide additional functionality."""
    ser = serial.Serial()
    name = "None"
    baud_rate = 0

    def open_port(self, port_name, baud_rate):
        """ (re)opens the underlying pyserial port, with the passed in settings.
            Will first check if the port is open, close it, then reopen with the new params.
            Wrapped in a try catch and returns true/false to the caller.
            Makes the code more portable if the underlying hardware changes.

            Parameters:
            port_name (string) = the serial port device file name e.g. "/dev/ldx_nfc"
            baud_rate (int) = the requested baud rate. 

            Returns:
            (boolean) True if opened successfully. False on failure/error. 
            """
        try:
            if self.ser.isOpen():
                self.ser.close()
            self.ser = serial.Serial()
            self.baud_rate = baud_rate
            self.ser.baudrate = baud_rate
            self.name = port_name
            self.ser.port = port_name
            self.ser.timeout = 0
            self.ser.open()
        except:
            return False
        return True

    def is_open(self):
        """returns (bool) true if open, false if not."""
        return self.ser.isOpen()

    def send_bytearray(self, tx_bytearray):  # connection for m890 low level driver to the serial port send/write
        """writes an array of bytes to the underlying hardware port (pyserial). No return value"""
        self.ser.write(tx_bytearray)

    def read_single_bytearray(self):  # connection for m890 low level driver to the serial port read
        """reads an array of bytes from the underlying hardware port (pyserial). Returns the array."""
        if self.ser.in_waiting >= 1:
            rx_bytes = self.ser.read(self.ser.in_waiting)
            return bytearray(rx_bytes)
        return bytearray()

    def clear_buffer(self):  # connection for m890 low level driver to clear the serial port buffer
        """Does the best job it can to clear the software and hardware buffers.
            Note that there is a separate hardware buffer inside the USB peripherals which is not accessible by the MCU driver.
            So a practical option is to:
            - clear the buffers visible on the MCU side (stopping any existing bytes pouring into the USB device)
            - 1 second delay to let any USB child buffers empty
            - clear the buffers on the MCU side again. 
            The caller could desire a longer time (t) to flush, if so he should call this function wait for (t) then call it again. 
            """
        self.ser.reset_input_buffer()  # clear os buffer
        self.ser.reset_output_buffer()
        time.sleep(1)  # give time for hardware/usb device buffer to clear (no way to do this at os level)
        self.ser.reset_input_buffer()  # clear os buffer again
        self.ser.reset_output_buffer()


class NfcParams:
    tag_data_path = f"{os.environ.get('HOME', '/home/pi')}/temp/"
    workspace = os.environ.get('WORKSPACE') or os.environ.get('GITHUB_WORKSPACE')
    if workspace:
        tag_data_path = workspace + '/framework/nfc/tag_files/'
    nfc_port = CONFIG.get('SERIAL_COMMS', 'DEVFILE_NFC')


class NfcDevice(object):
    BLANK_KEY = bytearray(b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00')
    APP_KEY = bytearray(b'\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0A\x0B\x0C\x0D\x0E\x0F')
    OLD_MASTER_KEY = bytearray(b'\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0A\x0B\x0C\x0D\x0E\x0F\x00')

    APP_ID = 0x020304  # the default app id to use -> this may need to be dynamic in future.
    MAX_FILE_LENGTH = 8192  # max expected filesize (to avoid crash if a GB sized file is selected)

    VERSION = '1.1.0'
    LOG_LINE_BREAK = '-----------------------------------------'
    UNRECOGNISED_COMMAND = 'unrecognised command'

    serial_port = SerialWrapper()
    m890_driver = None

    __instance = None  # this code makes the m890 device a singleton.
    __initialised = False

    def __new__(cls):
        if NfcDevice.__instance is None:
            NfcDevice.__instance = object.__new__(cls)
        return NfcDevice.__instance

    def ping(self):
        return 'm890 module on {} @ {} baud, open = {}'.format(self.serial_port.name, str(self.serial_port.baud_rate),
                                                               str(self.serial_port.is_open()))

    def initialise_driver(self, port_name):
        if not self.serial_port.is_open():
            nfc_device_logger.info('idtronic M890 desfire wrapper v' + self.VERSION + '    M.Green 2019-08-30')
            nfc_device_logger.info(self.LOG_LINE_BREAK)

            if not self.__select_serial_port(port_name):
                nfc_device_logger.error("!!Error NFC serial port open failed. \r\n")
                NfcDevice.__initialised = False
            else:
                nfc_device_logger.info(
                    'Opened {} @ {} baud'.format(self.serial_port.name, str(self.serial_port.baud_rate)))
                nfc_device_logger.info('Loading m890 driver:')
                NfcDevice.m890_driver = M890LowlevelDriver(self.serial_port, nfc_device_logger)
                self.program_tag('s')
                NfcDevice.__initialised = True
        return NfcDevice.__initialised

    def __select_serial_port(self, port_name):
        nfc_device_logger.info('Test. - open com port')
        baud_rate = 115200
        result = self.serial_port.open_port(port_name, baud_rate)
        if not result:
            nfc_device_logger.error('!! Error NFC Port Open Failed !!!')
            return False
        nfc_device_logger.info('Port Opened.')
        return True

    def program_tag(self, command, template_file_name=''):
        nfc_device_logger.info("nfc_device::program_tag - command:{} file='{}'".format(command, template_file_name))
        result = M890ErrorCodes.m890_CMD_MISMATCH

        if self.m890_driver is not None:
            result = M890ErrorCodes.m890_OK

            if command == 's':  # module to sleep mode
                nfc_device_logger.debug("nfc_device::program_tag - put module to sleep")
                result = self.__turn_off_module()
            elif command == 'r':  # read from tag (default app & files)
                nfc_device_logger.debug("nfc_device::program_tag - read from tag")
                result = self.__read_default_app_files()
            elif command == 'v':  # verify from tag (default app, file list in template file)
                nfc_device_logger.debug("nfc_device::program_tag - verify tag")
                result = self.__verify_vs_template_file(template_file_name)
            elif command == 'f':  # format the tag
                nfc_device_logger.debug("nfc_device::program_tag - format tag")
                result = self.__format_tag()
            elif command == 'w':  # write to the tag (default app, file list in the template file)
                nfc_device_logger.debug("nfc_device::program_tag - write tag")
                result = self.__write_template_to_tag(template_file_name)
        else:
            nfc_device_logger.error("m890_driver is None!")

        process_passed = (result == M890ErrorCodes.m890_OK)  # process passes if end result is m890_OK 
        dbg_msg = "NFC command success = {} [{}]".format(process_passed, M890ErrorCodes.names.get(result,
                                                                                                  'unrecognised nfc response'))
        nfc_device_logger.info(dbg_msg)  # along with the driver top level response

        self.__turn_off_module()

        return process_passed

    def __turn_off_module(self):
        nfc_device_logger.info('Resetting Module')
        self.report_notok(self.m890_driver.nfc_reset())
        time.sleep(1)
        nfc_device_logger.info('Putting module to sleep')
        result = self.m890_driver.nfc_halt()
        self.report_notok(result)
        time.sleep(1)
        return result

    def __format_tag(self, retries=1):
        result = self.__nfc_reset_activate_rats()
        if result != M890ErrorCodes.m890_OK:
            return result
        nfc_device_logger.info('Authenticating Root Access:')
        result = self.__nfc_authenticate()
        self.report_notok(result)
        if result != M890ErrorCodes.m890_OK:
            return result
        nfc_device_logger.info('Formatting tag:')
        result = self.m890_driver.m890_picc_format()
        self.report_notok(result)
        if result != M890ErrorCodes.m890_OK and retries:
            nfc_device_logger.info('Retry format {}'.format(retries))
            return self.__format_tag(retries - 1)
        return result

    def __read_default_app_files(self):
        result = self.__nfc_reset_activate_rats()
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info('Selecting App 0x' + to_string.hex_string(self.APP_ID, 6))
        result = self.m890_driver.nfc_picc_select_app(self.APP_ID)
        self.report_notok(result)
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info('Authenticating App Access:')
        result = self.__nfc_authenticate()
        self.report_notok(result)
        if result != M890ErrorCodes.m890_OK:
            return result

        result, _ = self.__pretty_read_file_id(0)
        if self.report_notok(result):
            return result

        result, _ = self.__pretty_read_file_id(1)
        if self.report_notok(result):
            return result

        return result

    def __verify_vs_template_file(self, template_file_name):
        result, template_file_object = self.__read_template_file(NfcParams.tag_data_path, template_file_name)
        if self.report_notok(result):
            return result

        result = self.__verify_app_files(self.APP_ID, template_file_object.nfc_data_files)
        return result

    def __write_template_to_tag(self, template_file_name):
        result, template_file_object = self.__read_template_file(NfcParams.tag_data_path, template_file_name)
        if self.report_notok(result):
            return result

        result = self.__write_app_files(self.APP_ID, template_file_object.nfc_data_files)

        return result

    @staticmethod
    def __read_template_file(template_file_dir, template_file_name):
        nfc_device_logger.info("Passed in template file name: ")
        nfc_device_logger.info(template_file_name)
        nfc_device_logger.info("Calculated template file path: ")
        nfc_device_logger.info(template_file_dir + template_file_name)

        template_file = FileReader_NfcTemplateFile(template_file_dir, template_file_name)
        if (template_file_dir == '') or (template_file_name == ''):
            nfc_device_logger.error("Error Template File Path/Name error")
            return M890ErrorCodes.m890_DATA_ERROR, template_file

        # read the template file
        result = template_file.read_file()
        if result != '':
            nfc_device_logger.error("NFC Error: {}".format(result))
            return M890ErrorCodes.m890_DATA_ERROR, template_file

            # print some debug info on the template file
        number_of_data_files = len(template_file.nfc_data_files)
        nfc_device_logger.info("Number of data files found: {}".format(number_of_data_files))
        for data_file in template_file.nfc_data_files:
            dbg_msg = str(data_file.file_id) + ', '
            dbg_msg += to_string.hex_string(data_file.communication_mode_byte, 2, '0x', '') + ', '
            dbg_msg += to_string.hex_string(data_file.access_mode_uint16, 4, '0x', '') + ', '
            dbg_msg += data_file.file_path
            nfc_device_logger.info(dbg_msg)
        return M890ErrorCodes.m890_OK, template_file

    def __verify_app_files(self, app_id, template_data_files):
        result = self.__nfc_reset_activate_rats()
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info('Selecting App 0x' + to_string.hex_string(app_id, 6))
        result = self.m890_driver.nfc_picc_select_app(app_id)
        self.report_notok(result)
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info('Authenticating App Access:')
        result = self.__nfc_authenticate()
        self.report_notok(result)
        if result != M890ErrorCodes.m890_OK:
            return result

        # tag is now open and will allow read of files 

        for data_file in template_data_files:
            # reading file from local disk 
            nfc_device_logger.info('Reading file_id {} from local disk:'.format(str(data_file.file_id)))
            error_code, local_file_bytes, debug_string = FileReader_FlatBinary.Read_File(data_file.file_path,
                                                                                         self.MAX_FILE_LENGTH)
            nfc_device_logger.info(debug_string)
            if "" != error_code:
                nfc_device_logger.error("NFC Error: {}".format(error_code))
                return M890ErrorCodes.m890_DATA_ERROR

            #read the file from the tag   
            nfc_device_logger.info('Reading file_id {} from nfc tag:'.format(str(data_file.file_id)))
            result, nfc_file_bytes = self.__pretty_read_file_id(data_file.file_id)
            if self.report_notok(result):
                return result
            # length compare the local data to the tag data
            nfc_device_logger.info('  Local file[{}] = {} bytes'.format(str(data_file.file_id), len(local_file_bytes)))
            nfc_device_logger.info('  PICC file[{}]  = {} bytes'.format(str(data_file.file_id), len(nfc_file_bytes)))

            if len(nfc_file_bytes) != len(local_file_bytes):
                nfc_device_logger.error('!! NFC Error - mismatch in data length !!')
                result = M890ErrorCodes.m890_DATA_ERROR
                return result
            # byte by byte compare local data to tag data
            nfc_device_logger.info('  Comparing files byte by byte..')
            for i in range(len(local_file_bytes)):
                if local_file_bytes[i] != nfc_file_bytes[i]:
                    nfc_device_logger.error("!! Error NFC Data mismatch, byte # {}: !!".format(i))
                    nfc_device_logger.error(
                        "  Local file[{0}], byte[{1}] = {2}".format(data_file.file_id, i, local_file_bytes[i]))
                    nfc_device_logger.error(
                        "  PICC  file[{0}], byte[{1}] = {2}".format(data_file.file_id, i, nfc_file_bytes[i]))
                    return M890ErrorCodes.m890_DATA_ERROR
            nfc_device_logger.info("  ..file contents identical.")
            nfc_device_logger.info("------------------")
        return M890ErrorCodes.m890_OK

    def __write_app_files(self, app_id, template_data_files):
        result = self.__nfc_reset_activate_rats()
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info('Authenticating Root Access:')
        result = self.__nfc_authenticate()
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Creating App on NFC card 0x' + to_string.hex_string(app_id, 6))
        result = self.m890_driver.nfc_picc_create_app(app_id)
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Selecting App 0x' + to_string.hex_string(app_id, 6))
        result = self.m890_driver.nfc_picc_select_app(app_id)
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Writing file set:')
        for data_file in template_data_files:
            result = self.__write_file_to_tag(data_file.file_id, data_file.file_path)
            if self.report_notok(result):
                return result

        nfc_device_logger.info('Authenticating App Access (to change app settings and key):')
        result = self.__nfc_authenticate()
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Writing file settings.')
        for data_file in template_data_files:
            result = self.m890_driver.nfc_picc_change_file_settings(data_file.file_id,
                                                                    data_file.communication_mode_byte,
                                                                    data_file.access_mode_uint16)
            if self.report_notok(result):
                return result

        nfc_device_logger.info('Changing app access key.')
        result = self.m890_driver.nfc_picc_change_key(0, M890KeySettings.m890_key_default_allow_change, self.APP_KEY,
                                                      self.BLANK_KEY)
        if self.report_notok(result):
            nfc_device_logger.info(' ~ app key change failed, but dont care unless the re-authenticate below fails.')

        nfc_device_logger.info('Re-Authenticating App Access (with new key):')
        result = self.__nfc_authenticate()
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Change app key settings to read only.')
        result = self.m890_driver.nfc_picc_change_key_settings(M890KeySettings.m890_key_freeze_except_dir_read)
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Back up to Master/Root level (app id 0).')
        result = self.m890_driver.nfc_picc_select_app(0)
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Authenticating at Root:')
        result = self.__nfc_authenticate()
        if self.report_notok(result):
            return result

        nfc_device_logger.info('Changing root access key:')
        nfc_device_logger.info('- will only work on a blank or unlocked tag:')
        result = self.m890_driver.nfc_picc_change_key(0, M890KeySettings.m890_key_default_allow_change, self.APP_KEY,
                                                      self.BLANK_KEY)
        if self.report_notok(result):
            nfc_device_logger.info(
                ' ~ master key change failed (ok if a used tag), key checked on re-authenticate below.')

        nfc_device_logger.info('Re-Authenticating at Root:')
        result = self.__nfc_authenticate()
        if self.report_notok(result):
            return result

        root_key_settings = M890KeySettings.m890_key_all_freeze
        nfc_device_logger.info('Change root key settings to freeze:')
        result = self.m890_driver.nfc_picc_change_key_settings(root_key_settings)
        if self.report_notok(result):
            nfc_device_logger.info(
                ' ~ master key settings change failed (ok if a used tag), settings are checked below.')
            #return result

        nfc_device_logger.info('Check root key settings:')
        result, key_settings, number_of_keys = self.m890_driver.nfc_picc_get_key_settings()
        if self.report_notok(result):
            return result
        nfc_device_logger.info('  key settings  : 0x{}'.format(to_string.hex_string(key_settings, 2)))
        nfc_device_logger.info('  number of keys: {}'.format(str(number_of_keys)))
        if key_settings != root_key_settings:
            return M890ErrorCodes.m890_DATA_ERROR

        return result

    def __write_file_to_tag(self, file_id, file_path):
        nfc_device_logger.info("File Id [{}]".format(str(file_id)))
        error_code, file_bytes, debug_string = FileReader_FlatBinary.Read_File(file_path, self.MAX_FILE_LENGTH)
        nfc_device_logger.info(debug_string)
        if "" != error_code:
            nfc_device_logger.error("NFC Error: {}".format(error_code))
            return M890ErrorCodes.m890_DATA_ERROR
        nfc_device_logger.info("Creating sourcefile on PICC App/File[{}]..".format(str(file_id)))
        result = self.m890_driver.nfc_make_file(file_id, len(file_bytes), file_bytes)
        return result

    def __nfc_reset_activate_rats(self):
        nfc_device_logger.info("Resetting module.")
        result = self.m890_driver.nfc_reset()
        self.report_notok(result)
        time.sleep(0.5)
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info("Activating PIC Card.")
        result = self.m890_driver.nfc_picc_activate()
        self.report_notok(result)
        time.sleep(0.5)
        if result != M890ErrorCodes.m890_OK:
            return result

        nfc_device_logger.info("Set configuration to read DESfire tags (RATS).")
        result = self.m890_driver.nfc_picc_rats()
        self.report_notok(result)
        time.sleep(0.5)
        if result != M890ErrorCodes.m890_OK:
            return result

        return M890ErrorCodes.m890_OK

    def __nfc_authenticate(self):
        nfc_device_logger.info("- Try 1: newKey")
        result = self.m890_driver.nfc_picc_authenticate(self.APP_KEY)
        if result != M890ErrorCodes.m890_OK:
            nfc_device_logger.info("- Try 2: Blank Key (new tag)")
            result = self.m890_driver.nfc_picc_authenticate(self.BLANK_KEY)
            if result != M890ErrorCodes.m890_OK:
                nfc_device_logger.info("- Try 3: oldKey")
                result = self.m890_driver.nfc_picc_authenticate(self.OLD_MASTER_KEY)
                if result != M890ErrorCodes.m890_OK:
                    nfc_device_logger.error("   ** NFC Authentication Attempts Failed **\r\n")
                    nfc_device_logger.error("   Cannot unlock Tag.")
        return result

    def __pretty_read_file_id(self, file_id):
        result, file_bytes = self.__nfc_read_file_id(file_id)
        nfc_device_logger.info(to_string.pretty_print_byte_array(file_bytes))
        return result, file_bytes

    def __nfc_read_file_id(self, file_id):
        file_bytes = bytearray()
        nfc_device_logger.info("Read file{} settings:".format(file_id))
        result, file_size = self.m890_driver.nfc_picc_get_file_settings(file_id)
        if self.report_notok(result):
            return result, file_bytes
        nfc_device_logger.info("  file{} size = {}".format(file_id, file_size))

        nfc_device_logger.info("Reading file{}:".format(file_id))
        read_address = 0  # start of the next block
        while read_address < file_size:
            number_of_bytes_to_read = file_size - read_address
            if number_of_bytes_to_read > READ_MAX_BLOCK_SIZE:  # if lots of bytes left to read...
                number_of_bytes_to_read = READ_MAX_BLOCK_SIZE  # ...cap the next read at the max block size
            if number_of_bytes_to_read <= 0:  # should never get here...
                nfc_device_logger.error("!! NFC Weird pointer during read !!")
                break  # exit early if we do
            result, read_bytes = self.m890_driver.nfc_picc_read_file_datablock(file_id, read_address,
                                                                               number_of_bytes_to_read)
            if self.report_notok(result):  # check for errors during read
                return result, file_bytes  # drop out on error
            file_bytes = file_bytes + read_bytes  # append read bytes onto array
            read_address += number_of_bytes_to_read  # pointer to next read position. 

        return result, file_bytes

    @staticmethod
    def report_notok(error_code):
        if error_code == M890ErrorCodes.m890_OK:
            # driver responds ok, so log to debug and return false
            nfc_device_logger.debug(M890ErrorCodes.names.get(error_code, 'unrecognised nfc response'))
            return False
            # driver did not respond ok, but this is not necessarily an error (e.g. tag might just be a used tag) pass up to the caller to decide
        # but output non-ok responses to the info logger 
        nfc_device_logger.info(
            "NFC driver: {}".format(M890ErrorCodes.names.get(error_code, 'unrecognised nfc response')))
        return True  # there was an error reported, so return true
