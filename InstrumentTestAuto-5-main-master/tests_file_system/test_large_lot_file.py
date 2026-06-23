import re

from framework.assay_general.base_test_general import BaseTestGeneral


class TestLargeLotFile(BaseTestGeneral):

    def test_large_lot_file(self):
        self.log_start("Test we can load and run a large lot file")

        self.execute_dry_lcf(
            lot_file='dry_lcfs/large_lot_file.lct',
            assay="covidanti",
            sample_type='nasal'
        )
        lot_dir = self.file_dir("lot")
        match = re.search(r'\( (\d+) B\)\s+1000243.LSC', lot_dir)
        assert match, "Could not find installed lot script"
        assert int(match.group(1)) > 6000, "Expected lot script over 6000 bytes"

        self.execute_dry_lcf(
            log_in=False,
            scan_lot_file=False,
            assay="covidanti",
            sample_type='nasal'
        )

        self.log_complete()
