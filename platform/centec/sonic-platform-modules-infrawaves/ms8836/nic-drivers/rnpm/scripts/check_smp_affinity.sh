#!/bin/bash

dec2hex(){
        var=$1
        len_total=${#var}
        len=0
        while ((len<$len_total))
        do
                stop=$(($len+8))
                if (($stop>$len_total)); then
                        stop=$len_total
                        len_temp=$(($len_total-$len))
                else
                        len_temp=8
                fi
        #       echo var is $var $stop $len_temp
                temp=${var:0-$stop:$len_temp}
        #       echo temp is $temp
                ((len+=8))
                if [ ! -n "$result" ]; then
                        result="${temp}"
                else
                        result="${temp},${result}"
                fi
        #       echo now result is $result
        done
        echo $result
}

devices=$(lspci -d 8848: | awk -F ' ' '{print $1}')
cpu=$cpu_start

for DEV in ${devices[@]}
do

# get netname
pdev_sysfs_net=/sys/bus/pci/devices/$DEV/net/
if [ ! -d "$pdev_sysfs_net" ];then
pdev_sysfs_net=/sys/bus/pci/devices/0000:$DEV/net/
fi
netnames=$(ls $pdev_sysfs_net)
for netname in ${netnames[@]}
do
# change ring to 4
#ifconfig $netname up
#sudo ethtool -L $netname combined $ring_num
#ethtool --set-priv-flags $netname ft_padding on
#get ring num
ring=$(ethtool -l enp7s0f0 | grep Current -A 4 | grep Combined | awk -F ' ' '{print $2}')
((ring--))
for ((j=0; j<$ring; j++))
do
i=$(cat /proc/interrupts | grep $netname-TxRx-$j- | awk -F ' ' '{print $1}')
#get irq nmu
i=${i%?}
#print info
smp_affinity=$(cat /proc/irq/$i/smp_affinity_list)
echo -e "$netname:\t\t -ring $j\t\t -irq $i\t\t -cpu $smp_affinity\t\t"
done


done
done
