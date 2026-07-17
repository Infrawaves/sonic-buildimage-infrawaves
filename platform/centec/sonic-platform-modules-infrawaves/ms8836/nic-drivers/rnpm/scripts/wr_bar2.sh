#!/bin/bash

cwd=$(dirname $(readlink -f $0))

source $cwd/regfun.env


bar2_w32 $(( $1 )) $2

bar2_r32 $(( $1 ))
