#!/bin/bash
ifconfig br0 down
killall irqbalance
brctl delbr br0
brctl addbr br0
#sudo ethtool -L enp101s0f3 combined 1
#sudo ethtool -L enp101s0f0 combined 1
ip link set dev enp101s0f0 txqueuelen 2000
ip link set dev enp101s1f0 txqueuelen 2000

echo 2 > /proc/irq/239/smp_affinity_list
echo 4 > /sys/class/net/enp101s0f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/240/smp_affinity_list
echo 8 > /sys/class/net/enp101s0f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/241/smp_affinity_list
echo 10 > /sys/class/net/enp101s0f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/242/smp_affinity_list
echo 20 > /sys/class/net/enp101s0f0/queues/tx-3/xps_cpus

echo 2 > /proc/irq/256/smp_affinity_list
echo 4 > /sys/class/net/enp101s1f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/257/smp_affinity_list
echo 8 > /sys/class/net/enp101s1f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/258/smp_affinity_list
echo 10 > /sys/class/net/enp101s1f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/259/smp_affinity_list
echo 20 > /sys/class/net/enp101s1f0/queues/tx-3/xps_cpus

./wr_reg.sh 0x19110 0x700
brctl addif br0 enp101s0f0
brctl addif br0 enp101s1f0
ifconfig br0 up


