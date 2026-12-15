"""Entry point: one-library run with the connection-retry transport."""
import emtab15433_complete_contract as contract
from emtab15433_transport import download as transfer
import emtab15433_remote_common as common

if __name__=="__main__":
    common.main(contract,transfer=transfer)
