#!/bin/bash

BR=${3:-br0}

if [ "$1" == "del" ];then
    ip link set dev $BR down
    ip link delete dev $BR
    exit 0
fi

DEV0=${1:-rnp00}
DEV1=${2:-rnp10}

ip link add name $BR type bridge
ip link set dev $BR up

ip link set dev $DEV0 promisc on
ip addr flush dev $DEV0
ip link set dev $DEV0 up
ip link set dev $DEV0 master  $BR

ip link set dev $DEV1 promisc on
ip addr flush dev $DEV1
ip link set dev $DEV1 up
ip link set dev $DEV1 master  $BR

echo 1 > /proc/sys/net/ipv4/ip_forward
echo 1 > /proc/sys/net/ipv4/conf/all/proxy_arp
