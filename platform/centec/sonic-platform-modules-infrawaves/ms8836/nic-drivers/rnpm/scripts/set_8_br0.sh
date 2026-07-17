#!/bin/bash
ifconfig br0 down
killall irqbalance
brctl delbr br0
brctl addbr br0
#sudo ethtool -L enp101s0f3 combined 1
#sudo ethtool -L enp101s0f0 combined 1
ifconfig enp101s0f0 up
ifconfig enp101s1f0 up

ip link set dev enp101s0f0 txqueuelen 2000
ip link set dev enp101s0f3 txqueuelen 2000

echo 2 > /proc/irq/239/smp_affinity_list
echo 4 > /sys/class/net/enp101s0f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/240/smp_affinity_list
echo 8 > /sys/class/net/enp101s0f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/241/smp_affinity_list
echo 10 > /sys/class/net/enp101s0f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/242/smp_affinity_list
echo 20 > /sys/class/net/enp101s0f0/queues/tx-3/xps_cpus
echo 6 > /proc/irq/243/smp_affinity_list
echo 40 > /sys/class/net/enp101s0f0/queues/tx-0/xps_cpus
echo 7 > /proc/irq/244/smp_affinity_list
echo 80 > /sys/class/net/enp101s0f0/queues/tx-1/xps_cpus
echo 8 > /proc/irq/245/smp_affinity_list
echo 100 > /sys/class/net/enp101s0f0/queues/tx-2/xps_cpus
echo 9 > /proc/irq/246/smp_affinity_list
echo 200 > /sys/class/net/enp101s0f0/queues/tx-3/xps_cpus

echo 2 > /proc/irq/272/smp_affinity_list
echo 4 > /sys/class/net/enp101s1f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/273/smp_affinity_list
echo 8 > /sys/class/net/enp101s1f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/274/smp_affinity_list
echo 10 > /sys/class/net/enp101s1f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/275/smp_affinity_list
echo 20 > /sys/class/net/enp101s1f0/queues/tx-3/xps_cpus
echo 6 > /proc/irq/276/smp_affinity_list
echo 40 > /sys/class/net/enp101s1f0/queues/tx-0/xps_cpus
echo 7 > /proc/irq/277/smp_affinity_list
echo 80 > /sys/class/net/enp101s1f0/queues/tx-1/xps_cpus
echo 8 > /proc/irq/278/smp_affinity_list
echo 100 > /sys/class/net/enp101s1f0/queues/tx-2/xps_cpus
echo 9 > /proc/irq/279/smp_affinity_list
echo 200 > /sys/class/net/enp101s1f0/queues/tx-3/xps_cpus


./wr_reg.sh 0x19110 0x700
brctl addif br0 enp101s0f0
brctl addif br0 enp101s1f0
ifconfig br0 up


