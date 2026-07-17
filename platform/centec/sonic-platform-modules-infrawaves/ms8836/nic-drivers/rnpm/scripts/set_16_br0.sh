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
ip link set dev enp101s1f0 txqueuelen 2000

echo 2 > /proc/irq/239/smp_affinity_list
echo 4 > /sys/class/net/enp101s0f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/240/smp_affinity_list
echo 8 > /sys/class/net/enp101s0f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/241/smp_affinity_list
echo 10 > /sys/class/net/enp101s0f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/242/smp_affinity_list
echo 20 > /sys/class/net/enp101s0f0/queues/tx-3/xps_cpus
echo 6 > /proc/irq/243/smp_affinity_list
echo 40 > /sys/class/net/enp101s0f0/queues/tx-4/xps_cpus
echo 7 > /proc/irq/244/smp_affinity_list
echo 80 > /sys/class/net/enp101s0f0/queues/tx-5/xps_cpus
echo 8 > /proc/irq/245/smp_affinity_list
echo 100 > /sys/class/net/enp101s0f0/queues/tx-6/xps_cpus
echo 9 > /proc/irq/246/smp_affinity_list
echo 200 > /sys/class/net/enp101s0f0/queues/tx-7/xps_cpus
echo 10 > /proc/irq/247/smp_affinity_list
echo 400 > /sys/class/net/enp101s0f0/queues/tx-8/xps_cpus
echo 11 > /proc/irq/248/smp_affinity_list
echo 800 > /sys/class/net/enp101s0f0/queues/tx-9/xps_cpus
echo 12 > /proc/irq/249/smp_affinity_list
echo 1000 > /sys/class/net/enp101s0f0/queues/tx-10/xps_cpus
echo 13 > /proc/irq/250/smp_affinity_list
echo 2000 > /sys/class/net/enp101s0f0/queues/tx-11/xps_cpus
echo 14 > /proc/irq/251/smp_affinity_list
echo 4000 > /sys/class/net/enp101s0f0/queues/tx-12/xps_cpus
echo 15 > /proc/irq/252/smp_affinity_list
echo 8000 > /sys/class/net/enp101s0f0/queues/tx-13/xps_cpus
echo 16 > /proc/irq/253/smp_affinity_list
echo 10000 > /sys/class/net/enp101s0f0/queues/tx-14/xps_cpus
echo 17 > /proc/irq/254/smp_affinity_list
echo 20000 > /sys/class/net/enp101s0f0/queues/tx-15/xps_cpus

echo 2 > /proc/irq/303/smp_affinity_list
echo 4 > /sys/class/net/enp101s1f0/queues/tx-0/xps_cpus
echo 3 > /proc/irq/304/smp_affinity_list
echo 8 > /sys/class/net/enp101s1f0/queues/tx-1/xps_cpus
echo 4 > /proc/irq/305/smp_affinity_list
echo 10 > /sys/class/net/enp101s1f0/queues/tx-2/xps_cpus
echo 5 > /proc/irq/306/smp_affinity_list
echo 20 > /sys/class/net/enp101s1f0/queues/tx-3/xps_cpus
echo 6 > /proc/irq/307/smp_affinity_list
echo 40 > /sys/class/net/enp101s1f0/queues/tx-4/xps_cpus
echo 7 > /proc/irq/308/smp_affinity_list
echo 80 > /sys/class/net/enp101s1f0/queues/tx-5/xps_cpus
echo 8 > /proc/irq/309/smp_affinity_list
echo 100 > /sys/class/net/enp101s1f0/queues/tx-6/xps_cpus
echo 9 > /proc/irq/310/smp_affinity_list
echo 200 > /sys/class/net/enp101s1f0/queues/tx-7/xps_cpus
echo 10 > /proc/irq/311/smp_affinity_list
echo 400 > /sys/class/net/enp101s1f0/queues/tx-8/xps_cpus
echo 11 > /proc/irq/312/smp_affinity_list
echo 800 > /sys/class/net/enp101s1f0/queues/tx-9/xps_cpus
echo 12 > /proc/irq/313/smp_affinity_list
echo 1000 > /sys/class/net/enp101s1f0/queues/tx-10/xps_cpus
echo 13 > /proc/irq/314/smp_affinity_list
echo 2000 > /sys/class/net/enp101s1f0/queues/tx-11/xps_cpus
echo 14 > /proc/irq/315/smp_affinity_list
echo 4000 > /sys/class/net/enp101s1f0/queues/tx-12/xps_cpus
echo 15 > /proc/irq/316/smp_affinity_list
echo 8000 > /sys/class/net/enp101s1f0/queues/tx-13/xps_cpus
echo 16 > /proc/irq/317/smp_affinity_list
echo 10000 > /sys/class/net/enp101s1f0/queues/tx-14/xps_cpus
echo 17 > /proc/irq/318/smp_affinity_list
echo 20000 > /sys/class/net/enp101s1f0/queues/tx-15/xps_cpus


./wr_reg.sh 0x19110 0x700
brctl addif br0 enp101s0f0
brctl addif br0 enp101s1f0
ifconfig br0 up


