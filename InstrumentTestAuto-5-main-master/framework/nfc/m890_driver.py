"""
Driver for idtronic M890 NFC module
Handles uart packets
"""
from __future__ import absolute_import

import time
from datetime import datetime, timedelta

KEY_LENGTH = 16
FREE_ACCESS_RIGHTS = 0x0EEEE  # // Free Access (0b1110) for: Read, Write, Read&Write, ChangeAccess.
WRITE_BLOCK_SIZE = 16
PAYLOAD_START = 4  # file payload starts after the 4 byte header

M890_ERROR_DETAIL = {
    0x01: "IO_TIMEOUT No reply received, e.g PICC removal",
    0x02: "INTEGRITY_ERROR Wrong CRC or parity detected",
    0x03: "COLLISION_ERROR A collision occurred",
    0x04: "BUFFER_OVERFLOW Attempt to write beyond buffer size",
    0x05: "FRAMING_ERROR Invalid frame format",
    0x06: "PROTOCOL_ERROR Received response violates protocol",
    0x07: "AUTH_ERROR Authentication error",
    0x08: "READ_WRITE_ERROR A Read or Write error occurred in RAM/ROM or Flash",
    0x09: "TEMPERATURE_ERROR The RC sensors signal over heating",
    0x0A: "RF_ERROR Error due to RF",
    0x0B: "INTERFACE_ERROR An Error occurred in RC communication",
    0x0C: "LENGTH_ERROR A length error occurred",
    0x0D: "RESOURCE_ERROR An resource error",
    0x0E: "TX_NAK_ERROR TX rejected sanely by the counterpart",
    0x0F: "RX_NAK_ERROR RX request Rejected sanely by the counterpart",
    0x10: "EXT_RF_ERROR Error due to External RF",
    0x11: "NOISE_ERROR EMVCo EMD Noise Error",
    0X12: "ABORTED Used when HAL Shutdown is called",
    0x7F: "INTERNAL_ERROR An Internal error occurred",
    0xAD: "AUTH_DELAY Authentication Delay",
    0x20: "UNKNOWN_CMD_TYPE Input command category is undefined",
    0x21: "UNKNOWN_CMD Input command is undefined",
    0x22: "PARAMETER_NOT_CORRECT Parameter is incomplete or invalid",
    0X00: "OPERATION_OK Successful operation",
    0X1C: "ILLEGAL_COMMAND_CODE Command code not supported",
    0X1E: "INTEGRITY_ERROR CRC or MAC does not match data",
    0X40: "NO_SUCH_KEY Invalid key number specified",
    0X7E: "LENGTH_ERROR Length of command string invalid",
    0X9D: "PERMISSION_DENIED Current configuration / Status does not allow the requested command",
    0X9E: "PARAMETER_ERROR Value of the parameter(s) invalid",
    0XA0: "APPLICATION_NOT_FOUND Requested AID not present on PICC",
    0XA1: "APPL_INTEGRITY_ERROR Unrecoverable error within application, application will be disabled",
    0XAE: "AUTHENTICATION_ERROR Current authentication status does not allow the requested command",
    0XAF: "ADDITIONAL_FRAME Additional data frame is expected to be sent",
    0XBE: "BOUNDARY_ERROR Attempt to read/write data from/to beyond the limits",
    0XC1: "PICC_INTEGRITY_ERROR Unrecoverable error within PICC, PICC will be disable",
    0XCA: "COMMAND_ABORTED Previous command was not fully completed",
    0XCD: "PICC_DISABLED_ERROR PICC was disabled by an unrecoverable error",
    0XCE: "COUNT_ERROR Number of Applications limited to 28, no additional CreateApplication possible",
    0XDE: "DUPLICATE_ERROR Creation of file/application failed because file/application with same number already exists",
    0XEE: "EEPROM_ERROR Could not complete NV-write operation due to loss of power, internal backup/rollback activated",
    0XF0: "FILE_NOT_FOUND Specified file number does not exist",
    0XF1: "FILE_INTEGRITY_ERROR Unrecoverable error within file, file will be disabled",
}


def hexbytes(x_bytearray):
    return ",".join([format(x_byte, "02x") for x_byte in bytearray(x_bytearray)])

class M890ErrorCodes:
    m890_OK = 0
    m890_COM_RESPONSE_TIMEOUT = 1
    m890_NACK = 2
    m890_UNRECOGNISED_RESPONSE = 3
    m890_INCORRECT_RESPONSE_SIZE = 4
    m890_XOR_CHECK_FAILED = 5
    m890_CMD_MISMATCH = 6
    m890_DATA_ERROR = 7

    names = {
        0: 'm890_OK',
        1: 'm890_COM_RESPONSE_TIMEOUT',
        2: 'm890_NACK',
        3: 'm890_UNRECOGNISED_RESPONSE',
        4: 'm890_INCORRECT_RESPONSE_SIZE',
        5: 'm890_XOR_CHECK_FAILED',
        6: 'm890_CMD_MISMATCH',
        7: 'm890_DATA_ERROR',
    }

class M890KeySettings:
    m890_key_default_allow_change = 0x0F    # See section 5.3.4 of Communication Protocol Doc. 
    m890_key_freeze_except_dir_read = 0xF2  # All keys frozen but allow directory access.
    m890_key_all_freeze = 0x00 

class M890CommunicationMode:
    m890_comms_plain = 0x00      # Plain communication, this is what is used on Freya
    m890_comms_plain_des = 0x01
    m890_comms_full_des = 0x02   

class M890LowlevelDriver:
    """
    driver class for the idtronic m890 module
    pass in function pointers on creation as follows (C# notation)
      void send_byte(byte tx_byte)
      bool read_byte(ref byte rx_byte)
      void clear_channel()
      void brw.print_debug_m890(string debugLineToPrint)
    """
   
    rx_buffer = bytearray()

    # Python 3 needs longer timeouts, but code has been optimised to always expect correct number of bytes
    # so these timeouts should now be very unusual
    m890_SHORT_RX_WAIT = 6500  # waits are in ms
    m890_LONG_RX_WAIT = 25000

    m890_BASE_MESSAGE_LENGTH = 5
    
    m890_ACK_HEADER = 0x50
    m890_NACK_HEADER = 0xF0

#---------------------------------------

    def __init__(self, serial_port, logger):
        self.serial_port =  serial_port     # connect the serial port interface
        self.logger = logger                  # connect the debug output interface

    # wrapper for the tx uart interface (delegate)
    def send_packet(self, bytes_to_send):
        self.logger.debug(">> {}".format(hexbytes(bytes_to_send)))
        self.serial_port.send_bytearray(bytes_to_send)

    # wrapper for the rx uart interface (delegate)
    def read_packet(self, expected_bytes, timeout_ms):
        rx_bytearray = bytearray()
        timeout = datetime.now() + timedelta(milliseconds = timeout_ms)
        while len(rx_bytearray)<expected_bytes or not expected_bytes:
            time.sleep(0.01) # Allow other threads (e.g. serial port) to run
            rx_bytearray += self.serial_port.read_single_bytearray()
            if len(rx_bytearray) >= 3:
                payload_length = (rx_bytearray[1] * 256) + rx_bytearray[2]
                expected_bytes = self.m890_BASE_MESSAGE_LENGTH + payload_length
                if datetime.now() > timeout:
                    self.logger.debug("NFC_TIMEOUT bytes read: {} target {} timeout {}".format(len(rx_bytearray), expected_bytes, timeout_ms))
                    break
        self.logger.debug("<< {}".format(hexbytes(rx_bytearray)))
        return rx_bytearray

#-----------------------------------------------

    def picc_action(self, command, tx_payload, expected_response_count, uart_timeout):
        # Tx packets must be passed in without the XOR checksum.  
        # Payload size bytes updated based on the current packet length. 
        # sample message {50, 00, 01, 21, 0A, 7A}
        #                  |   |   |   |   |   \----- XOR checksum
        #                  |   |   |   |   \--------- Payload (1 byte for this example)
        #                  |   |   |   \------------- Command
        #                  |   |   \----------------- Payload size (LSB)
        #                  |   \--------------------- Payload size (MSB) 
        #                  \------------------------- Header - always 0x50. 
        #
        # header
        tx_packet = bytearray()
        tx_packet.append(ord(b'\x50'))
        tx_packet.append(ord(b'\x00'))
        tx_packet.append(ord(b'\x00'))
        tx_packet.append(int( command))
        #
        # payload 
        for payload_byte in tx_payload:
            tx_packet.append(payload_byte)
        #
        # update the length field
        zero_payload_header_length = self.m890_BASE_MESSAGE_LENGTH - 1  # -1 as xor byte not added yet
        payload_length = len(tx_packet) - zero_payload_header_length
        tx_packet[1] = int((payload_length >> 8) & 0x0FF)
        tx_packet[2] = int(payload_length & 0x0FF)
        #
        # add the xor checksum
        xor_byte = self.xor_buffer(tx_packet)
        tx_packet.append(int( xor_byte))
        #
        # send to the uart
        self.send_packet(tx_packet)    # send packet to m890
        rx_packet = self.read_packet(expected_response_count, uart_timeout)
        #
        # get the response
        result = self.check_response(rx_packet, command, expected_response_count)
        return result, rx_packet


    @staticmethod
    def xor_buffer(tx_packet):
        result = 0
        i = 0
        while i < len(tx_packet):
            result = result ^ tx_packet[i]
            i += 1
        result = result & 0x0FF
        return result


    def check_response(self, rx_packet, expected_cmd, expected_length):
        # check the length of received packet is at least the minimum size
        if len(rx_packet) < self.m890_BASE_MESSAGE_LENGTH:
            self.logger.debug("IRS1")
            return M890ErrorCodes.m890_INCORRECT_RESPONSE_SIZE

        # check the header is an ACK
        first_byte = rx_packet[0]
        if first_byte != self.m890_ACK_HEADER:
            if first_byte == self.m890_NACK_HEADER:
                error_detail = rx_packet[4]
                self.logger.debug("NFC NACK, error code {} {}".format(hex(error_detail), M890_ERROR_DETAIL.get(error_detail, "???")))
                return M890ErrorCodes.m890_NACK
            return M890ErrorCodes.m890_UNRECOGNISED_RESPONSE

        # check the length of received packet is as expected
        if expected_length != 0:                  # ignore length checking if 0 is passed in.
            if expected_length != len(rx_packet):
                self.logger.debug("IRS2")
                return M890ErrorCodes.m890_INCORRECT_RESPONSE_SIZE

        # check the xor byte
        calc_xor = self.xor_buffer(rx_packet) # packet already has checksum byte, if correct then result of xor again should be 0
        if calc_xor != 0x00:
            return M890ErrorCodes.m890_XOR_CHECK_FAILED
            
        # check if the length indicator is correct
        length_indicator = ((rx_packet[1] & 0x0ff) << 8)  # get msb
        length_indicator += (rx_packet[2] & 0x0ff)        # add lsb
        if length_indicator != (len(rx_packet) - self.m890_BASE_MESSAGE_LENGTH):
            self.logger.debug("IRS3")
            return M890ErrorCodes.m890_INCORRECT_RESPONSE_SIZE
        
        # check the response command is as expected.
        if rx_packet[3] != expected_cmd:
            return M890ErrorCodes.m890_CMD_MISMATCH
        
        # to get here packet passed all checks so probably ok.
        return M890ErrorCodes.m890_OK


    def nfc_reset(self):
        cmd = 0x21
        expected_response_count = 5
        timeout = self.m890_LONG_RX_WAIT                
        # payload 
        payload = bytearray()
        payload.append(ord(b'\x0A'))
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result


    def nfc_halt(self):
        cmd = 0x0A
        expected_response_count = 6
        timeout = self.m890_LONG_RX_WAIT
        # payload 
        payload = bytearray()
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result

    def nfc_reader_version(self):
        cmd = 0x04
        expected_response_count = 0
        timeout = self.m890_LONG_RX_WAIT
        # payload
        payload = bytearray()
        # send command
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result

    def nfc_reader_uid(self):
        cmd = 0x05
        expected_response_count = 0
        timeout = self.m890_LONG_RX_WAIT
        # payload
        payload = bytearray()
        # send command
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result

    def nfc_set_beeps(self, ticks, repeats):
        cmd = 0x02
        expected_response_count = 5
        timeout = self.m890_LONG_RX_WAIT
        # payload
        payload = bytearray()
        payload.append(ticks)
        payload.append(repeats)
        # send command
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result


    def nfc_picc_activate(self):
        cmd = 0x22
        expected_response_count = 16
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(ord(b'\x00'))   # no reset ?
        payload.append(ord(b'\x52'))   # required code All
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result


    def nfc_picc_rats(self):
        cmd = 0x2A
        expected_response_count = 11
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result


    def nfc_picc_authenticate(self, key):    
        cmd = 0x81
        expected_response_count = 5
        timeout = self.m890_SHORT_RX_WAIT
        
        if len(key) == 0:
            key = bytearray()
            i = 0
            while i < 16:
                key.append(ord(b'\x00'))
                i += 1
            # loop
        # null key
        
        # payload 
        payload = bytearray() 
        payload.append(ord(b'\x00'))  # 0x00 = key ID 0
        for key_byte in key:
            payload.append(key_byte)
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result

    
    def nfc_picc_select_app(self, app_id):
        cmd = 0x89
        expected_response_count = 5
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(app_id & 0x0FF)
        payload.append((app_id >> 8) & 0x0FF)
        payload.append((app_id >> 16) & 0x0FF)
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result    

    
    def nfc_picc_change_key(self, key_number, key_settings, new_key, old_key):
        cmd = 0x83
        expected_response_count = 5
        timeout = self.m890_LONG_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(key_number)
        payload.append(key_settings)

        # add keys to payload 
        if len(new_key) != KEY_LENGTH:
            return  M890ErrorCodes.m890_DATA_ERROR
        if len(old_key) != KEY_LENGTH:
            return  M890ErrorCodes.m890_DATA_ERROR
        for key_byte in new_key:
            payload.append(key_byte)
        for key_byte in old_key:
            payload.append(key_byte)
                        
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result    


    def nfc_picc_change_key_settings(self, key_settings):
        cmd = 0x84
        expected_response_count = 5
        timeout = self.m890_LONG_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(key_settings)
                        
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        return result        

    def nfc_picc_get_key_settings(self):
        cmd = 0x82
        expected_response_count = 7
        timeout = self.m890_LONG_RX_WAIT
        # payload 
        payload = bytearray()
                        
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        
        key_settings = 0
        number_of_keys = 0
        if result == M890ErrorCodes.m890_OK:
            key_settings = self.rx_buffer[4]
            number_of_keys = self.rx_buffer[5]        
        return result, key_settings, number_of_keys 

    def nfc_picc_get_file_settings(self, file_id):
        cmd = 0x8D
        expected_response_count = 0
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(file_id)
                        
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)
        
        retrieved_file_size = 0
        if result == M890ErrorCodes.m890_OK:
            retrieved_file_size = (int(self.rx_buffer[10]) << 8) + (int(self.rx_buffer[9]))
        return result, retrieved_file_size


    def nfc_picc_change_file_settings(self, file_id, communication_mode, access_rights):
        cmd = 0x8e
        expected_response_count = 0
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(file_id)
        payload.append(communication_mode)
        payload.append(access_rights & 0x0FF)
        payload.append((access_rights >> 8) & 0x0FF)
                        
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)

        return result


    def nfc_picc_create_app(self, app_id):
        cmd = 0x86
        expected_response_count = 0
        timeout = self.m890_LONG_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(app_id & 0x0FF)        # lsbyte of app id
        payload.append((app_id>>8)  & 0x0FF)
        payload.append((app_id>>16) & 0x0FF)  # msbyte of app id
        payload.append(0x0F) #//const byte APP_KEY_SETTINGS = 0x0F; // the Application Master Key Settings as defined in PICC_MF3_CHANGEKEYSET
        payload.append(0x01) #//const byte APP_KEY_QUANTITY = 0x01; // defines how many keys can be stored within the application for cryptographic purposes.
        
        # send command
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)

        return result


    def nfc_picc_create_file_container(self, file_id, file_size):
        cmd = 0x8F
        expected_response_count = 0
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(file_id)        # lsbyte of app id
        payload.append(0x00) #// COMMUNICATION_ENCRYPTION_MODE, 0 = Plain communication. 
        
        payload.append(FREE_ACCESS_RIGHTS  & 0x0FF)
        payload.append((FREE_ACCESS_RIGHTS>>8)  & 0x0FF)  
        
        payload.append(file_size & 0x0FF)  
        payload.append((file_size>>8) & 0x0FF)  
                               
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)

        return result
 

    def nfc_picc_write_file_datablock(self, file_id, start_position, write_length, file_data_block):
        cmd = 0x96
        expected_response_count = 5
        timeout = self.m890_LONG_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(file_id)        # lsbyte of app id
        payload.append(start_position & 0x0FF)
        payload.append((start_position>>8) & 0x0FF)
        payload.append(write_length & 0x0FF)
        payload.append((write_length>>8) & 0x0FF)

        if len(file_data_block) != write_length:     # if the write length doesn't match the data block size
            return M890ErrorCodes.m890_DATA_ERROR    # throw an error.
            
        for data_byte in file_data_block:
            payload.append(data_byte)
                               
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)        
        return result 


    def nfc_make_file(self, file_id, write_length, file_data):
        response = self.nfc_picc_create_file_container(file_id, write_length)
        if response != M890ErrorCodes.m890_OK:
            return response            
        time.sleep(2)   # wait 2 seconds
               
        write_pointer = 0
        while write_pointer < write_length:
            bytes_to_write = len(file_data) - write_pointer  # work out how many bytes left to write
            if bytes_to_write >= WRITE_BLOCK_SIZE:         # if the number of bytes left is greater than the write block size
                bytes_to_write = WRITE_BLOCK_SIZE            # then use the block size

            data_block = file_data[write_pointer:(write_pointer+bytes_to_write)]
            result = self.nfc_picc_write_file_datablock(file_id, write_pointer, bytes_to_write, data_block)
            if result != M890ErrorCodes.m890_OK:        # if write failed
                return result                               # return early with error
            write_pointer += WRITE_BLOCK_SIZE               # increment the pointer & loop
        
        return M890ErrorCodes.m890_OK

        
    def nfc_picc_read_file_datablock(self, file_id, start_position, read_length):
        cmd = 0x95
        expected_response_count = self.m890_BASE_MESSAGE_LENGTH + read_length  # response includes bytes read, so length is dynamic based on number of bytes requested.
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
        payload.append(file_id)        # lsbyte of app id
        payload.append(start_position & 0x0FF)
        payload.append((start_position>>8) & 0x0FF)
        payload.append(read_length & 0x0FF)
        payload.append((read_length>>8) & 0x0FF)
                               
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)

        payload_end = len(self.rx_buffer) - 1  # but also ignore the one byte XOR checksum at the end
        file_data_block = self.rx_buffer[PAYLOAD_START:payload_end]

        return result, file_data_block


    def m890_picc_format(self):
        cmd = 0x8A
        expected_response_count = 5  
        timeout = self.m890_SHORT_RX_WAIT
        # payload 
        payload = bytearray()
                               
        # send command 
        result, self.rx_buffer = self.picc_action(cmd, payload, expected_response_count, timeout)

        return result
       

