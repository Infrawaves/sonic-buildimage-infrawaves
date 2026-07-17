#!/bin/bash

cwd=$(dirname $(readlink -f $0))

source $cwd/regfun.env

gcc $cwd/bintohex.c -o $cwd/bintohex

./bintohex $1

FILENAME=firmware_temp
let addr_offset=$2
echo "addr_offset is $addr_offset"
function for_in_file(){
for i in  `cat $FILENAME`
do
bar0_w32 $(( $addr_offset )) $i
addr_offset=$((addr_offset+4))
done
}

for_in_file


#bar4_w32 $(( $1 )) $2

#bar4_r32 $(( $1 ))
