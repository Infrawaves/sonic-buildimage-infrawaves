#!/bin/bash

DEV_PATH=/sys/class/net/
function help() {
	echo "Usage is as below:"
	echo -n "phy  read:"
	echo "./phy_wr devname reg_num"
	echo -n "phy write:"
	echo "./phy_wr devname reg_num value"
}

if [ $# -lt 2 -o  $# -gt 3 ]; then
	help
	exit 0
fi

#phy read
if [ $# -eq 2 ]; then
    echo ext 0xa000 0x3 > $DEV_PATH$1"/phy_reg"
	echo $2 > $DEV_PATH$1"/phy_reg"
	cat $DEV_PATH$1"/phy_reg"
    echo ext 0xa000 0x0 > $DEV_PATH$1"/phy_reg"
fi

#phy write
if [ $# -eq 3 ]; then
    echo ext 0xa000 0x3 > $DEV_PATH$1"/phy_reg"
	echo $2 $3> $DEV_PATH$1"/phy_reg"
    echo ext 0xa000 0x0 > $DEV_PATH$1"/phy_reg"
fi


