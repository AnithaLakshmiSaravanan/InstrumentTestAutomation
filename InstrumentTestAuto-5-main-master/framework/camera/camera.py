'''
Created on 10 May 2018

@author: jgf

None of the methods here are to be used by tests directly BaseTestCase provides

the interface for this module.
'''

from __future__ import absolute_import
import os
import threading

from framework.config.system import CONFIG
from framework.logger.logger import get_logger

FILE_LOCATION=os.path.join( CONFIG.log_location, __name__+'.log' )
LOGGING=get_logger(
    __name__,
    file_location=FILE_LOCATION )

# ..todo: sort these to config as required
BUFFER_LENGTH=30
CAMERA_RESOLUTION='720p'
VIDEO_FORMAT='h264'
DEFAULT_FILE_NAME='/tmp/default_name.'
CAMERA_ISO=100
METER_MODE='spot'
INITIAL_CONSOLE=''
RECORD_SECONDS_ON_FAIL=2
DEFAULT_ROTATION=-90



class RingBuffer( threading.Thread ):

    '''RingBuffer video recording for test fails or errors

        This class should not be used directly, the BaseTestCase provides the

        abstracted interface for use.

        Tests should call:

            self.start_recording('test_name')

        A verdict can be sent using the pattern bellow:

            assert verdict, 'test fail message'


    '''


    def __init__( self ):
        super( RingBuffer, self ).__init__()
        LOGGING.info( 'Camera Instatiated' )
        self.test_running=True
        self.verdict=True
        self.test_name=DEFAULT_FILE_NAME
        self.console=INITIAL_CONSOLE
        self.stream=None
        self.last_console=''
        self.console_error=''


    def _main_thread_is_alive( self ):
        for thread in threading.enumerate():
            if "MainThread" in thread.getName():
                if thread.is_alive():
                    return True
                else:
                    return False
        return False


    def run( self ):
        LOGGING.debug( 'Camera Running' )

        try:
            # pylint: disable=E0602
            with picamera.PiCamera() as camera:
                stream=picamera.PiCameraCircularIO(
                    camera, seconds=BUFFER_LENGTH )
                camera.resolution=CAMERA_RESOLUTION
                camera.iso=CAMERA_ISO
                camera.meter_mode=METER_MODE
                camera.rotation=DEFAULT_ROTATION
                camera.start_recording( stream, format=VIDEO_FORMAT )

                try:

                    while self.test_running:
                        msg='console: {!s}'.format( self.console )
                        LOGGING.debug( msg )
                        if len( self.console )>0:

                            if self.console!=self.last_console:

                                if len( self.last_console )>0:
                                    out_msg="{!s}:   {!s}".format(
                                        self.last_console, self.console )
                                else:
                                    out_msg=self.console

                                camera.annotate_text=out_msg
                                self.last_console=self.console

                        camera.wait_recording( 1 )

                        if not self.verdict:
                            camera.annotate_text=self.console_error
                            camera.wait_recording( RECORD_SECONDS_ON_FAIL )
                            LOGGING.debug( 'Test Failed!' )

                            file_name=os.path.join(
                                CONFIG.log_location,
                                self.test_name+'.'+self.format
                            )

                            stream.copy_to(
                                file_name, seconds=self.buffer_length )
                            break

                        if not self._main_thread_is_alive():
                            self.test_running=False
                finally:
                    camera.stop_recording()
        # pylint: disable=E0602
        except picamera.PiCameraError:
            LOGGING.info(
                'Camera is NOT configured. No recording is being made' )


'''
The below interface ensures only one instance of RingBuffer thread is running 
only '_get_recording' creates a new RingBuffer object.

All others look for exsisting object and either action on it or do nothing.
'''



def start_video_recording( test_name ):
    '''start recording method used by BaseTestCase'''
    cam_thread=_get_recording()
    cam_thread.test_name=test_name
    if cam_thread:
        try:
            cam_thread.start()
        except RuntimeError:
            pass



def anotate_video( anotation ):
    '''Anotate video method used by BaseTestCase'''
    cam_thread=_get_camera_thread()
    if isinstance( cam_thread, RingBuffer ):
        cam_thread.console=anotation



def abort_test( msg ):
    '''Framework test abort'''

    cam_thread=_get_camera_thread()

    if isinstance( cam_thread, RingBuffer ):
        cam_thread.console_error=msg
        cam_thread.verdict=False



def verify_test( verdict ):
    '''Verify test method used by BaseTestCase

        :param bool verdict: Test result boolean

        :return bool verdict: pass verdict back to BaseTestCase

    '''
    cam_thread=_get_camera_thread()
    if cam_thread and not verdict:
        cam_thread.verdict=verdict
    else:
        cleanup_camera_thread()
    return verdict



def cleanup_camera_thread():
    '''Cleanup Camera thread method used by BaseTestCase'''
    cam_thread=_get_camera_thread()
    if isinstance( cam_thread, RingBuffer ):
        cam_thread.test_running=False
        cam_thread.join()



def _get_camera_thread():
    for cam_thread in threading.enumerate():
        if 'RingBuffer' in str( cam_thread ):
            return cam_thread
    return None



def _get_recording():
    cam_thread=_get_camera_thread()
    if isinstance( cam_thread, RingBuffer ):
        return cam_thread

    return RingBuffer()
