"""
Created on 1 Oct 2018

@author: NHO
"""
from __future__ import absolute_import
import os
import time

try:
    import serial
except ModuleNotFoundError:
    print("Raspberry Pi imports not found, assume we are running on a PC")

import threading
import traceback

from collections import OrderedDict

from framework.config.system import CONFIG
from framework.logger.logger import get_logger
from framework.helpers import helpers
import six

FILE_LOCATION=os.path.join( CONFIG.log_location, __name__+'.log' )
LOGGING=get_logger( __name__,
                     file_location=FILE_LOCATION )

BAUD_RATE=CONFIG.getint( 'SERIAL_COMMS', 'BAUD_RATE' )
PORT_TIMEOUT=CONFIG.getint( 'SERIAL_COMMS', 'PORT_TIMEOUT' )
# SERIAL_DEBUG = CONFIG.getboolean('SERIAL_COMMS', 'SERIAL_DEBUG')
COM_PORT=CONFIG.get( 'SERIAL_COMMS', 'DEVFILE_METER' )

CR=b'\r'
LF=b'\n'
BLANK=b''
COMMAND_START=b'\x02'
COMMAND_TERMINATOR=b'\x03'

ASSERT_ON_MID_LINE_PROMPT = False


class _ThreadedComms( threading.Thread ):
    """Threaded comms please use the thread safe interface functions provided"""


    def __init__( self ):
        super( _ThreadedComms, self ).__init__()
        self.reading=threading.Event()
        self.writing=threading.Event()
        self.read_complete_lines=threading.Event()
        self.buffer_mutex=threading.Lock()
        self.write_object=None
        self.read_buf=bytearray()
        self.buf=bytearray()
        LOGGING.info( 'Serial Instantiated' )
    
    
    @staticmethod
    def _main_thread_is_alive():
        for thread in threading.enumerate():
            if "MainThread" in thread.getName():
                if thread.is_alive():
                    return True
                else:
                    return False
        return False

    
    def run( self ):

        LOGGING.info( 'Serial Running' )
        self.read_complete_lines.set()
        port=_init_serial_port()
        if port is None:
            LOGGING.error('UUT Connection error')
            raise helpers.FreyaConnectError('Serial Port is not present')
        
        with port as serial_port:
            try:
                while not self.reading.is_set():
                    self._read_and_filter_serial_data( serial_port )
                    
                    if self.write_object is not None:
                        self.write_object.replace( LF, BLANK )
                        if not self.write_object.endswith(CR):
                            self.write_object+=CR
                        serial_port.write( self.ensure_encoded(self.write_object) )
                        serial_port.flush()
                        self.write_object=None
                        self.writing.set()
                    
                    if not self._main_thread_is_alive():
                        self.reading.set()
            except:
                LOGGING.error( "Serial Trapped Exception:\n{}".format( traceback.print_exc() ) )
                raise
            finally:
                LOGGING.debug( 'Serial thread stopping' )
                self.reading.set()

        LOGGING.debug( 'Serial thread stopped' )
    
    
    def _buf_object( self, _clear=True ):
        buffer_content=bytearray()
        self.buffer_mutex.acquire()
        buffer_content+=self.buf
        if _clear:
            self.buf=bytearray()
        self.buffer_mutex.release()
        return buffer_content
    
    
    """
        _strip_serial_prompt_from_mid_line_data takes a line of serial data
        and checks for a serial prompt in the middle of the line.
        
        If found, this method will remove the prompt to allow the 
    """
    def _strip_serial_prompt_from_mid_line_data(self, serial_data):
        serial_prompt = bytearray(b">>> ")
        lines = serial_data.split(LF)
        change_data = OrderedDict()
        
        # check in reverse, as we're going to add the serial prompt
        # back in after the line it's found on
        for idx, line in enumerate(lines[::-1]):
            offset = 0
            if line.startswith(serial_prompt):
                offset = 1
                
            loc = line[offset:].find(serial_prompt)
            if loc > 0:
                # found the prompt
                if ASSERT_ON_MID_LINE_PROMPT:
                    assert False, "POCBUG-641: Serial Prompt found in mid-line output!"
                else:
                    # Don't change the line directly, but save the required change and apply it later
                    change_data[len(lines) - (idx+1)] = line[:loc+offset] + line[loc+offset+len(serial_prompt):]
        
        if len(change_data) > 0:
            # Change the line and insert the serial_prompt after it
            for k, v in six.iteritems(change_data):
                lines[k] = v
                lines.insert(k+1, serial_prompt)
            
            # Re-check the serial data (in case it appeared more than once in a single line
            serial_data = self._strip_serial_prompt_from_mid_line_data(bytearray(LF).join(lines))
        
        return serial_data
        
    
    def _read_and_filter_serial_data( self, serial_port ):
        if serial_port.in_waiting:
            collate_buffer=serial_port.read( serial_port.in_waiting )
            if len( collate_buffer )>0:
                self.read_buf += collate_buffer
                if self.read_complete_lines.is_set():
                    if LF in self.read_buf:
                        two_parts = self.read_buf.rsplit(LF,1)
                        two_parts[0] = self._strip_serial_prompt_from_mid_line_data(two_parts[0])
                        
                        self.buffer_mutex.acquire()
                        self.buf+=two_parts[0]+LF
                        self.read_buf = two_parts[1]
                        self.buffer_mutex.release()
                else:
                    self.buffer_mutex.acquire()
                    self.buf+=self.read_buf
                    self.read_buf = bytearray()
                    self.buffer_mutex.release()
        else:
            # Free up CPU if no data just now
            time.sleep(0.01)

    @staticmethod
    def ensure_encoded(input_str):
        if isinstance(input_str, six.text_type):  # This checks for Unicode type in both Python 2 and 3
            if six.PY2:
                encoded_str = input_str.encode('utf-8')  # In Python 2, explicitly encode
            else:
                encoded_str = input_str  # In Python 3, it is already an encoded string
        else:
            encoded_str = input_str  # If not a Unicode string, leave it as is

        return encoded_str


def _init_serial_port(
        serial_port=COM_PORT,
        baudrate=BAUD_RATE,
        bytesize=serial.EIGHTBITS,
        parity=serial.PARITY_NONE,
        stopbits=serial.STOPBITS_ONE,
        timeout=PORT_TIMEOUT,
        xonxoff=False,
        rtscts=False,
        dsrdtr=False
 ):
    """serial.Serial port options passed through to library"""

    try:
        serial_object=serial.Serial( 
            port=serial_port,
            baudrate=baudrate,
            bytesize=bytesize,
            parity=parity,
            stopbits=stopbits,
            timeout=timeout,
            xonxoff=xonxoff,
            rtscts=rtscts,
            dsrdtr=dsrdtr
        )

    except serial.SerialException as exp:
        err='openSerialPort: {!s}'.format( exp )
        LOGGING.error( err )
        return None

    return serial_object
