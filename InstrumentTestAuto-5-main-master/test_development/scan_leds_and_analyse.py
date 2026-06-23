"""
Convenience script for performing various spectrometer scans

Produces SPDG CSV files, and plotted graphs.

See also https://wiki-quantum.lumiradx.com/display/ISD/Spectrometer+scanning

Parameters:

RUN_GENERAL_SCAN - "true" or "false", whetehr to run the general scan. The following parameters affect the general scan in particular.

SPDG_QOS_MULTICHANNEL - Scan and produce a graph mapping max(mean(SPDG data)) and QOS values to corresponding digipot values

Parameters affecting both General and SPDG/QOS Multichannel:

LUX_STEPS - this is a three-value tuple of min, max and step
             default "240,255,2"

WAVELENGTHS - specify a comma-separated list of dash-separated wavelength ranges in nanometers
              default "515-560,640-660"

CHANNEL_EDGES - specify a comma-separated list of dash-separated channel edge points
                default "1200-1900,1900-2700,2700-3500,3500-4100"


---- The following parameters are toggles, whether to run the specific test. Not affected by the parameters above from the general scan

GREEN_QOS_SCAN - perform a QOS scan over green LED in green wavelengthw

RED_QOS_SCAN - perform a QOS scan over red LED in red wavelength

COVID_ULTRA_QOS_SCAN - perform a QOS scan over Covid Ultra channels in its three wavelengths

"""

from __future__ import absolute_import
from framework.util import system, datacheck, math, tabledata
from framework.test.test import CHANNEL_TYPE_WET, CHANNEL_TYPE_DRY

from .base_led_scan import (
    BaseLedScanner,
    Wavelength,
    led_indices_as_positions,
    min_step_size,

    CHANNELS_COVID_ULTRA,
    CHANNELS_LED_DETECTED,

    WAVELENGTHS_COVID_ULTRA,

    LED_INDICES,
)





""" ========

The following parameters can be suppiled by environment variables, for
use with test_general_scan()
"""

# Scan wavelengths low/high in nanometers
# Default is 515 to 530
# See documentation for SSCPARAM
#    "green": [515, 560],
#    "red": [640, 660],
WAVELENGTH_RANGES = system.require_env("WAVELENGTHS",
                                        "515-560,640-660" # green, red
                                        ).split(",")

LUX_STEPS = [int(x) for x in system.require_env("LUX_STEPS", "240,255,2").split(",")]

CHANNEL_EDGES = system.require_env("CHANNEL_EDGES", "1200-1900,1900-2700,2700-3500,3500-4100")
CHANNEL_EDGES = CHANNEL_EDGES.split(",")
CHANNEL_EDGES = [edge.split("-") for edge in CHANNEL_EDGES]

USE_DRY_SCANS = system.require_env("USE_DRY_SCANS", "true").lower() == "true"

QOS_OPERATION = system.require_env("QOS_OPERATION", "6")

# =======

class TestLedScanning(BaseLedScanner):

    def __plot_luminosities_qos(self, base_name, potvals, qos_values, peak_luminosities):
        """

        @param base_name : str, base name for the graph, will be saved in logs/graphs/*

        @param potvals : (int: min, int: max, int: step) - the digipot value stepping pattern used during scans (for X-axis labelling)

        @param qos_values : list[float] - list of QOS values to plot

        @param peak_luminosities : list[float] peak luminosity values  to plot (typically a series of [ max(mean(SPDG)) ])
        """
        # Calculate the plot's x-axis labels based on the LED brightness steps
        label_step = 1
        pot_values = list(range(*potvals))
        pot_labels = [potval for idx,potval in enumerate(pot_values) if idx % label_step == 0]
        label_positions = list(range(0, len(pot_values), label_step))

        self.logging.info("QOS values  : {}".format(qos_values))
        self.logging.info("Luminosities: {}".format(peak_luminosities))

        from framework.util import plotting
        plotting.produce_multiline_plot(
            [qos_values, peak_luminosities], # series
            ["QOS Values", "Peak luminosity"], # series' names
            system.ensure_output_location("logs/graphs/saved-{}.png".format(base_name)),
            base_name.replace("_", " "),
            labels=pot_labels,
            label_positions=label_positions)


    def __scan_led_progression(self, potvals, strip_name, channel_idx, edges, wavelength_o, use_dry_scans=True, graph=True):
        """ Spatially scan over one channel as specified by edges, with varying LED digipot values.

        For each digipot level, yield a tuple of (digipot value, SPDG data, QOS value over full wavelength breadth)

        @param potvals : (int: min, int: max, int: step) - the digipot value stepping pattern

        @param strip_name : str, for the filename - add a distinguishing string to the output file name

        @param channel_idx: int, the channel number

        @param edges : tuple(int,int) the channel edges (informational)

        @param wavelength_o : Wavelength, a wavelength object specifying the scanned WL

        @param use_dry_scans : boolean, whether to use dry scans (also adjusts QOS behaviour)

        @param graph : boolean, whether to produce a graph for each scan
        """
        lmin, lmax, step = potvals

        # lmax+1 : ensure the upper value is included (range() omits final value)
        for led_val in range(lmin, lmax+1, step):
            self.reset_leds()

            if use_dry_scans:
                base_name_dry = "{}_leds_{}nm-potval_{}-dry".format(strip_name, wavelength_o.specstr, led_val)
                self.perform_scans(channels=channel_idx, verbose=False, step_size=min_step_size(*edges))
                spdg_data_sets = self.save_spectrometer_data_to(
                    target_file=base_name_dry,
                    channels=channel_idx,
                    led_val=led_val,
                    wetdry=CHANNEL_TYPE_DRY
                    )
                if graph:
                    # Note: there is only one channel, derefernece the first and only data set
                    self.plot_spdg_graph(spdg_data_sets[0], base_name_dry, led_val, channel_idx, edges, wavelength_o)

            led_potval_map = {idx:led_val for idx in LED_INDICES}

            base_name_wet = "{}_leds_{}nm-potval_{}-wet".format(strip_name, wavelength_o.specstr, led_val)
            self.perform_scans(channels=channel_idx, verbose=False, step_size=min_step_size(*edges), led_wet_potval=led_potval_map)
            spdg_data_sets = self.save_spectrometer_data_to(
                target_file=base_name_wet,
                channels=channel_idx,
                led_val=led_val,
                wetdry=CHANNEL_TYPE_WET
                )
            if graph:
                # Note: there is only one channel, derefernece the first and only data set
                self.plot_spdg_graph(spdg_data_sets[0], base_name_wet, led_val, channel_idx, edges, wavelength_o)
            
            qos_value = self.get_QOS(channel_idx, wavelength_o, use_dry_scans=use_dry_scans, operation=QOS_OPERATION)
            
            yield led_val, spdg_data_sets[0], qos_value

    
    def __scan_with_qos_analysis(self, strip_name, wavelength_o, chan_edges, potvals, channel_idx=0, use_dry_scans=True, spdg_graph=False):
        """ Progressively spatial-scan over a range of LED digipot values,
        and plot the digipot value to the corresponding QOS value.

        @param strip_name - name of strip_name being scanned

        @param wl_ranges - list of range spect strings

        @param chan_edges - tuple of channel start and end values

        @param potvals - tuple of potval min, potval max, and step

        @param channel_idx - int, the numeric value of the channel

        @param spdg_graph - bool, whether to produce an SPDG graph
        """
        self.set_scan_channel(channel_idx, chan_edges)

        self.setup_scan_parameters(wavelength_o)

        qos_values = []
        peak_luminosities = []

        for led_val, spdg_data, qos_value in self.__scan_led_progression(potvals, strip_name, channel_idx, chan_edges, wavelength_o, use_dry_scans=use_dry_scans, graph=spdg_graph):

            # Use first SPDG data set, the one for the single channel we specified
            spdg_means = [math.mean(series) for series in spdg_data[0]]
            peaks = datacheck.find_local_maxima_above(None, spdg_means)
            peak_luminosities.append(peaks[1][0])

            qos_values.append(float(qos_value))

            with system.workspace_file("logs/qos_{}_{}.csv".format(strip_name, wavelength_o.specstr), 'a') as fh:
                fh.write("{},{}\r\n".format(led_val, qos_value))
        
        return qos_values, peak_luminosities


    def test_general_scan(self):
        """ Scan for all specified wavelengths, channel edges, and luminescence levels
        
        Produces a graph from SPDG data

        For each specified channel
          For each specified wavelength:
            For a given lux_level in LUX_STEPS
              Produce scans for illuminations at that value
              and extract SPDG for wavelengths
        
        In "normal" mode, produces graphs of SPDG averages for each (Channel / Wavelength / Luminosity) combination

        In QOS mode, graphs are produced mapping digipot values to QOS valuesfor each (Channel / Wavelength) combination
        """
        self.check_to_run("RUN_GENERAL_SCAN")

        self.logging.info("Starting all pot values check")

        for channel_idx, edges in enumerate(CHANNEL_EDGES):
            self.set_scan_channel(channel_idx, edges)
            self.logging.info("===> Channel check: {} -> {}".format(channel_idx, edges))

            for wl_spec in WAVELENGTH_RANGES:
                self.logging.info("===> Wavelength check: {}".format(wl_spec))
                wavelength_o = Wavelength(wl_spec)

                self.setup_scan_parameters(wavelength_o)
                for _ in self.__scan_led_progression(LUX_STEPS, "general_scan", channel_idx, edges, wavelength_o, use_dry_scans=USE_DRY_SCANS, graph=True):
                    # __scan_led_progression() already performs the SPDG saving and graphing
                    pass


    def __scan_and_qos_covid_WL(self, colours, chan_edges, potvals):
        for colour in colours:
            wl_range = Wavelength(WAVELENGTHS_COVID_ULTRA[colour])
            qos_values, peak_luminosities = self.__scan_with_qos_analysis(colour, wl_range, chan_edges, potvals, use_dry_scans=USE_DRY_SCANS)

            base_name = "{}_{}_{}nm_potvals_{}_to_{}".format(colour, "-".join([str(e) for e in chan_edges]), wl_range.specstr, potvals[0], potvals[1])
            self.__plot_luminosities_qos(base_name, potvals, qos_values, peak_luminosities)


    def test_green_scans_with_QOS(self):
        self.check_to_run("GREEN_QOS_SCAN")

        chan_edges = CHANNELS_LED_DETECTED[3] # green LED
        potvals = (30, 130, 5) # min, max, step

        self.__scan_and_qos_covid_WL(["green", "yellowgreen"], chan_edges, potvals)



    def test_red_scans_with_QOS(self):
        self.check_to_run("RED_QOS_SCAN")

        wl_ranges_red = [WAVELENGTHS_COVID_ULTRA["red"]]

        chan_edges = CHANNELS_LED_DETECTED[1] # red LED
        potvals = (100, 250, 10) # min, max, step

        self.__scan_and_qos_covid_WL(["red"], chan_edges, potvals)


    def test_green_bleed_scans_with_QOS(self):
        """ Full green-bleed QOS scan

        Set all LED values to high, and scan green wavelengths
        """
        self.check_to_run("COVID_ULTRA_QOS_SCAN")

        wl_ranges_covidultra = [
            WAVELENGTHS_COVID_ULTRA["green"],
            WAVELENGTHS_COVID_ULTRA["yellowgreen"],
            WAVELENGTHS_COVID_ULTRA["red"],
        ]

        channel_names = ["C-U_Chan_0", "C-U_Chan_1", "C-U_Chan_2"]

        for chan_index, chan_defs in enumerate(zip(channel_names, CHANNELS_COVID_ULTRA)):
            chan_name, chan_edges = chan_defs
            potvals = (240, 255, 2) # min, max, step

            for wl_range in wl_ranges_covidultra:
                wl_range_o = Wavelength(wl_range)
                qos_values, peak_luminosities = self.__scan_with_qos_analysis(chan_name, wl_range_o, chan_edges, potvals, use_dry_scans=USE_DRY_SCANS, channel_idx=chan_index)

                base_name = "{}_{}_{}nm_potvals_{}_to_{}".format(chan_name, "-".join([str(e) for e in chan_edges]), wl_range_o.specstr, potvals[0], potvals[1])
                self.__plot_luminosities_qos(base_name, potvals, qos_values, peak_luminosities)


    def test_graph_qos_spdg_multichannel(self):
        """ Test to graph SPDG-max-value to corresponding QOS on each channel based on varying digipot value
        """
        self.check_to_run("SPDG_QOS_MULTICHANNEL")

        for i, edges in enumerate(CHANNEL_EDGES):
            self.set_scan_channel(i, edges)
        channel_indices = list(range(len(CHANNEL_EDGES)))

        for wl_range in WAVELENGTH_RANGES:
            wavelength_o = Wavelength(wl_range)
            base_name = "channel_analysis_{}".format(wl_range)
            full_data = []

            self.setup_scan_parameters(wavelength_o)

            for potval in range(*LUX_STEPS):
                if USE_DRY_SCANS:
                    self.reset_leds()
                    self.perform_scans(channel_indices)
                
                self.perform_scans(channel_indices, led_wet_potval={idx: potval for idx in channel_indices})

                spdg_per_channel = self.save_spectrometer_data_to(channel_indices, potval, "interim_scan", CHANNEL_TYPE_WET)
                channel_spdg_maxima = self.__find_spdg_maxima(spdg_per_channel)
                
                qos_values = [self.get_QOS(channel_idx, wavelength_o, use_dry_scans=USE_DRY_SCANS, operation=QOS_OPERATION) for channel_idx in channel_indices]

                with system.workspace_file("logs/{}.csv".format(base_name), mode='a') as fh:
                    v_m = ",".join([str(s) for s in channel_spdg_maxima])
                    v_q = ",".join([str(s) for s in qos_values])

                    fh.write("{},{},{}\r\n".format(potval, v_m, v_q))

                # Internally matching dataset to CSV
                data_set = [potval]
                data_set.extend(channel_spdg_maxima)
                data_set.extend(qos_values)
                full_data.append(data_set)
            
            self.__plot_spdg_qos_to_potvals(full_data, base_name, channel_indices)


    def __plot_spdg_qos_to_potvals(self, full_data, base_name, channel_indices):
        full_data = tabledata.pivot_row_colum(full_data)
        potvalues = full_data[0]

        # Label each series in our pivoted data
        legends = []
        legends.extend(["Max mean SPDG chan {}".format(i) for i in channel_indices])
        legends.extend(["QOS chan {}".format(i) for i in channel_indices])

        with system.workspace_file("logs/{}-pivoted.csv".format(base_name), "w") as fh:
            # Write out the pivoted data columns as rows, with their legends in first column
            #  we need to include potval header only here
            for legend, data_row in zip(["potval"]+legends, full_data):
                fh.write("{},{}\r\n".format(legend, ",".join([str(x) for x in data_row]) ))

        from framework.util import plotting
        plotting.produce_multiline_plot(
            full_data[1:], # First row (full_data[0]) is potvals, skip them
            legends,
            "logs/saved-{}.png".format(base_name),
            title="QOS and mean(max(SPDG)), per channel, per digipot value\n{}".format(system.require_env("NODE_NAME")),
            labels=[v for i,v in enumerate(potvalues) if i%5 == 0],
            label_positions=[i for i in range(len(potvalues)) if i%5 == 0]
            )


    def __find_spdg_maxima(self, spdg_per_channel):
        """
        In each set of channel data,
         get the mean of each scan row, then find the highest value of all means
        Yields a list of 4 values; a single value per channel, the highest mean ADC
        """
        channel_spdg_maxima = []
        for channel_spdg in spdg_per_channel:
            spdg_means = [math.mean(row) for row in channel_spdg]
            max = datacheck.find_local_maxima_above(None, spdg_means)
            self.logging.info("Found maxima in SPDG means: {}".format(max))
            channel_spdg_maxima.append(max[1][0])
        
        return channel_spdg_maxima
