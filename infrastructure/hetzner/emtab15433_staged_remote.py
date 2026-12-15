"""Entry point: one-library run from pre-staged FASTQ files, restricted to the staged roster."""
import emtab15433_complete_contract as contract
from emtab15433_stage import RUNS
import emtab15433_remote_common as common

if __name__=="__main__":
    common.main(contract,transfer=common.staged_transfer,roster=RUNS)
