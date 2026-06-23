""" Utility to easily and semantically manipulate lines.

All LineParser operations that return line results return LineParser instances, so
LineParser operations can be chained.

e.g.
    # This example looks at raw textual LCF data, identifies the script, and
    #  looks for all FMOV operations on given channels, to report which
    #  channels are involved.

    # Parse some raw output
    lcf_txt = LineParser(lcf_text_data_printout)

    # Get all lines after start of assay script, and from there get all lines before end of script
    # This therefore only contains the lines of the assay script.
    assay_script = lcf_txt.lines_after("--- ASSAY SCRIPT START ---").lines_before("--- ASSAY SCRIPT END ---)

    # Plain find operation
    if assay_script.find("FSPSET"):
        print("Uses FSP operations")

    # Look for all FMOV operations and retain their first argument, the channel number
    fmov_channels = assay_script.match("FMOV ([0-9]+)", group=1)

    # Reduce to a set of unique channels
    fmov_channels = list(set(fmov_channels))

    print("Channels involved in this script: {}".format(fmov_Channels))

    print("Script:")

    # You can also iterate directly on a LineParser's lines, and use slices:
    for line in assay_script[1:-1] : # ignore start/stop markers
        print(line)
"""

from __future__ import absolute_import
from __future__ import print_function
import re


Pattern = type(re.compile(""))

class LineParser:

    def __init__(self, source_data, line_separator="\n", preexclude=None):

        if isinstance(source_data, (list,tuple)):
            self.__lines = source_data

        elif source_data == '':
            self.__lines = []

        else:
            self.__lines = source_data.split(line_separator)

        # Exclude things, typically end-of-command marekrs etc
        # If removing those markers causes an empty set, force
        #  the line parser to be truly empty
        if preexclude and self.exclude(preexclude).to_string() == "":
            self.__lines = []

        self.__separator = line_separator


    def __getitem__(self, _slice):
        sub_sequence = self.__lines[_slice]

        if isinstance(_slice, int):
            # Was not a slice, but a singular dereference
            return sub_sequence
        return LineParser(sub_sequence)
    

    def __eq__(self, other):
        if len(self) != len(other):
            return False

        for x,y in zip(self, other):
            if not (x == y):
                return False

        return True


    def __repr__(self):
        return self.__lines.__repr__()


    def __len__(self):
        return len(self.__lines)


    def to_string(self):
        return self.__separator.join(self.__lines)


    def byte_length(self):
        return len(self.to_string())


    def extend(self, other):
        if isinstance(other, (list, tuple)) and not isinstance(other, LineParser):
            other = LineParser(other)
        self.__lines.extend(other.__lines)
        return self


    def __filter_lines(self, literals, selector):
        literals = literals if isinstance(literals, (list,tuple)) else [literals]

        matched_lines = [ L for L in self.__lines for S in literals if selector(S,L) ]

        return LineParser(matched_lines)


    def find(self, literals):
        """Find specific lines.

        If a line contains one of the target string-literals, retain that line.

        @param literals : str | list[str] | bytes | list[bytes] - string or bytes literals to find in the lines

        @returns LineParser - the matched lines
        """
        return self.__filter_lines(literals, lambda S, L: S in L)
    

    def exclude(self, literals):
        """Find specific lines.

        If a line contains one of the target string-literals, retain that line.

        @param literals : str | list[str] | bytes | list[bytes] - string or bytes literals to find in the lines

        @returns LineParser - the matched lines
        """
        return self.__filter_lines(literals, lambda S, L: S not in L)


    def match(self, regex, group=None):
        """Find specific lines.

        If a line matches the given regular expression, retain the content of the specified group.

        If group == -1 , only retain non-matching lines (returning whole lines)

        @param regex : str|bytes - a regular expression

        @param group : int - the group to retain (default None - the whole line)

        @return LineParser - the matched lines
        """
        
        retained_lines = []

        # Make the search happen anywhere in the string
        # If the original regex starts with "^", then this change will have no actual effect
        #  (it will indeed search from the start of the string, as expected)
        # Idem for ending witih '$'
        regex = ".*?(?={})".format(regex)

        for L in self.__lines:
            M = re.match(regex, L)
            if M:
                if group is None:
                    retained_lines.append(L)
                elif group >= 0:
                    retained_lines.append( M.group(group) )
                # else: found a match, but group < 0, no retention

            else:
                if group is not None and group < 0:
                    retained_lines.append(L)

        return LineParser(retained_lines)


    def __lines_before_raw(self, lines, search_term, max=0):
        cumul = []
        retained = []
        x = 0

        match = lambda L: search_term in L

        if isinstance(search_term, Pattern):
            match = lambda L: search_term.search(L)

        for line in lines:
            cumul.append(line)

            if match(line):
                retained.extend(cumul)
                cumul = []

                if max and x >= max:
                    break

        return LineParser(retained)


    def lines_before(self, search_term, max=0):
        """ Return all the lines occurring before and including the last line containing `search_term`

        If the searched term is never found, an empty result is returned.

        @param search_term : bytes, str, or Pattern ; bytes and str will match literally, Pattern instance will match using regex rules

        @param max : only allow encountering that number of search_term matches before returning. max=0 returns all matches.

        @return LineParser : the matched lines.
        """
        return self.__lines_before_raw(self.__lines, search_term, max)


    def lines_after(self, search_term):
        """ Return the frist line encountering `search_term`, as well as all the lines occurring after it.

        If the searched term is never found, an empty result is returned.

        @param search_term : bytes, str, or Pattern ; bytes and str will match literally, Pattern instance will match using regex rules

        @return LineParser : the matched lines.
        """
        return self.__lines_before_raw(self.__lines[::-1], search_term, max=0)[::-1]


if __name__ == "__main__":
    base_data = LineParser("a=1\nb=2\nc=3")

    lp = LineParser("")
    assert not lp, "LineParser returned a non-zero length object: {}".format(lp)

    assert base_data.find("a")[0] == "a=1"
    assert not base_data.find("nothing")

    assert not base_data.exclude('='), "Found data: {}".format(base_data.exclude('='))
    assert not base_data.exclude('a').find("a"), "Could not find {} in {}".format('a', base_data.exclude('a'))
    assert base_data.exclude("b").find("a"), "Could not find {} in {}".format('a' , base_data.exclude("b"))

    assert base_data.lines_after("b").find("b"), base_data.lines_after("b")
    assert not base_data.lines_after("b").find("a"), base_data.lines_after("b")
    assert base_data.lines_after("b").find("c"), base_data.lines_after("b")

    assert base_data.lines_before("b").find("b"), base_data.lines_before("b")
    assert not base_data.lines_before("b").find("c"), base_data.lines_after("b")
    assert base_data.lines_before("b").find("a"), base_data.lines_after("b")

    complex_data = LineParser("Covid: immuno\nDDimer: immuno,blood\nINR: blood")

    assert "INR" in complex_data.match("(.+): .*blood", group=1).to_string()
    assert "DDimer" in complex_data.match("(.+): .*blood", group=1).to_string()
    assert not "Covid" in complex_data.match("(.+): .*blood", group=1).to_string()
    assert complex_data.match("(.+): .*blood", group=1).to_string() == "DDimer\nINR", complex_data.match("(.+): .*blood").to_string()
    assert complex_data.match(": (.+)", group=1).to_string() == "immuno\nimmuno,blood\nblood"
    assert not complex_data.match("^: (.+)", group=1)

    array = []
    array.extend(base_data)
    print("{} -> {}".format(type(array), array))

    mycopy = base_data[:]
    print("{} -> {}".format(type(mycopy), mycopy))
    assert mycopy == base_data
    mycopy.extend(["d"])
    assert mycopy != base_data

    print("All passed.")
