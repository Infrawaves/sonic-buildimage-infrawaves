#!/bin/bash
ifconfig br0 down
killall irqbalance
brctl delbr br0
brctl addbr br0
#sudo ethtool -L enp101s0f3 combined 1
#sudo ethtool -L enp101s0f0 combined 1
echo 2 > /proc/irq/191/smp_affinity_list
echo 4 > /sys/class/net/enp101s0f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/192/smp_affinity_list
echo 8 > /sys/class/net/enp101s0f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/193/smp_affinity_list
echo 10 > /sys/class/net/enp101s0f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/194/smp_affinity_list
echo 20 > /sys/class/net/enp101s0f0/queues/tx-3/xps_cpus

echo 2 > /proc/irq/203/smp_affinity_list
echo 4 > /sys/class/net/enp101s0f3/queues/tx-0/xps_cpus
echo 3 > /proc/irq/204/smp_affinity_list
echo 8 > /sys/class/net/enp101s0f3/queues/tx-1/xps_cpus
echo 4 > /proc/irq/205/smp_affinity_list
echo 10 > /sys/class/net/enp101s0f3/queues/tx-2/xps_cpus
echo 5 > /proc/irq/206/smp_affinity_list
echo 20 > /sys/class/net/enp101s0f3/queues/tx-3/xps_cpus

./wr_reg.sh 0x19110 0x700
brctl addif br0 enp101s0f0
brctl addif br0 enp101s0f3
ifconfig br0 up


