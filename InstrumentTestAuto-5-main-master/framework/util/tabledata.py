""" Utility functions for manipulating 2D matrix / table data.
"""


# Make the letter indexing 1-based
EXCEL_COLUMNS = "\0ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def ecol(letter):
    """ Return an excel column index

    This supports single-letter and multi-letter columns.
    """
    col = 0

    try:
        # Maybe it's an int currently as string?
        col = int(letter)
        return col
    except ValueError:
        pass

    for p, L in enumerate(letter[::-1]):
        # We start with the letter of lowest magnitude (rightmost),
        #  and use its position (zeroth to the right) to find how many iterations of alphabet to multiply by
        #  (for each increment in higher order position, another 26*position columns have been passed)
        idx = EXCEL_COLUMNS.find(L)
        assert idx >= 0, "Tried to get column '{}' which is not defined.".format(letter)
        col += idx * 26**p
    return col-1


def excel_slice(posA, posB, values):
    """ Get the slice of columns from first position to last position

    @param posA : letter or column index int to start with and include

    @param posB : letter or column index int to end with and include

    @param values : a list of values to get the column slice from

    @return : list, the values extracted including columns at posA and posB
    """
    if type(posA) is not int:
        posA = ecol(posA)
    if type(posB) is not int:
        posB = ecol(posB)

    row = values[posA:posB+1]
    row = [float(n) for n in row]
    return row


def get_column_values(data_matrix, column_name):
    idx = ecol(column_name)
    values = [row[idx] for row in data_matrix]
    return values


def pivot_row_colum(matrix_2d):
    """ Flip the 2D matrix so that columns and rows switch places/orientation
    """
    flipped_matrix = []
    for col in range(len(matrix_2d[0])):
        column_data = []
        for row in matrix_2d:
            column_data.append(row[col])
        flipped_matrix.append(column_data)
    return flipped_matrix
