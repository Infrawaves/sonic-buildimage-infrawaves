#!/bin/bash

rmmod rnpm 2>/dev/null

dmesg -C

DEV=rnpm00
if [ ! -z $1 ];then
    DEV=$1
fi

modprobe mdio

insmod rnpm.ko
which nmcli
if [ "$?" -eq "0" ];then
    nmcli dev set $DEV managed no
fi
#ethtool -L rnpm00 combined 1
#sysctl -w net.ipv6.conf.$DEV.disable_ipv6=1

#ifconfig $DEV 1.2.3.6 netmask 255.255.255.0 up
sleep 1
dmesg
