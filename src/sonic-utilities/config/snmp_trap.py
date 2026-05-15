import click
import redis
import re

import utilities_common.cli as clicommon
from .utils import log
from swsscommon.swsscommon import ConfigDBConnector
from sonic_py_common import device_info, multi_asic

# SNMP TRAP KEY
SNMP_TRAP_SERVER_IP_PORT    = "SNMP_TRAP_SERVER"

#snmp trap field

SERVER_IP_PORT       = "serverip_port"

def check_route_id(ip_address):
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'  
    if re.match(pattern, ip_address):
        octets = ip_address.split('.')
        if all(0 <= int(octet) <= 255 for octet in octets):
            return True
    return False

def assemble_serverip_port_key(key,serverip,port):
    return key+'|'+serverip+':'+port

def _hmset_field_value(r,key,value):
    r.hmset(key,value)

def _del_bgp_key(r,key):
    r.delete(key)


@click.group(cls=clicommon.AbbreviationGroup)
def snmp_trap():
    """snmp trap"""
    pass

@snmp_trap.command()
@click.argument('serverip',metavar='<serverip>', required=True)
@click.option('--port',metavar='<port>',default=None,help='port default 162')
@click.option('--community',metavar='<community>',default=None,help='community')
def add(serverip,port,community):
    ctx = click.get_current_context()

    if check_route_id(serverip) == False:
        ctx.fail("ip address fault")
        return

    if port is None:
        port_str = '162'
    else:
        port_str = port

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    key = assemble_serverip_port_key(SNMP_TRAP_SERVER_IP_PORT,serverip,port_str)



    value = {
        SERVER_IP_PORT:     serverip+':'+port_str,
    }

    _hmset_field_value(r,key,value)




@snmp_trap.command()
@click.argument('serverip',metavar='<serverip>', required=True)
@click.option('--port',metavar='<port>',default=None,help='port default 162')
@click.option('--community',metavar='<community>',default=None,help='community')
def remove(serverip,port,community):
    ctx = click.get_current_context()

    if check_route_id(serverip) == False:
        ctx.fail("ip address fault")
        return

    if port is None:
        port_str = '162'
    else:
        port_str = port

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    key = assemble_serverip_port_key(SNMP_TRAP_SERVER_IP_PORT,serverip,port_str)


    _del_bgp_key(r,key)
    
