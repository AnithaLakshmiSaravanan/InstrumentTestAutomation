'''
Created on 24 Feb 2022

@author: NickHolt
'''
from __future__ import absolute_import
import re
import sys
from ast import literal_eval
from math import log10

import numpy as np

from framework.application import application
from framework.assay_general.constants import SPECTRO_COMMAND_COMPLETE
from framework.immuno.immuno_constants import (OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION,
                                               OPERATION_AVG_WITH_DIVISION, OPERATION_SUM_WITH_SUBTRACTION)
from framework.util.type_wrappers import AttriDict


SPECTRO_SATURATION_PROPORTION = 0.9
SPECTRO_MAX_ADC_COUNTS = 65535
SPECTRO_ANALYSIS_SATURATION_LIMIT = (SPECTRO_SATURATION_PROPORTION * SPECTRO_MAX_ADC_COUNTS)

'''
    Example of Scan Data:
    # <type>_<wet_or_dry>_<channel> is the key to the dictionary
    
    { "temporal_dry_0":{ "scans_per_point":<scans_per_point>,
    
                         "scanSettings":[ ( <integTime>, <delayTime>,<excitTime>, <excitMode>, <startWL> ),
                                          ( <integTime>, <delayTime>,<excitTime>, <excitMode>, <startWL> ) ],
                         
                         "numPixels":[<numPix>, <numPix> ],
                         
                         "startWavelength":[<startWL>, <startWL> ],
                         
                         "spdgData":[ [[...], [...], [...], ...],
                                      [[...], [...], [...], ...] ]
                       }
                       
                       # len("scanSettings") == len("numPixels") == len("startWavelength") == len("spdgData")
                       # == number of scans per point
                       
                       # spdgData is a list of lists. Each top level list contains the "full SPDG data" for each scan setting
                       # the "full SPDG data" contains a list of pixel values for every scan point in the scan
    }
'''

class SPDGData(object):
    '''
    classdocs
    '''
    def __init__(self, parent):
        '''
        Constructor
        '''
        self.parent = parent
        self.wait_for_serial_output = self.parent.wait_for_serial_output
        self.scan_data = {}
        
        self.last_error = None
        self.legends = None
        self.colors = None
        self.datapoints = None
        self.coeffs = None
        self.wavelengthOffset =  None
        self.numberOfFirstPixel = None
        self.NUM_WAVELENGTH_COEFFS = 0
        self.wl_str_values = None
    
    
    def setup(self):
        self._get_spectrometer_cal_values()
        self.spectro_pixels = self.wavelengths()
        self.wl_str_values = ["{:.2f}".format(x) for x in self.spectro_pixels]
    
    
    def _get_spectrometer_cal_values(self):
        spectro_cal_match = r"PAYLOAD:{ ?Spectrometer Calibration Values:.*\s"
        spectro_cal_match += r"polnomCoefficients\s?(?P<coeffs>(?:-?(?:\d+\.\d+)(?:e-{0,1}\d+)?\s?)+)\s"
        spectro_cal_match += r"wavelengthOffset=(?P<wl_offset>-?\d+\.\d+).*\s"
        spectro_cal_match += r"numberOfFirstPixel=(?P<first_pix>\d+)"
        
        command = application.spectro_get_cal_values()
        raw_spectro_cal_data = self.wait_for_serial_output(", }}",
                                                           wrapped_command=command)
        if raw_spectro_cal_data:
            raw_spectro_cal_data = re.sub(r"\s+", " ", raw_spectro_cal_data)
            m = re.search(spectro_cal_match, raw_spectro_cal_data)
            assert m, "Failed to extract the Spectrometer Calibration Data"
            
            self.coeffs             = [float(x) for x in m.group("coeffs").strip().split(" ")]
            self.wavelengthOffset   =  float(m.group("wl_offset"))
            self.numberOfFirstPixel =  int(m.group("first_pix"))
            self.NUM_WAVELENGTH_COEFFS = len(self.coeffs)
    
    
    def _get_scan_key(self, data_type=4, channel=0, wet_dry=0):
        return "{}_{}_{}".format("temporal" if data_type==4 else "spatial",
                                 "dry" if wet_dry==0 else "wet",
                                 channel)


    def _pixelToWavelength(self, pixelNumber):
        power = 1.0
        wavelength = 0.0
        
        # wl = c[0] + c[1]*pixNum + c[2]*pixNum^2
        for i in range(self.NUM_WAVELENGTH_COEFFS):
            wavelength += (self.coeffs[i] * power)
            power *= pixelNumber
        
        return wavelength


    def wavelengths(self):
        waves = []
        
        if self.numberOfFirstPixel is None:
            self._get_spectrometer_cal_values()
        
        for pix in range(self.numberOfFirstPixel + 150):
            self._pixelToWavelength(pix)
            waves.append(self._pixelToWavelength(pix))
        
        return waves
    
    
    def _find_nearest_pixel(self, wavelength):
        last_diff = sys.float_info.max
        best_pixel = None
        
        for pix_idx, wl in enumerate(self.spectro_pixels):
            this_diff = abs(wavelength - wl)
            
            if this_diff < last_diff:
                last_diff = this_diff
                best_pixel = pix_idx
            
            elif this_diff > last_diff:
                return best_pixel
        
        return best_pixel
    
    
    def _find_waveband_indices(self, scan_key, start_of_band=None, end_of_band=None,
                               band_centre=None, pixels_before_and_after=None):
        if any([start_of_band is None, end_of_band is None]):
            # expect band centre and a border
            assert all([start_of_band is None, end_of_band is None]), "Start or End of band is defined while the other is None"
            assert isinstance(band_centre, (int, float)), "Band Centre should be a numeric value"
            assert isinstance(pixels_before_and_after, int), "Band Centre requires a border size to be defined"
            centre_pix = self._find_nearest_pixel(band_centre)
            start_pixel = None if centre_pix is None else centre_pix - pixels_before_and_after
            end_pixel = None if centre_pix is None else centre_pix + pixels_before_and_after
            
        else:
            assert all([band_centre is None, pixels_before_and_after is None]), "Band Centre and Border size are valid only when no band start and end are defined"
            assert isinstance(start_of_band, (int, float)), "Start of Band should be a numeric value"
            assert isinstance(end_of_band, (int, float)), "End of Band should be a numeric value"
            start_pixel = self._find_nearest_pixel(start_of_band)
            end_pixel = self._find_nearest_pixel(end_of_band)
        
        if any([(start_pixel is None), (end_pixel is None)]):
            self.last_error =  "Start or End Band pixel was not found"
            return None, None
        
        ref_data = self.scan_data[scan_key]
        
        if (start_pixel < ref_data.firstPixel[0]):
            self.last_error = "The start_of_band value is outside the scan window"
            return None, None
        
        if (end_pixel > (ref_data.firstPixel[0]  + ref_data.numPixels[0])):
            self.last_error = "The end_of_band value is outside the scan window"
            return None, None
        
        start_pixel = start_pixel - ref_data.firstPixel[0]
        end_pixel = end_pixel - ref_data.firstPixel[0] + 1 # exclusive range
        
        return start_pixel, end_pixel
    
    
    def scan(self, data_type=4, channel=0, wet_dry=0, scans_per_point=1, fail_fast=False, verbose=False):
        """ Perform SPDG scan

        @param data_type : 4 for temporal, 5 for spatial

        @param channel : 0-3 , the channel to read

        @param wet_dry : a dry (0) or wet (1) scan
        
        @param scans_per_point: number of scans to be taken per point (max = 3)
        
        @param fail_fast: True or False (default). True causes an Assert exception on any failure
        
        @param verbose: True of False (default). if True, log the command serial output
        
        The Scan Data is stored in the spdgData instance variable, and the status (True/False) returned
        """

        status = False
        scan_size_err   = "Record {}: Scan Sizes should not alter between scan points. Expected {}, got {}"
        pixel_err       = "Record {}: Invalid number of Pixels Received. Expected {}, got {}"
        scan_points_err = "Invalid number of Scans per Point received. Expected {}, got {}"
        
        scan_key = self._get_scan_key(data_type, channel, wet_dry)
        
        sd = AttriDict()
        
        # Configure the Scan data fields 
        sd.scans_per_point = scans_per_point
        sd.scanSettings = []
        sd.numPixels = []
        sd.startWavelength = []
        sd.firstPixel = []
        sd.spdgData = []
        
        wait_for = SPECTRO_COMMAND_COMPLETE
        
        pixel_data_match = r"PAYLOAD:.*dataIndex=(?P<recordNum>\d+)\s*"
        pixel_data_match += r",\s*integrationTimeUs=(?P<integTime>\d+\.?\d*)\s*"
        pixel_data_match += r",\s*delayTimeUs=(?P<delayTime>\d+)\s*"
        pixel_data_match += r",\s*excitationTimeUs=(?P<excitTime>\d+)\s*"
        pixel_data_match += r",\s*excitationMode=(?P<excitMode>\d+)\s*"
        pixel_data_match += r",\s*numberPixels=(?P<numPix>\d+)\s*"
        pixel_data_match += r",\s*windowStartWavelength=(?P<startWL>\d+\.?\d*)\s*"
        pixel_data_match += r",\s*pixelData:\s*(?P<pixData>\[.*\])"
        
        command = application.get_scan_data(data_type, channel, wet_dry)
        
        raw_spectra_data = self.wait_for_serial_output(wait_for,
                                                       timeout=50,
                                                       test_step=fail_fast,
                                                       wrapped_command=command,
                                                       verbose=verbose)
        
        raw_spectra_data= str(raw_spectra_data)
        split_data = raw_spectra_data.split('\n')

        for log_line in split_data:
            m = re.search(pixel_data_match, log_line)
            if m:
                scanSettings = (float(m.group("integTime")), int(m.group("delayTime")), int(m.group("excitTime")), int(m.group("excitMode")), float(m.group("startWL")))
                try:
                    dataIdx = sd.scanSettings.index(scanSettings)
                    
                    if fail_fast:
                        assert int(m.group("numPix")) == sd.numPixels[dataIdx], scan_size_err.format(m.group("recordNum"),
                                                                                                     sd.numPixels[dataIdx],
                                                                                                     m.group("numPix"))
                
                except ValueError:
                    # ValueError indicates this is a new scan set
                    dataIdx = len(sd.scanSettings)
                    sd.scanSettings.append(scanSettings)
                    sd.numPixels.append(int(m.group("numPix")))
                    sd.startWavelength.append(m.group("startWL"))
                    
                    if self.wl_str_values is None:
                        self.setup()
                    
                    try:
                        firstPixel = self.wl_str_values.index("{:.2f}".format(scanSettings[4]))
                    except ValueError:
                        firstPixel = self._find_nearest_pixel(scanSettings[4])
                    sd.firstPixel.append(firstPixel)
                    
                    sd.spdgData.append([])
                
                pixels = literal_eval(m.group("pixData"))
                
                if fail_fast:
                    assert len(pixels) == sd.numPixels[dataIdx], pixel_err.format(m.group("recordNum"),
                                                                                  sd.numPixels[dataIdx],
                                                                                  len(pixels))
                elif len(pixels) != sd.numPixels[dataIdx]:
                    self.parent.logging.warn(pixel_err.format(m.group("recordNum"), sd.numPixels[dataIdx],
                                                              len(pixels)))
                
                sd.spdgData[dataIdx].append(pixels)
                status = True
        
        if fail_fast:
            assert len(sd.scanSettings) == sd.scans_per_point, scan_points_err.format(sd.scans_per_point,
                                                                                      len(sd.scanSettings))
        elif len(sd.scanSettings) != sd.scans_per_point:
            self.parent.logging.warn(scan_points_err.format(sd.scans_per_point, len(sd.scanSettings)))
            sd.scans_per_point = len(sd.scanSettings)
        
        self.scan_data[scan_key] = sd
        return status
    
    
    def csv(self, data_type=4, channel=0, wet_dry=0, fail_fast=False, verbose=False):
        """ return the SPDG Scan data in csv format

        @param data_type : 4 for temporal, 5 for spatial

        @param channel : 0-3 , the channel to read

        @param wet_dry : a dry (0) or wet (1) scan
        
        @param fail_fast: True or False (default). True causes an Assert exception on any failure
        
        The Scan Data is stored in the spdgData instance variable, and the status (True/False) returned
        """
        scan_key = self._get_scan_key(data_type, channel, wet_dry)
        
        if scan_key not in self.scan_data:
            if not self.scan(data_type, channel, wet_dry, 1, fail_fast, verbose):
                return 0, []
        
        return self.scan_data[scan_key].scans_per_point, self.scan_data[scan_key].spdgData
    
    
    def is_available(self, data_type=None, channel=None, wet_dry=None):
        """ return true if there is already SPDG Data which matches the query

        @param data_type : 4 for temporal, 5 for spatial

        @param channel : 0-3 , the channel to read

        @param wet_dry : a dry (0) or wet (1) scan
        
        If all are None then True if ANY SPDG data available
        """
        scan_key = ""
        if data_type:
            scan_key = "{}_".format("temporal" if data_type==4 else "spatial")
        else:
            scan_key = "(?:spatial|temporal)_"
        
        if wet_dry:
            scan_key += "{}_".format("dry" if wet_dry==0 else "wet")
        else:
            scan_key += "(?:wet|dry)_"
        
        scan_key += "{}".format(channel or "[012]")
        
        key_data = " ".join(list(self.scan_data.keys()))
        
        m = re.search(scan_key, key_data)
        return m is not None
    
    
    def set_plot_legends(self, legends):
        '''
            assign the legend(s) for the plot data.
            
            @param legends : this should be either a string or a list of strings with the names
                             of the datasets in order
            
        '''
        assert isinstance(legends, (list, str)), "no valid legends have been supplied"
        
        if not isinstance(legends, list):
            legends = [legends]
        self.legends = legends
    
    
    def set_plot_colors(self, colors):
        '''
            assign the colour(s) for the plots.
            
            if the list of colours is shorter than the number of datasets, then the remaining
            dataset colours are assigned automatically
            
            @param colors : this should be either a string or a list of strings with the names
                             of the colours in dataset order
            
        '''
        assert isinstance(colors, (list, str)), "no valid legends have been supplied"
        
        if not isinstance(colors, list):
            colors = [colors]
        self.colors = colors
    
    
    def reset_plot_datasets(self):
        '''
            initialise the datapoints / datasets
            
            The plot data can either be a list of values to plot (single plot : datapoints) or
            a list of lists, with each list being a set of points to plot (multiplot : datasets).
        '''
        self.datapoints = []
    
    
    def add_plot_dataset(self, dataset=None):
        self.datapoints.append([] if dataset is None else dataset)
    
    
    def add_plot_point(self, value, dataset_index=None):
        if dataset_index is None:
            self.datapoints.append(value)
        elif isinstance(dataset_index, int):
            self.datapoints[dataset_index].append(value)
    
    
    def add_equation_dataset(self, equation, x_axis_values, fail_fast=False):
        '''
        From a given equation, calculate a set of plot points and add them as
        a dataset to the current plot
        '''
        self.last_error = None
        equ_match = []

        try:
            if self.datapoints is None:
                self.reset_plot_datasets()
            
            # possible multi-power equation which MUST HAVE a final constant (All parts in x are optional)
            # eg1: -1.23*x^3 + 4.5*x^2 - 6*x + 7.89 
            # eg2: 6*x + 7.89
            # eg3: 7.89
            equ_match.append(r"^(?:(?:-?\d+\.?\d*\s?\*?\s?)?x\s?\^\s?-?\d+\.?\d*\s?[+\-*\/]\s?){0,5}(?:(?:-?\d+\.?\d*\s?\*?\s?)?x\s?[+\-*\/]\s?)?-?\d+\.?\d*$")
            
            # possible multi-power equation which DOES NOT HAVE a final constant
            # eg1: -1.23*x^3 + 4.5*x^2 - 6*x 
            # eg2: 6*x
            equ_match.append(r"^(?:(?:-?\d+\.?\d*\s?\*?\s?)?x\s?\^\s?-?\d+\.?\d*\s?[+\-*\/]\s?){0,5}(?:-?\d+\.?\d*\s?\*?\s?)?x$")
            
            # a multi-power equation which DOES NOT HAVE any non-power component
            # eg1: -1.23*x^3 + 4.5*x^2 
            # eg2: 4.5*x^2
            equ_match.append(r"^(?:(?:-?\d+\.?\d*\s?\*?\s?)?x\s?\^\s?-?\d+\.?\d*\s?[+\-*\/]\s?){0,4}(?:-?\d+\.?\d*\s?\*?\s?)?x\s?\^\s?-?\d+\.?\d*$")
            
            # Ensure the supplied equation has an acceptable format
            checks = []
            for em in equ_match:
                checks.append(re.search(em, equation.strip()))
            
            assert any(checks), "The equation supplied does not match any permissible outlines"
            
            # for each value of x, calculate the result of the equation
            y_values = []
            e = equation.replace("^", "**")
            equ = lambda x: eval(e)  # @UnusedVariable
            
            for x in x_axis_values:
                y_values.append(equ(x))
            
            # Add the result as a new dataset
            self.add_plot_dataset(y_values)
        
        except AssertionError as e:
            if fail_fast:
                raise
            else:
                self.last_error = e.message
    
    
    @staticmethod
    def _check_all(checks):
        if not all([check for check, msg in checks]):
            assert False, "\n".join([msg for check, msg in checks if not check])
    
    
    def add_channel_datasets(self, x_axis, channels, marker=None, fail_fast=False):
        '''
            Add plot data that will outline a (set of) channel(s) on the plot
            
            @param x_axis: a list of x-axis values which will determine which points are set to the marker value
            
            @param channels : a list of 2 value tuples, each of which will define the start and end of a channel
            
            @param marker : the value to use as a channel indicator. If None, this will be calculated to be close to
                            but above the maximum datapoint value.
            
            @param fail_fast : If True an error will cause an assert and fail the test, otherwise the last_error
                               value will be set and the caller allowed to handle the error
        '''
        self.last_error = None
        try:
            
            self._check_all([(isinstance(x_axis, list), "The x-axis values are not properly defined"),
                             (isinstance(channels, (list, tuple)), "channels is mandatory and must be a list of channel boundaries"),
                             ])
            
            if isinstance(channels[0], (int, float)):
                assert all(len(channels) == 2,
                           isinstance(channels[0], (int, float)),
                           isinstance(channels[1], (int, float))), "Supplied channel parameter is invalid {}".format(channels)
                
                channels = [channels]
            
            else:
                for idx, chan_def in enumerate(channels):
                    assert all([isinstance(chan_def, (list, tuple)),
                                len(chan_def) == 2,
                                isinstance(chan_def[0], (int, float)),
                                isinstance(chan_def[1], (int, float))]), "Channel definition {}, index {}, in channels is invalid".format(chan_def, idx)
            
            if marker is None:
                max_dp = np.array(self.datapoints).max()
                abs_max = abs(max_dp)
                
                exp = int(log10(abs_max)) - 1
                factor = 10**exp
                if exp < 0:
                    marker = round((int(round(abs_max / factor, abs(exp))) + 2) * factor, abs(exp))
                else:
                    marker = ((abs_max // factor) + 2) * factor
                
                marker = marker if max_dp > 0 else marker * -1.0
            
            for chan_def in channels:
                channel_dataset = []
                for x in x_axis:
                    if chan_def[0] <= x <= chan_def[1]:
                        channel_dataset.append(marker)
                    else:
                        channel_dataset.append(0.0)
                
                self.add_plot_dataset(channel_dataset)
        
        except AssertionError as e:
            if fail_fast:
                raise
            else:
                self.last_error = e.message
    
    
    def prepare_plot_data(self, data_type=4, channel=0, wet_dry=0, wavelengths=None, fail_fast=False):
        """ Calculate the plot datasets from the SPDG Data based on the wavelengths supplied.
            Plots are centred around the wavelengths, with the data averaged

        @param data_type : 4 for temporal, 5 for spatial

        @param channel : 0-3 , the channel to read

        @param wet_dry : a dry (0) or wet (1) scan
        
        @param wavelengths : a list of wavelengths to plot
        
        @param fail_fast : if True raise an assert on error
        
        """
        try:
            self.reset_plot_datasets()
            
            wl_checks = [(data_type in (4, 5), "Invalid data_type supplied"),
                         (channel in range(4), "Invalid channel supplied"),
                         (wet_dry in range(2), "wet_dry should have the value 0 (dry) or 1"),
                         (isinstance(wavelengths, (list, tuple, float, int)), "Wavelengths is mandatory and must be a (list of) numeric value(s)"),
                         ]
            
            if not all([check for check, msg in wl_checks]):
                assert False, "\n".join([msg for check, msg in wl_checks if not check])
            
            if not isinstance(wavelengths, list):
                if isinstance(wavelengths, tuple):
                    assert len(wavelengths) == 2, "Supplied Wavelengths parameter is invalid {}".format(wavelengths)
                    
                    assert all(isinstance(wavelengths[0], (int, float)),
                               isinstance(wavelengths[1], (int, float))), "Supplied Wavelengths parameter is invalid {}".format(wavelengths)
                
                wavelengths = [wavelengths]
            
            fail_msg = "The required {} {} scan for channel {} is not available".format("temporal" if data_type==4 else "spatial",
                                                                                        "dry" if wet_dry==0 else "wet",
                                                                                        channel)
            
            scan_key = self._get_scan_key(data_type=data_type, channel=channel, wet_dry=wet_dry)
            assert self.is_available(data_type=data_type, channel=channel, wet_dry=wet_dry), fail_msg
            
            for wl in wavelengths:
                if isinstance(wl, tuple):
                    start_pixel, end_pixel = self._find_waveband_indices(scan_key, start_of_band=wl[0], end_of_band=wl[1])
                else:
                    start_pixel, end_pixel = self._find_waveband_indices(scan_key, band_centre=wl, pixels_before_and_after=4)
                
                assert all([(start_pixel is not None), (end_pixel is not None)]), self.last_error
                
                spdgData = self.scan_data[scan_key].spdgData
                wl_data = self._convert_raw_data_to_np_array(spdgData[0], start_pixel, end_pixel)
                
                self.add_plot_dataset()
                for scan in wl_data:
                    self.add_plot_point(scan.mean(), -1)
            
        except AssertionError as e:
            if fail_fast:
                raise
            else:
                self.last_error = e.message
        
        return
    
    
    def plot(self, labels=None, x_axis_step=1,
             plot_file="spdg_graph.png", plot_title="Title"):
        
        """
        @param labels : The labels for the X-Axis
        
        @param x_axis_steps : Which labels to display (1=all labels, 2=every other label, etc)
        
        @param plot_file : The name of the file to create
        
        @param plot_title : The title written onto the plot output
        
        @param fail_fast : if True raise an assert on error
        
        """
        label_positions = [i*x_axis_step for i in range(len(labels))]

        from framework.util.plotting import produce_multiline_plot

        produce_multiline_plot(self.datapoints, self.legends, plot_file, plot_title,
                               labels, label_positions, self.colors)
    
    
    def _convert_raw_data_to_np_array(self, data, start_pixel, end_pixel):
        wl_data = np.array(data)
        return wl_data[:,start_pixel:end_pixel]
    
    
    def _calculate_qos_value(self, np_data, operation, start, stop, truncate_low, truncate_high, wl_index=None):
        '''
            Unlike the example data in confluence, the data passed in has:
               - each row representing a scan point
               - each column representing a wavelength
            
            Otherwise the data is as described.
            
            @param np_data        : numpy array representation of the SPDG Data to be processed
            
            @param operation      : the QOS method to be applied to the data
            
            @param start          : the start scan position (relative to the first scan point)
            
            @param stop           : the stop scan position (relative to the end scan point)
            
            @param truncate_low   : The number of smallest values to be removed from the averages of all the wavelengths
            
            @param truncate_high  :  The number of highest values to be removed from the averages of all the wavelengths
            
            @return: The Wavelength Index and the calculated QOS value for the given data
            
        '''
        ensure = lambda x: 0 if x is None else x
        
        num_scan_points = len(np_data[:,0])
        num_wavelengths = len(np_data[0:][0])
        
        start = ensure(start)
        stop = ensure(stop)
        truncate_low = ensure(truncate_low)
        truncate_high = ensure(truncate_high)
        
        last = num_scan_points - stop
        qos_value = None
        
        if operation in (OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION, OPERATION_AVG_WITH_DIVISION,
                         OPERATION_SUM_WITH_SUBTRACTION):
            
            if (start + stop) >= num_scan_points:
                self.last_error = "Invalid Start / Stop positions would leave no data for analysis"
                return None, None
                 
        # depending on the operation type calculate the QOS value
        if operation == OPERATION_AVG_WITH_PEAK:
            if (truncate_low + truncate_high) >= num_wavelengths:
                self.last_error = "Invalid truncation values would leave no data for analysis. TL:{}, TH:{}, NumWL:{}".format( truncate_low,
                                                                                                                               truncate_high,
                                                                                                                               num_wavelengths)
                return None, None
            
            wl_averages = []
            
            # for each wavelength get the average of all the scan points
            for wl in range(num_wavelengths):
                wl_averages.append((wl, np_data[start:last, wl].mean()))
            
            if wl_index is None:
                # Only sort if we're not looking a given wavelength
                wl_averages.sort(key=lambda x: x[1])
                if (truncate_low > 0) or (truncate_high > 0):
                    wl_averages = wl_averages[truncate_low:num_wavelengths-truncate_high]
                
                # whether truncated or not : the value is the last item in the list
                wl_index, qos_value = wl_averages[-1]
            else:
                wl_index, qos_value = wl_averages[wl_index]
        
        elif operation in (OPERATION_AVG_WITH_SUBTRACTION, OPERATION_AVG_WITH_DIVISION, OPERATION_SUM_WITH_SUBTRACTION):
            if (truncate_low + truncate_high) >= num_scan_points - start - stop:
                self.last_error = "Invalid truncation values would leave no data for analysis. TL:{}, TH:{}, scans:{}".format( truncate_low,
                                                                                                                               truncate_high,
                                                                                                                               num_scan_points)
                return None, None
            
            sp_averages = []
            
            #for each scan point get the average of all the wavelengths
            for scan_point in np_data[start:last]:
                sp_averages.append(scan_point.mean())
            
            # sort the value, it won't make any difference if the data is not truncated
            sp_averages.sort()
            if (truncate_low > 0) or (truncate_high > 0):
                top = len(sp_averages) - truncate_high
                sp_averages = sp_averages[truncate_low:top]
            
            wl_index = None
            if operation == OPERATION_SUM_WITH_SUBTRACTION:
                # calculate the sum of the remaining scan_points
                qos_value = np.array(sp_averages).sum()
            else:
                # calculate the average of the remaining scan_points
                qos_value = np.array(sp_averages).mean()
        
        return wl_index, qos_value
    
    
    def _qos_on_data_slice(self, idx, wet_data, dry_data, start_pixel, end_pixel,
                           operation, start_position, stop_position, offset,
                           truncate_low_points, truncate_high_points):
        wl_data = self._convert_raw_data_to_np_array(wet_data.spdgData[idx], start_pixel, end_pixel)
        wl_index, qos_value = self._calculate_qos_value(wl_data, operation, start_position, stop_position,
                                                        truncate_low_points, truncate_high_points)
        
        if qos_value is not None:
            if dry_data:
                # Only set if need to use Dry Scan
                wl_data = self._convert_raw_data_to_np_array(dry_data.spdgData[idx], start_pixel, end_pixel)
                
                _, dry_qos = self._calculate_qos_value(wl_data, operation, start_position, stop_position,
                                                       truncate_low_points, truncate_high_points, wl_index=wl_index)
                
                if operation in (OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION, OPERATION_SUM_WITH_SUBTRACTION):
                    qos_value -=  dry_qos
                else: # OPERATION_AVG_WITH_DIVISION
                    qos_value /= dry_qos
            
            qos_value += offset
        
        return qos_value
    
    
    def qos(self, channel, start_of_band, end_of_band, operation,
            start_position=0, stop_position=0,
            offset=None, dry_scan_not_used=False,
            truncate_low_points=None, truncate_high_points=None):
        '''
            Perform a QOS calculation using previously scanned SPDG data.
            
            This function will return either:
                The QOC value calculated
            or:
                None if there was an error
                
            The error details will be stored in self.last_error
        '''
        ensure = lambda x: 0 if x is None else x
        offset = ensure(offset)
        
        hello="SPDG::QoS: Ch:{}, Band:{}-{}, Op:{}, start:{}, stop:{}, off:{}, dry:{}, truncLow:{}, truncHigh:{}"
        self.parent.logging.info(hello.format(channel, start_of_band, end_of_band, operation, start_position, stop_position,
                                              offset, dry_scan_not_used, truncate_low_points, truncate_high_points))
        
        if not self.is_available(data_type=5, channel=channel, wet_dry=1):
            self.last_error =  "The required wet scan for channel {} is not available".format(channel)
            return None
        
        if not dry_scan_not_used:
            if not self.is_available(data_type=5, channel=channel, wet_dry=0):
                self.last_error = "The required dry scan for channel {} is not available".format(channel)
                return None
        
        if not ( 450 <= start_of_band <= 850 ):
            self.last_error = "The start_of_band value ({}) was outside permitted parameters (450 - 850)".format(start_of_band)
            return None
        
        if not ( 450 <= end_of_band <= 850 ):
            self.last_error = "The end_of_band value ({}) was outside permitted parameters (450 - 850)".format(end_of_band)
            return None
        
        if start_of_band > end_of_band:
            self.last_error = "The start_of_band value was greater than the end_of_band value"
            return None
        
        wet_scan_key = self._get_scan_key(data_type=5, channel=channel, wet_dry=1)
        dry_scan_key = self._get_scan_key(data_type=5, channel=channel, wet_dry=0)
        
        start_pixel, end_pixel = self._find_waveband_indices(wet_scan_key, start_of_band=start_of_band, end_of_band=end_of_band)
        
        if any([(start_pixel is None), (end_pixel is None)]):
            self.parent.logging.warn("QoS::Error:{}, Start:{}, End:{}".format(self.last_error, start_pixel, end_pixel))
            return None
        
        wet_data = self.scan_data[wet_scan_key]
        
        dry_data = None
        if not dry_scan_not_used:
            dry_data = self.scan_data[dry_scan_key]
        
        # Cycle around each of the available scans.
        # Only process the next scan if the current scan is saturated
        for idx in range(len(wet_data.spdgData)):
            wl_data = self._convert_raw_data_to_np_array(wet_data.spdgData[idx], start_pixel, end_pixel)
            if wl_data.max() >= SPECTRO_ANALYSIS_SATURATION_LIMIT:
                continue
            
            return self._qos_on_data_slice(idx, wet_data, dry_data, start_pixel, end_pixel,
                                           operation, start_position, stop_position, offset,
                                           truncate_low_points, truncate_high_points)
        
        # If there is no QOS value then all scans were saturated. Use the last available.
        return self._qos_on_data_slice(-1, wet_data, dry_data, start_pixel, end_pixel,
                                       operation, start_position, stop_position, offset,
                                       truncate_low_points, truncate_high_points)

