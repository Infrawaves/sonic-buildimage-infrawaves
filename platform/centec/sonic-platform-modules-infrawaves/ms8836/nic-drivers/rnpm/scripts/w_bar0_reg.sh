#!/bin/bash

cwd=$(dirname $(readlink -f $0))

source $cwd/regfun.env


bar0_w32 $(( $1 )) $2

