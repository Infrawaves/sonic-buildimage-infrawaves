#!/bin/bash


tool_dir=$(dirname $(readlink -f $0))
total_cnt=1

echo $tool_dir


rmmod rnp

while true
do
    echo ==== $total_cnt ===
    dmesg -C
    insmod $tool_dir/../rnpm.ko

    sleep 4
    #deves=$(lshw -c network -businfo -numeric -quiet | grep '8848:' |awk '{ print $2}')

    #if [ -z "$deves" ];then
    #    break;
    #fi

    ifconfig |grep RUNN

    #for dev in $deves
    #do
    #    cnt=$(ifconfig $dev |grep RUNN | wc -l )
    #    if [ $cnt -ne 1 ];then
    #        echo "$dev not ruinng:$cnt"
    #        exit -1
    #    else
    #        echo "$dev is ruinng"
    #    fi
    #done
    total_cnt=$(( ${total_cnt} + 1 ))

    rmmod rnpm
done
