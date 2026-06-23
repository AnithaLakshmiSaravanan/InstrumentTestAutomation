from __future__ import absolute_import
import re
from typing import Any, Dict

import numpy

from framework.application.application import spectrometer_scan_measurement
from framework.immuno.base_test_immuno import REGEXP_WAVELENGTHS, BaseTestImmuno
from framework.immuno.immuno_constants import SPATIAL_SCAN, SPSC_COMMAND_COMPLETE, SPECTRO_DRY_SCAN, \
    ERROR_SPECTRO_COMMAND


DEFAULT_BEGIN_POSITION = 0  # V5P2-SSYSREQ-15185
DEFAULT_NUM_POSITIONS = 100  # V5P2-SSYSREQ-15183
DEFAULT_STEP_SIZE = 10  # V5P2-SSYSREQ-15196
DEFAULT_SPECTRA_PER_POSITION = 3  # V5P2-SSYSREQ-15193
DEFAULT_DUMMY_SCANS = 0
DEFAULT_INTEGRATION_TIMES = (50000.0, 25000.0, 5000.0)  # V5P2-SSYSREQ-15199
DEFAULT_EXCITATION_MODE = 3  # V5P2-SSYSREQ-15204
DEFAULT_PRE_EXCITATION = 20  # V5P2-SSYSREQ-15201
DEFAULT_EXCITATION = 100  # V5P2-SSYSREQ-15203
DEFAULT_MIN_WAVELENGTH = 515.0  # V5P2-SSYSREQ-15205
DEFAULT_MAX_WAVELENGTH = 530.0  # V5P2-SSYSREQ-15206


class BaseTestSpectrometer(BaseTestImmuno):

    scans = list()

    def setup(self):
        super(BaseTestSpectrometer, self).setup()
        self.scans = list()

    def spsc_scan_and_store_data(self, channel, scan_type, step_size='', num_of_spectra_per_pos='',
                                 highToLowIntegrationTimes='', numberOfDummyScans=''):
        scan_info = ScanInfo(channel, scan_type)

        scan_log = self.scan_spectrometer_channel(channel, scan_type, step_size=step_size,
                                                  num_of_spectra_per_pos=num_of_spectra_per_pos,
                                                  wait_for=SPSC_COMMAND_COMPLETE,
                                                  high_to_low_integration_times=highToLowIntegrationTimes,
                                                  number_of_dummy_scans=numberOfDummyScans)
        spdg_log = self.get_spdg_raw_output(channel, scan_type, SPATIAL_SCAN)

        scan_info.save_scan_info(scan_log, spdg_log)

        self.scans.append(scan_info)

    def ssc_scan_and_store_data(self, channel=0, scan_type=SPECTRO_DRY_SCAN, start_position='', step_size='',
                                num_of_positions='', num_of_spectra_per_pos=''):
        scan_info = ScanInfo(channel, scan_type)

        ssc_cmd = spectrometer_scan_measurement(start_position=start_position, step_size=step_size,
                                                number_of_positions=num_of_positions,
                                                spectra_per_position=num_of_spectra_per_pos)
        scan_log = self.wait_for_serial_output(SPSC_COMMAND_COMPLETE, wrapped_command=ssc_cmd, test_step=True,
                                               timeout=120, error_condition=ERROR_SPECTRO_COMMAND)

        spdg_log = self.get_spdg_raw_output(channel, scan_type, SPATIAL_SCAN)

        scan_info.save_scan_info(scan_log, spdg_log)

        self.scans.append(scan_info)


class ScanInfo(object):
    """
    Class to hold all information about a spatial spectrometer scan, as output by the scan commands (e.g. SPSC, SSC)
    and SPDG command.
    Due to limitation in wavelength output, only the wavelengths defined for scan index 0 are provided. See POC-19523
    Dictionaries have the following keys:
    _results = {
        'numberOfSpectraAcquired': 10,
        'beginPosition': 1000,
        'numberOfSteps': 10,
        'stepSize': 100,
        'stepRatePerSecond': 1000,
        'numberOfSpectraPerPosition': 1,
        'highToLowIntegrationTimes': 1,
        'numberOfDummyScans': 0,
        'darkMeasurements': 1
        }
    measurement = {
        'dataIndex': 7,
        'integrationTimeUs': 50000.000000,
        'delayTimeUs': 20,
        'excitationTimeUs': 100,
        'excitationMode': 3,
        'numberPixels': 8,
        'windowStartWavelength': 515.409492,
        'pixelData': [107.9134, 162.6093, 205.4790, 209.9138, 251.3052, 215.8269, 233.5660, 208.4355],
        'averageCount': 1
    }
    """
    def __init__(self, channel=None, scan_type=None):
        self._channel = channel  # index of channel scan was performed in
        self._scan_type = scan_type  # dry(0) or wet(1) scan
        self._results = dict()  # Spectrometer scan Results from console output
        self._measurements = list()  # measurements as printed by SPDG command
        self._wavelengths = list()  # list of floats, wavelengths that were measured for first scan per position

    @property
    def num_spectra_acquired(self):
        """
        @return: int: total number of spectra acquired by the scans
        """
        return self._results['numberOfSpectraAcquired']

    @property
    def begin_position(self):
        """
        @return: int: first position scanned, in steps
        """
        return self._results['beginPosition']

    @property
    def number_steps(self):
        """
        @return: int: number of steps taken
        """
        return self._results['numberOfSteps']

    @property
    def step_size(self):
        """
        @return: int: step size
        """
        return self._results['stepSize']

    @property
    def spectra_per_position(self):
        """
        @return: int: number of spectra measured at each position (1-3)
        """
        return self._results['numberOfSpectraPerPosition']

    @property
    def dark_measurements(self):
        """
        @return: int: number of dark measurements that were performed
        """
        return self._results['darkMeasurements']

    @property
    def dummy_scans(self):
        """
        @return: int: number of dummy scans to perform.  note there don't seem to be requirements for this.
        """
        return self._results['numberOfDummyScans']

    @property
    def all_wavelengths(self):
        """
        @return: list of float: all wavelengths printed when the SPDG command is called. currently includes wavelengths
        between min and max (inclusive) for scan index 0. see POC-19523. see SPDGData class if you need all wavelengths
        """
        return self._wavelengths

    @all_wavelengths.setter
    def all_wavelengths(self, wavelengths):
        """
        @param wavelengths: list of floats: wavelengths for measurements
        """
        self._wavelengths = wavelengths

    @property
    def start_wavelength(self):
        return self._wavelengths[0]

    @property
    def end_wavelength(self):
        return self._wavelengths[-1]

    def append_measurement(self, measurement):
        """
        add a measurement to the list. a measurement represents a line of SPDG output.
        @param measurement: dict: measurement as below:
        {
            'dataIndex': 7,
            'integrationTimeUs': 50000.000000,
            'delayTimeUs': 20,
            'excitationTimeUs': 100,
            'excitationMode': 3,
            'numberPixels': 8,
            'windowStartWavelength': 515.409492,
            'pixelData': [107.9134, 162.6093, 205.4790, 209.9138, 251.3052, 215.8269, 233.5660, 208.4355],
            'averageCount': 1
        }
        """
        self._measurements.append(measurement)

    @property
    def integration_times(self):
        """
        @return: list(float): list of integration times used for scans at each position. maximum 3 integration times.
        """
        return [float(self._measurements[i]['integrationTimeUs']) for i in range(0, self.spectra_per_position)]

    @property
    def excitation_modes(self):
        """
        @return: list(int): list of excitation modes used for scans at each position. maximum 3 excitation modes.
        """
        return [float(self._measurements[i]['excitationMode']) for i in range(0, self.spectra_per_position)]

    @property
    def excitation_times(self):
        """
        @return: list(float): list of excitation times used for scans at each position. maximum 3 excitation times.
        """
        return [float(self._measurements[i]['excitationTimeUs']) for i in range(0, self.spectra_per_position)]

    @property
    def delay_times(self):
        """
        @return: list of float: list of delay times used for scans at each position. maximum 3 delay times.
        """
        return [float(self._measurements[i]['delayTimeUs']) for i in range(0, self.spectra_per_position)]

    @property
    def start_wavelengths(self):
        """
        @return: list of float: list of start wavelengths used for scans at each position. maximum 3 start wavelengths.
        """
        return [float(self._measurements[i]['windowStartWavelength']) for i in range(0, self.spectra_per_position)]

    @property
    def positions(self):
        """
        @return: list of int: list of positions the spectrometer took measurements at
        """
        return [int(step * self.step_size + self.begin_position) for step in range(0, self.number_steps)]

    def save_spectro_scan_results(self, spectro_scan_log):
        """
        Given the serial log after a spectrometer scan command, extract the results values to class variables
        Log output example:
            Spectrometer scan Results

              numberOfSpectraAcquired       =  66
              beginPosition                 =  3500
              numberOfSteps                 =  66
              stepSize                      =  10
                ...
        Stored as:
            results = {
                'numberOfSpectraAcquired': 66,
                'beginPosition': 3500,
                'numberOfSteps': 66,
                'stepSize': 10,
                'stepRatePerSecond': 1000,
                'numberOfSpectraPerPosition': 1,
                'highToLowIntegrationTimes': 1,
                'numberOfDummyScans': 0,
                'darkMeasurements': 1
            }
        @param spectro_scan_log: str: log with spectro scan information after command (SSC, SPSC etc.)
        @return: None
        """
        SCAN_RESULTS_PATTERN = r"\s+(?P<key>\w+\s+=\s+)(?P<value>-?\d+)"
        matches = re.findall(SCAN_RESULTS_PATTERN, str(spectro_scan_log))
        matches = [(match[0][:-3].strip(), int(match[1])) for match in matches]

        self._results = dict(matches[:-1])  # last match is a duplicate, ignore
        self._results['darkMeasurements'] = spectro_scan_log.count("SPECTROMETER: DARK MEAS COMPLETE")

    def save_spdg_measurements(self, spdg_output):
        """
        Given log from SPDG command, store each line as a measurement dictionary
        @param spdg_output: str: serial output after running the SPDG command
        @return: None

        measurement = {
            'dataIndex': 7,
            'integrationTimeUs': 50000.000000,
            'delayTimeUs': 20,
            'excitationTimeUs': 100,
            'excitationMode': 3,
            'numberPixels': 8,
            'windowStartWavelength': 515.409492,
            'pixelData': [107.9134, 162.6093, 205.4790, 209.9138, 251.3052, 215.8269, 233.5660, 208.4355],
            'averageCount': 1
        }
        """
        REGEXP_VALS = r"(\w+)=([^,\s]+)"
        REGEXP_PIXELS = r"pixelData: \[(.*)\]"
        log_lines = spdg_output.split(', }}')
        for line in log_lines:
            if "XMSG_SPECTRO_PRINT" in line:
                matches = re.findall(REGEXP_VALS, line)
                BaseTestImmuno.logging.info("*** SpectroData extract lines vals match: {}".format(matches))
                pixel_match = re.search(REGEXP_PIXELS, line)
                BaseTestImmuno.logging.info("*** SpectroData extract lines pxl match: {}".format(pixel_match.groups(1)))
                pixel_data = pixel_match.group(1).split(', ')
                scan_line: Dict[str, Any] = {'pixelData': [float(pxl) for pxl in pixel_data]}
                for group in matches:
                    scan_line[group[0]] = float(group[1])
                self._measurements.append(scan_line)

    def save_spdg_wavelengths(self, spdg_log):
        """
        Extract the wavelengths from an SPDG log.  Note the SPDG will only print the wavelengths set for scan index 0.
        If SSCPARAM has been called more than once, and different wavelengths are set, SPDG will NOT give us the
        wavelengths used for the second and third measurements at each position. See POC-19523
        @param spdg_log: str: serial output after running the SPDG command
        @return: None
        """
        match = re.search(REGEXP_WAVELENGTHS, spdg_log)
        assert match, "Could not find wavelengths in SPDG log"

        self._wavelengths = [float(x) for x in match.group(1).split(', ')]

    def save_scan_info(self, scan_log, spdg_log):
        """
        Given serial console logs from a spectrometer scan and SPDG command, store their information in this object
        @param scan_log: str: serial output after running a spectrometer scan command e.g. SPSC
        @param spdg_log: str: serial output after running the SPDG command
        @return: None
        """
        self.save_spectro_scan_results(scan_log)
        self.save_spdg_wavelengths(spdg_log)
        self.save_spdg_measurements(spdg_log)

    def find_closest_wavelength(self, target):
        """
        Find the actual wavelength that was measured given a wavelength of interest
        """
        return min(self._wavelengths, key=lambda x: abs(x - target))

    def get_measurements_by_position(self, integration_time=DEFAULT_INTEGRATION_TIMES[0]):
        """
        Return a set of data where each row is a single location, multiple wavelengths
        @return: list of lists(float) with measurement data for provided integration time
        """
        return [measurement['pixelData'] for measurement in self._measurements
                if float(measurement['integrationTimeUs']) == integration_time]

    def get_measurements_by_wavelength(self, integration_time=DEFAULT_INTEGRATION_TIMES[0]):
        """
        Return a set of data akin to MeterAPI data tab for the given integration time
        @param integration_time: optional float: integration time to return data for
        @return: list of lists of floats: measurement data by wavelength
        """
        measurements = self.get_measurements_by_position(integration_time)
        return numpy.array(measurements).transpose()

    def get_measurements_for_wavelength(self, wavelength, integration_time=DEFAULT_INTEGRATION_TIMES[0]):
        """
        Return list of measurements per position for the given wavelength
        @param wavelength: the wavelength (nearest match) to get the measurements for.
        @param integration_time: optional float: integration time to get the measurements for. Default is 50ms.
        @return: list of float: measurements at each position for provided wavelength and integration time.
        """
        actual_wavelength = self.find_closest_wavelength(wavelength)
        wl_index = self.all_wavelengths.index(actual_wavelength)

        return self.get_measurements_by_wavelength(integration_time)[wl_index]

    def get_measurement_subset(self, wavelength, start_position, end_position,
                               integration_time=DEFAULT_INTEGRATION_TIMES[0]):
        """
        Return list of measurements per position for the given wavelength, start position and end position.
        @param wavelength: the wavelength (nearest match) to get the measurements for.
        @param start_position: int: start position to get data for.
        @param end_position: int: end position to get data for.
        @param integration_time: optional float: integration time to get the measurements for. Default is 50ms.
        @return: list of float: measurements at each position for provided wavelength and integration time.
        """
        start_index = self.positions.index(start_position)
        end_index = self.positions.index(end_position)
        measurements = self.get_measurements_for_wavelength(wavelength, integration_time)

        return measurements[start_index:end_index + 1]
