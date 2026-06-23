How to process Freya firmware memory map:

* Generate .map file via IAR linker, e.g. `8256_9536_pociFirmware.map`.
* Call `generate_plot.py -t map_vals.csv -b 42 -m 8256_9536_pociFirmware_Debug.map`
 to generate a CSV file with section sizes. If the CSV file already exists it will
 be appended which can be useful if you want to build a graph of trends.
* Call `python calckeyvalues.py -f map_vals.csv -a 0.75 -r 0.9` to check the sizes
 provided in the CSV file against the maximums, as extracted from the IAR Workbench
 .icf linker script. A non-zero return code from this script will also indicate if
 any section of memory has exceeded either the amber or red levels set. Inspect
 stderr for details.

Details on how to configure the Plot plugin in Jenkins are given here:

https://medium.com/@rachit.k.agrawal/how-to-configure-plot-plugin-in-jenkins-5b7ba81ce112
https://wiki.jenkins.io/display/JENKINS/Plot+Plugin

From within Jenkins we can use [Build Failure Analyzer](https://plugins.jenkins.io/build-failure-analyzer) to generate
a short description of the problem on the [Build Monitor](https://wiki.jenkins.io/display/JENKINS/Build+Monitor+Plugin).
The following are the recommended Failure Cause settings:
 
Name: Memory Region Exceeds Red Alert
Dewscription: Memory Region Exceeds Red Alert
Comment: Memory Region Exceeds Red Alert
Category: Memory_Usage_Checks
Pattern for Red warning: whole_[0-9A-Z_]+ \d+ \d+ Red warning \(\d+%\) \d+ MB free
Pattern for Amber warning: whole_[0-9A-Z_]+ \d+ \d+ Amber warning \(\d+%\) \d+ MB free
 
An alternative to using the IAR Workbench map file are to use tools from the GNU binutils distribution:
 
 https://sourceware.org/binutils/docs-2.32/binutils/readelf.html
 
The relevant binaries have been included in the `tools` directory of this git repository.