"""Entry point: one-library run with the short bounded Range transport."""
import emtab15433_complete_contract as contract
from emtab15433_range_transport import download as transfer
import emtab15433_remote_common as common

if __name__=="__main__":
    common.main(contract,transfer=transfer)
