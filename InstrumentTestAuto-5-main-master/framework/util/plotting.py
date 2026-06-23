from __future__ import absolute_import
from __future__ import print_function
import sys
import csv

import matplotlib



# Allows pyplot to work in headless environment
# Must be done before import
matplotlib.use("Agg")

from matplotlib import pyplot

from framework.util import system, math, tabledata


def produce_averaged_plot(value_rows, colstart, colend, image_filename, title="[untitled]", labels=None, label_positions=None):
    """ Given rows of values, average each row, and produce a line plot of averages

    @param value_rows : A list containing lists or tuples of numeric values

    @param colstart : start gathering from this column; zero-based int, or name of the column by letter - for persons used to viewing in excel

    @param colend : stop gathering at this column, including it; zero-based int, or name of the column by letter - for persons used to viewing in excel

    @param image_filename : the file name/path to save the plot image to

    @param title : the title to place at the top of the plot

    @param labels : labels to place along x axis. Default is `None`

    @param label_positions : list, the positions at which to place the labels. Ignored if labels=None
    """
    system.ensure_output_location(image_filename)

    averages = [math.mean(tabledata.excel_slice(colstart, colend, row)) for row in value_rows]

    produce_plot(averages, image_filename, title=title, labels=labels, label_positions=label_positions)


def produce_multiline_plot(data_point_sets, legends, image_filename, title="[untitled]", labels=None, label_positions=None, colors=None):
    """ Given a list of sets of values, produce a multi-line plot.

    @param data_point_sets : list[list[number...]], a list of value sets; each set being a list of numeric values

    @param legends: list[string], a list of names for each series in data_point_sets, in same order. If `None`, no legend is included.

    @param image_filename : str, the file name/path to save the plot image to

    @param title : str, the title to place at the top of the plot

    @param labels : list, labels to place along x axis. Default is `None`

    @param label_positions : list, the positions at which to place the labels. Ignored if labels=None
    """
    system.ensure_output_location(image_filename)
    pyplot.rcParams["figure.figsize"] = (16,9)

    if legends:
        # assigned_legends will actually be the list of provided legends
        assigned_legends = legends
    else:
        # assigned_legends is just an empty space of correct length for list-zipping
        assigned_legends = [None]*len(data_point_sets)

    if colors:
        # assigned_colors will actually be the list of provided colors
        assigned_colors = colors[:]
        if len(colors) < len(data_point_sets):
            for _ in range(len(data_point_sets) - len(colors)):
                assigned_colors.append(None)
    else:
        # assigned_colors is just an empty space of correct length for list-zipping
        assigned_colors = [None]*len(data_point_sets)

    for data_points in zip(data_point_sets, assigned_legends, assigned_colors):
        print("Plotting {}:\n{}".format(data_points[1], data_points[0]))
        pyplot.plot(data_points[0], label=data_points[1], color=data_points[2])
    
    if legends:
        pyplot.legend()

    # Spaced labels on X-axis. `yticks` exists for y axis
    if labels:
        rotation = __get_rotation_for_labels(labels, label_positions)
        pyplot.xticks(label_positions, labels, rotation=rotation)

    pyplot.title(title)

    # Ensure labels don't fall of bottom of rendered image
    pyplot.tight_layout()

    pyplot.savefig(image_filename)

    pyplot.clf() # Clear the figure for next plotting activity


def produce_plot(data_points, image_filename, title="[untitled]", labels=None, label_positions=None):
    """ Given a list of values, produce a line plot.

    @param data_points : list[number...], A list of numeric values

    @param image_filename : str, the file name/path to save the plot image to

    @param title : str, the title to place at the top of the plot

    @param labels : list, labels to place along x axis. Default is `None`

    @param label_positions : list, the positions at which to place the labels. Ignored if labels=None
    """
    produce_multiline_plot([data_points], None, image_filename, title, labels, label_positions)


def __get_rotation_for_labels(labels, positions):
    """ Geta rotation for labels, given the length of the longest relative to their spacing
    
    If labels are too close together, they print over eachother.

    @param labels : list[str] , a list of label strings for plotting

    @param positions : the number of positions from start of X axis at which each respective label should be printed
    """
    rotation = 0

    # Single luminosity point rather than a step range
    if len(labels) <= 1:
        return rotation

    # Assume the supplied steps are not evenly spaced - find the shortest step
    #  from one position to the next
    # Seed with a truly representative value
    shortest_step = positions[1]-positions[0]
    for i in range(1,len(positions)):
        this_step = positions[i]-positions[i-1]
        if this_step < shortest_step:
            shortest_step = this_step

    longest_label_len = 0
    for L in labels:
        L = len(str(L))
        if L > longest_label_len:
            longest_label_len = L

    # If length of the label is over 3/4 of a step, tilt the labels    
    if longest_label_len > 0.75 * shortest_step:
        rotation = 30
    
    return rotation


def main():
    """ For working from the command line

    You might need to set PYTHONPATH=$WORKSPACE env before running this.
    """
    GRAPH_MODE=sys.argv[1]
    CSV_FILE=sys.argv[2]
    START_COLUMN=sys.argv[3]
    END_COLUMN=sys.argv[4]
    DO_PIVOT=sys.argv[5:6] == ['columns']

    with open(CSV_FILE) as csv_fh:
        csv_r = csv.reader(csv_fh)
        rows = [tabledata.excel_slice(START_COLUMN, END_COLUMN, row) for row in csv_r]
        if DO_PIVOT:
            rows = tabledata.pivot_row_colum(rows)

        if GRAPH_MODE == "average":
            produce_averaged_plot(rows, 0, len(rows[0]), "{}-averaged-plot.png".format(CSV_FILE))
        elif GRAPH_MODE == "multiline":
            produce_multiline_plot(rows, None, "{}-multiline-plot.png".format(CSV_FILE))
        else:
            print("Unknown mode {}. please specify 'average',  or 'multiline'".format(GRAPH_MODE))

    print("Done.")


def test_demo():
    """ A quick check to see that the module works
    """
    values = [1,2,3,5,8,13,21,34,55]

    label_step = 4
    labels = [val for idx,val in enumerate(values) if idx % label_step == 0]
    ticks = list(range(0, len(values), label_step))

    produce_plot(values, "result.png", labels=labels, label_positions=ticks)


if __name__ == "__main__":
    if "test" in sys.argv:
        test_demo()
    elif "--help" in sys.argv:
        print(""" Usage: {} MODE CSV_FILE COL_A COL_B [columns]
    
    Produce a plot of the data from CSV_FILE from COL_A to COL_B

    The MODE is either 'average', where each row of data is averaged to a single plot point, and all averages are plotted on one line,
    or 'multiline' where each row of the CSV is plotted as its own line

    The data columns can be specified as letters, corresponding to Excel column headers (A, B, ... AA, AB, ...) or number (starting at 0)

    The output is placed in a file named "<CSV_FILE>-<MODE>-plot.png"

    If the keyword "columns" is stated, process columns instead of rows. COL_A and COL_B refer to row numbers of the original CSV data
    """.format(sys.argv[0]))
    else:
        main()
