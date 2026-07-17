#!/bin/bash

cwd=$(dirname $(readlink -f $0))

source $cwd/regfun.env

reg=${1:-0}
shift

#bar4_r32 $(( $reg )) $@
bar2_r32 $(( $reg )) $@

