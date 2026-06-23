import hashlib
import re
import struct

from framework.eeprom.eeprom_constants import EEPROM_DEFINITION
from framework.test.base_constants import OK_STATUS
from framework.test.test import BaseTestCase

# Keys set up in eeprom_constants
HASH = 'uint8_t[]'
STRING = 'string'
FLOAT = 'float'
UINT = 'uint32_t'
SIZE = 'Size (bytes)'
PRIMARY_HASH = 'SHA-256 of EEPROM'
NAME = 'Parameter Name'
ADDRESS = 'Start Address'
TYPE = 'Data Type'
DEFAULT_VALUE = 'Software Default Value'
PLAQUE_CAL = 'Plaque Calibration Value'

# Additional fields added here
DIRTY = 'dirty' # Dirty field tracks if this item has been modified
VALUE = 'Value'


class EEPROM:
    """ Class to handle (primary) calibration read/write direct to EEPROM
        Handles updating hash/checksum
        replaces MeterAPI in manual tests for modifying e.g. Plaque Calibration Value
        IDs of fields taken directly from S-RD-DOUT-00296

        Create an instance e.g. eeprom = EEPROM()
        To populate eeprom with values from instrument, use eeprom.read_ins_primary_cal
        Then, to modify any values, use eeprom.set
        Finally, to write back updated EEPROM, use eeprom.write_ins_primary_cal
    """

    def __init__(self):
        BaseTestCase.logging.info("EEPROM.__init__")
        self.fields = EEPROM_DEFINITION
        self.checksum = None
        for index, item in enumerate(self.fields):
            # Convert address hex strings to int
            self.fields[index][ADDRESS] = int(item[ADDRESS], 16)
            self.fields[index][VALUE] = self.determine_default(item)
            self.fields[index][DIRTY] = False
            if item[NAME]==PRIMARY_HASH:
                self.PRIMARY_DATA_LENGTH=item[ADDRESS]
        self.byte_data = bytearray(self.PRIMARY_DATA_LENGTH)

    @staticmethod
    def determine_default(item):
        """
        Parse the default value from EEPROM_DEFINITION to return initial value of parameters
        @param item: dict: EEPROM_DEFINITION item
        @return: default value to set, types vary
        """
        if item[DEFAULT_VALUE] is not None:
            val = item[DEFAULT_VALUE]
        else:
            val = ""
        if item[TYPE] in [FLOAT, 'double']:
            try:
                val = float(val)
            except ValueError:
                # GAS doc says some doubles are initialised to 0xffffffff which is wrong type
                # at least handle it for now with a value
                val = 0.0
        return val

    @staticmethod
    def read_ins_addr(addr):
        """
        Read a single unsigned int from instrument eeprom
        @param addr: int: EEPROM address to read
        @return: int: value read
        """
        log = BaseTestCase.wait_for_serial_output(OK_STATUS, wrapped_command='INS EEPROM_READ {}'.format(addr))
        match = re.search(r'value:0x([0-9a-fA-F]+)', log)
        assert match, "Did not get a hex value from EEPROM"
        return int(str(match.group(1)), 16)

    @staticmethod
    def as_str(data):
        if isinstance(data, int):
            return chr(data)
        else:
            return data

    def read_ins_addr_as_type(self, addr, datatype):
        """
        Read a value of a given type from instrument eeprom and return its value in python type
        @param addr: int: EEPROM address to start from
        @param datatype: str: EEPROM type, not python type. Currently supports UINT, FLOAT, STRING and HASH
        @return: value read from instrument, type may be str, bytearray, int or float
        """
        raw = self.read_ins_addr(addr)
        if datatype == UINT:
            return raw
        else:
            byte_data = struct.pack('I', raw)
            if datatype == FLOAT:
                return struct.unpack('f', byte_data)[0]
            elif datatype == STRING:
                val = ''
                while self.as_str(byte_data[0]) != "\x00":
                    val += self.as_str(byte_data[0])
                    if len(byte_data)==1:
                        addr += 4
                        raw = self.read_ins_addr(addr)
                        byte_data = struct.pack('I', raw)
                    else:
                        byte_data=byte_data[1:]
                return val
            elif datatype == HASH:
                sha = bytearray(byte_data)
                for _ in range(7):
                    addr += 4
                    raw = self.read_ins_addr(addr)
                    byte_data = bytearray(struct.pack('I', raw))
                    sha += byte_data
                self.checksum = sha
                return sha
            else:
                assert False, "Not yet supporting this datatype"

    def read_ins_primary_cal(self):
        """
        Read all parameters from instrument primary calibration EEPROM in to data structure
        They may then be accessed using get method
        @return: None
        """
        BaseTestCase.logging.info("Read primary calibration from Instrument")
        for index, item in enumerate(self.fields):
            val = self.read_ins_addr_as_type(item[ADDRESS], item[TYPE])
            if item[TYPE] == HASH:
                printable_val = self.ba_hex(val)
            else:
                printable_val = val
            BaseTestCase.logging.info("Read {} as {}".format(item[NAME], printable_val))
            self.fields[index][VALUE] = val
            self.fields[index][DIRTY] = False

            if item[NAME] == PRIMARY_HASH:
                break

    def write_ins_primary_cal(self):
        """
        Write changed parameters and checksum to EEPROM on instrument
        @return: None
        """
        BaseTestCase.logging.info("Write primary calibration to Instrument")
        self.checksum=self.update_byte_data_and_calculate_checksum()
        self.set(PRIMARY_HASH, self.checksum)
        # We needed to calculate the hash on the bytes NOT including the hash, but to write it back we need to include
        # the hash, so add 32 bytes for the hash
        self.byte_data+=bytearray(32)

        for index, item in enumerate(self.fields):
            if item[NAME] == PRIMARY_HASH:
                self.render_type_as_bytes(item)
            if item[DIRTY]:
                BaseTestCase.logging.info("Item {} has been changed, writing to EEPROM".format(item[NAME]))
                self.write_ins_item(item)
                self.fields[index][DIRTY] = False
            if item[NAME] == PRIMARY_HASH:
                break

    @staticmethod
    def write_ins_addr(addr, value, test_step=True):
        """
        Send command to instrument to write to EEPROM
        @param addr: int: address in eeprom to write
        @param value: int: (32-bit) value to write to address
        @param test_step: default True: passed to wait_for_serial_output
        @return: str: log
        """
        return BaseTestCase.wait_for_serial_output(OK_STATUS,
                                                   test_step=test_step,
                                                   error_condition="ERROR_DXRUNNER_CMD_NOT_ALLOWED_AT_CURRENT_STATE",
                                                   wrapped_command='INS EEPROM_WRITE {} {}'.format(addr, value))

    def write_ins_item(self, item):
        """
        Write a whole EEPROM item to instrument using as many word writes as needed.
        Assumes that whole EEPROM has already been rendered into self.byte_data
        """
        addr = item[ADDRESS]
        size = item[SIZE]
        while size > 0:
            val = struct.unpack('I', self.byte_data[addr:addr+4])[0]
            self.write_ins_addr(addr, val)
            addr+=4
            size-=4

    def render_type_as_bytes(self, item):
        """
        Render a single field into self.byte_data at correct location
        @param item: dict: entry from EEPROM_DEFINITION with value, type and address
        @return: None
        """
        val = item[VALUE]
        datatype = item[TYPE]
        addr = item[ADDRESS]
        if datatype == UINT:
            byte_data = bytearray(struct.pack('I', val))
        elif datatype == FLOAT:
            byte_data = bytearray(struct.pack('f', val))
        elif datatype == STRING:
            byte_data = bytearray(val, 'ascii')
        elif datatype == HASH:
            byte_data = val
        else:
            assert False, "Not yet supporting this datatype"
        for b in byte_data:
            self.byte_data[addr] = b
            addr += 1

    def update_byte_data_and_calculate_checksum(self):
        """
        Render all the field values into self.byte_data and return hash
        @return: bytearray: SHA256 digest/hash/checksum of primary calibration EEPROM
        """
        self.byte_data = bytearray(self.PRIMARY_DATA_LENGTH)
        for index, item in enumerate(self.fields):
            # Stop before Hash
            if item[NAME] == PRIMARY_HASH:
                break
            self.render_type_as_bytes(item)
        return bytearray(hashlib.sha256(self.byte_data).digest())

    @staticmethod
    def ba_hex(byte_array):
        """ Convert a bytearray to a hexadecimal string """
        val = ''
        for byte_data in byte_array:
            val += format(byte_data, 'X')
        return val

    def set(self, parameter, value):
        """
        Set a new value for the given parameter.
        NB this does not write to the instrument, once all changes are made then
           use write_ins_primary_cal to push to the instrument
        @param parameter: str: EEPROM parameter name, as per S-RD-DOUT-00296
        @param value: value to write to parameter (type is not checked)
        @return: None
        """
        for index, item in enumerate(self.fields):
            if item[NAME] == parameter:
                if item[VALUE] != value:
                    self.fields[index][VALUE] = value
                    self.fields[index][DIRTY] = True
                return
        assert False, "Could not find specified EEPROM parameter"

    def direct_set(self, parameter, value):
        """
        Set a new value for the given parameter.
        This writes immediately, just this value, will break checksums if they apply
        @param parameter: str: EEPROM parameter name, as per S-RD-DOUT-00296
        @param value: value to write to parameter (type is not checked)
        @return: None
        """
        for index, item in enumerate(self.fields):
            if item[NAME] == parameter:
                item[VALUE] = value
                self.fields[index][VALUE] = value
                self.byte_data = bytearray(item[ADDRESS] + item[SIZE])
                self.render_type_as_bytes(item)
                self.write_ins_item(item)
                return
        assert False, "Could not find specified EEPROM parameter"

    def get(self, parameter):
        """
        Returns the specified parameter from the data structure.
        NB Does not interrogate instrument. If you need values from instrument, run read_ins_primary_cal beforehand
        @param parameter: str: EEPROM parameter name, as per S-RD-DOUT-00296
        @return: value of given parameter
        """
        for index, item in enumerate(self.fields):
            if item[NAME] == parameter:
                return item[VALUE]
        assert False, "Could not find specified EEPROM parameter"

    def direct_get(self, parameter):
        """
        Returns the specified parameter from the data structure, directly
        @param parameter: str: EEPROM parameter name, as per S-RD-DOUT-00296
        @return: value of given parameter
        """
        for index, item in enumerate(self.fields):
            if item[NAME] == parameter:
                return self.read_ins_addr(item[ADDRESS])
        assert False, "Could not find specified EEPROM parameter"
