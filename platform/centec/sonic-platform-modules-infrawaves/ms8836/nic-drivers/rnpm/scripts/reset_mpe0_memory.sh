#!/bin/bash

./w_bar0_reg.sh 0x240000 0x12345678
./w_bar0_reg.sh 0x242000 0x12345678
./w_bar0_reg.sh 0x244000 0x12345678
./w_bar0_reg.sh 0x246000 0x12345678

./rd_bar0_reg.sh 0x240000
./rd_bar0_reg.sh 0x242000
./rd_bar0_reg.sh 0x244000
./rd_bar0_reg.sh 0x246000
