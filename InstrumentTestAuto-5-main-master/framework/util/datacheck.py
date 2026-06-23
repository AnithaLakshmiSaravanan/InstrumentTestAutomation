from __future__ import absolute_import
import numpy

def find_local_maxima_above(base_value, data_points, labels=None):
    """ Given a set of data points with several peaks (the local maxima), find all peaks.

    Consider the start of a peak-area to be when values rise above base_value.

    If base_value is None, find the highest value of the entire set.

    Optionally, provide "x-axis labels" for the data points (ignored if base_value is None)

    returns a dictionary mapping { amplitude ID : (data point value, label) }
    """
    on_amplitude = False  # whether we're on a "mountain" in the data
    amplitudes = {}
    current_amplitude = 0

    if base_value is None:
        # Base value explicitly none - we know we just want
        #  the highest value of the data set
        return {1: (max(data_points), None)}

    for i in range(len(data_points)):
        point = data_points[i]
        label = labels[i] if labels else ""
        if on_amplitude:
            if point < base_value:
                on_amplitude = False
        else:
            if point > base_value:
                on_amplitude = True
                # Entered a new amplitude to find a maximum for
                current_amplitude += 1
                amplitudes[current_amplitude] = 0

        if on_amplitude:
            if point > amplitudes[current_amplitude]:
                amplitudes[current_amplitude] = (point, label)

    return amplitudes


def is_a_float(string_to_assess):
    """
    Simple helper method to determine whether a string can be cast to a floating point number
    Args:
        string_to_assess (str): The string to be assessed to whether it can be a float
    Returns:
        bool: True if the string could be a float
    """
    try:
        float(string_to_assess)
    except ValueError:
        return False

    return True


def compare_decimal_places(expected, actual, decimal_places=3):
    """
        Compare expected and actual values to determine if they are within a certain tolerance of each other
        :param expected:
        :param actual:
        :param decimal_places: Number of decimal places to compare, after decimal point
        :return: True if the actual value is within the tolerance of the expected value
        """
    e = round(expected, decimal_places)
    a = round(actual, decimal_places)
    return e == a


def has_downward_trend(numbers, trend_threshold):
    """
    Determine whether a list of numbers has a downward trend, allowing for some variation.
    :param numbers: List of numbers to compare.
    :param trend_threshold: Maximum allowed variation of the line.
    :return: True if there is a downward trend within threshold.
    """
    accumulated_difference = 0
    last_number = None
    for i in numbers:
        if last_number:
            difference = i - last_number
            if difference > trend_threshold:
                difference -= trend_threshold
            accumulated_difference += difference
        last_number = i

    return accumulated_difference < 0


def in_tolerance(a, b, tolerance):
    """Compare two floats and if they are equal within tolerance"""
    return abs(a - b) <= tolerance


def are_times_within_seconds(t1, t2, tolerance):
    """
    Determine whether two times are within tolerance, in seconds, of each other
    @param t1: datetime: First time to evaluate
    @param t2: datetime: Second time to evaluate
    @param tolerance: int: Maximum number of seconds between times
    @return: bool: True if times are within tolerance of each other, otherwise False
    """
    return abs((t1 - t2).total_seconds()) <= tolerance


def all_pairs_match(expected_actual_results, tolerance):
    """
    Given a list of pairs of expected and actual values, verify all pairs match. Handles floats/ints and considers floats
    to match if they are within 1 of each other.
    e.g. [(1,1), ("bob", "bob"), (2.3, 2.3)] would return True
    [(1,1), ("bob", "bub"), (2.3, 2.3)] would return False
    @param expected_actual_results: list: List of pairs of expected and actual results
    @param tolerance: float: numbers are considered to match within this tolerance.
    @return: bool: True if all pairs match
    """
    matches = []
    for pair in expected_actual_results:
        if pair[0] == pair[1]:
            matches.append(True)
        elif any(isinstance(val, float) for val in pair):
            matches.append(numpy.isclose(*pair, atol=tolerance))
        else:
            matches.append(False)
    return all(matches)
