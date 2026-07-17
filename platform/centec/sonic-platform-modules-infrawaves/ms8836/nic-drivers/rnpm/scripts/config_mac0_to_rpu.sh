#!/bin/bash
#./reg_write 0 4 191e0 607a0000
#./reg_write 0 4 191d0 1
./wr_reg.sh 0x191e0 0x607a0000
./wr_reg.sh 0x191d0 0x1
