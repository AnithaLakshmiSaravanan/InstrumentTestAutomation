'''
Created on 21 May 2018

@author: jgf


This module is a thread safe serial reader for the Raspberry Pi Test system.


The available interface to the framework is supplied by 
the following functions:

    start_serial
    
    send_command
    
    get_buffer
    
    cleanup_serial_thread

    is_serial_active
    
It is not intended that the _ThreadedComms class is used directly


'''

from __future__ import absolute_import
import os
import threading

from framework.config.system import CONFIG
from framework.logger.logger import get_logger
from framework.comms.serial_comms_process import _ThreadedComms

FILE_LOCATION=os.path.join( CONFIG.log_location, __name__+'.log' )
LOGGING=get_logger( __name__, file_location=FILE_LOCATION )

NL=b'\n'
BLANK=b''
COMMAND_START=b'\x02'
COMMAND_TERMINATOR=b'\x03'

STARTUP_COMPLETED_STRING=CONFIG.get( 'DEFAULTS', 'STARTUP_COMPLETED_STRING' )



def start_serial():
    '''start serial method used by BaseTestCase'''
    LOGGING.info( 'start_serial called' )
    _thread=_get_serial()
    if _thread:
        _ensure_comms_thread_is_alive(_thread)

        return _thread


def set_data_mode_parsed(mode=True):
    '''By default the serial driver returns only complete lines
       bounded by CR.
       
       This method changes state so that get_buffer will return
       all data regardless whether there is a CR or not'''
    _thread = _get_serial()
    if _thread:
        if not _thread.is_alive():
            _ensure_comms_thread_is_alive(_thread)
        
        if mode:
            _thread.read_complete_lines.set()
        else:
            _thread.read_complete_lines.clear()
    else:
        LOGGING.warn( ' *** Unable to return serial buffer' )


def send_command( write_object ):
    '''used as serial write interface returns buffer

        :param str write_object: command to send to device

        :return str buffer: returns the buffer *without* resetting it 

    '''

    if isinstance(write_object, str):
        write_object = bytearray(write_object, 'utf-8')
    _buf=BLANK
    _thread=_get_comms_thread()

    if _thread:
        if not _thread.reading.is_set():
            LOGGING.debug( 'Cleared write event' )
            _thread.writing.clear()
            _thread.write_object=write_object
            _thread.writing.wait()
            LOGGING.debug( 'write event set' )
            
            return get_buffer( False )
        else:
            LOGGING.warn( ' *** There is no serial thread' )



def get_buffer( clear=True ):
    '''default method for getting the serial buffer and clearing it.

        :param bool clear: clear the data from the buffer on read

    '''
    _thread=_get_serial()
    if _thread:
        if _thread.is_alive():
            return _clean_log( _thread._buf_object( clear ) )
        else:
            _ensure_comms_thread_is_alive(_thread)
    else:
        LOGGING.warn( ' *** Unable to return serial buffer' )



def cleanup_serial_thread():
    '''Cleanup Camera thread method used by BaseTestCase'''

    _thread=_get_comms_thread()
    LOGGING.debug( 'Cleaning up serial thread' )
    if _thread:
        _thread.reading.set()
        LOGGING.debug( 'Cleaning up serial thread joining' )
        _thread.join()
        LOGGING.debug( 'Cleaning up serial thread end join' )
    else:
        LOGGING.debug( 'Cleaning up serial thread had no thread to clean' )



def _clean_log( obj ):

    obj=obj.replace( COMMAND_START, BLANK )
    obj=obj.replace( COMMAND_TERMINATOR, BLANK )

    if not len( obj.replace( NL, BLANK ) )==0:
        return obj.decode('utf-8', 'ignore')
    else:
        return None



# private methods for thread safe
def _get_comms_thread():
    thread_count=0
    _thread=False
    for _thread in threading.enumerate():
        if 'ThreadedComms' in str( _thread ):
            thread_count+=1
            return_thread=_thread

    if thread_count==1:
        return return_thread
    elif thread_count>1:
        LOGGING.warn( 'Multiple Serial Threads' )

    return False

def is_serial_active():
    return _get_comms_thread() is not False

def _get_serial():
    #     LOGGING.info('_get_serial, ')
    _thread=_get_comms_thread()
    if _thread:
        if not _thread.reading.is_set():
            return _thread
        else:
            LOGGING.warn( 
                'Opening thread whilst one is closing, always use cleanup_serial_thread' )
            _thread.join()
    
    LOGGING.info("_get_serial didn't find an existing thread:")
    return _ThreadedComms()


def _ensure_comms_thread_is_alive(_thread):
    try:
        _thread.start()
    except RuntimeError as e:
        LOGGING.warning( e )
