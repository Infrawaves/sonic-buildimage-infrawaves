import click
import redis
import re

import utilities_common.cli as clicommon
from .utils import log
from swsscommon.swsscommon import ConfigDBConnector
from sonic_py_common import device_info, multi_asic



#BGP KEY
DEFAULT_NAMESPACE          = ''
BGP_GLOBALS                = 'BGP_GLOBALS_NODEFAULT'
BGP_GLOBALS_AF_NETWORK     = 'BGP_GLOBALS_AF_NETWORK_NODEFAULT'
VRF                        = 'default'
BGP_BGP_NEIGHBOR_NODEFAULT = 'BGP_NEIGHBOR_NODEFAULT'
BGP_NEIGHBOR_AF_NODEFAULT  = 'BGP_NEIGHBOR_AF_NODEFAULT'
BGP_GLOBALS_AF             = 'BGP_GLOBALS_AF_NODEFAULT'
ROUTE_REDISTRIBUTE         = 'ROUTE_REDISTRIBUTE_NODEFAULT'
VRF_KEY                    = 'VRF'





#BGP field
LOCAL_ASN                = 'local_asn'
ROUTER_ID                = 'router_id'
IP_PREFIX                = 'ip_prefix'
GRACEFUL_RESTART_ENABLE  = 'graceful_restart_enable'
GR_PRESERVE_FW_STATE     = 'gr_preserve_fw_state'
GR_RESTART_TIME          = 'gr_restart_time'
GR_STALE_ROUTES_TIME     = 'gr_stale_routes_time'
ALWAYS_COMPARE_MED       = 'always_compare_med'
EXTERNAL_COM_ROUTER_ID   = 'external_compare_router_id'
IGNORE_AS_PATH_LENGTH    = "ignore_as_path_length"
LOG_NBR_STATE_CHANGES    = 'log_nbr_state_changes'
RR_CLUSTER_ID            = "rr_cluster_id"
RR_ALLOW_OUT_POLICY      = "rr_allow_out_policy"
NO_EBGP_CONNECT_RT_CHECK = "disable_ebgp_connected_rt_check"
GRACEFUL_SHUTDOWN        = 'graceful_shutdown'
MAX_DYNAMIC_NEIGHBORS    = 'max_dynamic_neighbors'
READ_QUANTA              = 'read_quanta'
WRITE_QUANTA             = 'write_quanta'
COALESCE_TIME            = 'coalesce_time'
DETERMINISTIC_MED        = 'deterministic_med'
MED_CONFED               = 'med_confed'
MED_MISS_AS_WORST        = 'med_missing_as_worst'
COMPARE_CONFED_AS_PATH   = 'compare_confed_as_path'
AS_PATH_MP_AS_SET        = 'as_path_mp_as_set'
DEFAULT_IPV4_UNICAST     = 'default_ipv4_unicast'
DEFAULT_LOCAL_PREFERENCE = 'default_local_preference'
DEFAULT_SHOW_HOSTNAME    = 'default_show_hostname'
DEFAULT_SHUTDOWN         = 'default_shutdown'
DEF_SUBGROUP_PKT_QUE_MAX = 'default_subgroup_pkt_queue_max'
MAS_MED_TIME             = 'max_med_time'
MAX_MED_VAL              = 'max_med_val'
MAX_MED_ADMIN            = 'max_med_admin'
EBGP_REQUIRES_POLICY     = 'ebgp_requires_policy'
SUPPRE_DUPLICATES        = 'suppress_duplicates'
SUPPRESS_FIB_PENDING     = 'suppress_fib_pending'
ADMIN_STATUS             = 'admin_status'
MAX_EBGP_PATHS           = 'max_ebgp_paths'
LOAD_BALANCE_MP_RELAX    = 'load_balance_mp_relax'
MAX_MED_ADMIN_VALUE            = 'max_med_admin_val'


MAX_IBGP_PATHS           = 'max_ibgp_paths'
IBGP_EQUAL_CLUSTER_LEN   = 'ibgp_equal_cluster_length'


NEIGHBOR_ASN             = 'asn'
EBGP_MULTIHOP            = 'ebgp_multihop'
EBGP_MULTIHOP_TTL        = 'ebgp_multihop_ttl'


SRC_PROTOCO              = 'src_protoco'
DST_PROTOCOL             = 'dst_protocol'
ADDR_FAMILY              = 'addr_family'
METRIC                   ='metric'
ROUTE_MAP                = 'route_map'



def assemble_BGP_GLOBALS(key):
    return BGP_GLOBALS+'|'+key

def assemble_BGP_GLOBALS_AF_NETWORK(family_modifier,network):
    return BGP_GLOBALS_AF_NETWORK+'|'+family_modifier+'|'+network

def assemble_BGP_NEIGHBOR_AF_NODEFAULT(neighbor,family_modifier):
    return BGP_NEIGHBOR_AF_NODEFAULT+'|'+neighbor+'|'+family_modifier

def assemble_BGP_GLOBALS_AF(family_modifier):
    return BGP_GLOBALS_AF +'|'+ family_modifier

def assemble_ROUTE_REDISTRIBUTE(src,dis,address_family):
    return ROUTE_REDISTRIBUTE+'|'+src+'|'+dis+'|'+address_family


def assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address):
    return BGP_BGP_NEIGHBOR_NODEFAULT+'|'+ neighbor_address


def _check_bgp_as_number_exist(r,key_prefix):
    keys = r.keys(key_prefix+'*')
    for key in keys:
        as_number = str(key.decode()).split('|')
        return as_number[1]
    return ''
    


def _get_bgp_as_number(as_number_str):
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    keys_table = assemble_BGP_GLOBALS(as_number_str)
    asn = r.hget(keys_table,LOCAL_ASN)
    if not asn:
        return ''
    else:
        return str(asn.decode())
    
    
    
def _set_bgp_as_number(r,key,as_number_str):
    r.hset(key,LOCAL_ASN,as_number_str)

def _del_bgp_as_number(r,key):
    
    BGP_NEIGHBOR_AF_NODEFAULT_keys = r.keys(BGP_NEIGHBOR_AF_NODEFAULT+'*')
    for key1 in  BGP_NEIGHBOR_AF_NODEFAULT_keys:
        r.delete(key1)

    BGP_GLOBALS_AF_NETWORK_keys = r.keys(BGP_GLOBALS_AF_NETWORK+'*')
    for key1 in BGP_GLOBALS_AF_NETWORK_keys :
        r.delete(key1)

    BGP_BGP_NEIGHBOR_NODEFAULT_keys = r.keys(BGP_BGP_NEIGHBOR_NODEFAULT+'*')
    for key1 in BGP_BGP_NEIGHBOR_NODEFAULT_keys:
        r.delete(key1)

    

    BGP_GLOBALS_AF_keys = r.keys(BGP_GLOBALS_AF+'*')
    for key1 in BGP_GLOBALS_AF_keys:
        r.delete(key1) 
    
    ROUTE_REDISTRIBUTE_keys = r.keys(ROUTE_REDISTRIBUTE+'*')
    for key1 in ROUTE_REDISTRIBUTE_keys:
        r.delete(key1) 

    

    r.delete(key)


def _del_bgp_keys(r,keys):
    keys_list = r.keys(keys)
    for key in keys_list:
        r.delete(key)



def check_route_id(ip_address):
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'  
    if re.match(pattern, ip_address):
        octets = ip_address.split('.')
        if all(0 <= int(octet) <= 255 for octet in octets):
            return True
    return False



def _set_bgp_config(r,key,field,router_id):
    
    r.hset(key,field,router_id)

def _del_bgp_config(r,key,field):

    r.hdel(key,field)


def _get_bgp_config(r,key,field):
    value = r.hget(key,field)
    if not value:
        return False
    else:
        return True
    


def _hmset_field_value(r,key,value):
    r.hmset(key,value)

def _check_route_redistribute_key(r,key):
    if r.exists(key):
        return True
    else:
        return False
    
def _del_bgp_key(r,key):
    r.delete(key)


# def _set_bgp_router_id_2(configdb,key,field,router_id):
#     configdb.set_entry(BGP_GLOBALS, key, {field:router_id})

# def _del_bgp_router_id_2(configdb,key,field):
#     configdb.delete_entry(BGP_GLOBALS, key,{})

@click.group(cls=clicommon.AbbreviationGroup)
def router():
    """Enable a routing proces"""
    pass

#
# 'router' subgroup ('config router bgp ...')
#

@router.group(cls=clicommon.AbbreviationGroup)
def bgp():
    """BGP information"""
    pass


@bgp.group(cls=clicommon.AbbreviationGroup)
def neighbor():
    """Specify neighbor router"""
    pass

@neighbor.group(cls=clicommon.AbbreviationGroup)
def shutdown():
    """Administratively shut down this neighbor"""
    pass

@shutdown.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
def enable(as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    as_number_str = str(as_number)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
            field = ADMIN_STATUS
            value = 'false'
            _set_bgp_config(r,key,field,value)

        else: 
            ctx.fail("This BGP not exist")


@shutdown.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
def disable(as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    as_number_str = str(as_number)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
            field = ADMIN_STATUS
            value = 'true'
            _set_bgp_config(r,key,field,value)

        else: 
            ctx.fail("This BGP not exist")






@neighbor.group(cls=clicommon.AbbreviationGroup)
def ebgp_multihop():
    """Allow EBGP neighbors not on directly connected networks"""
    pass

@ebgp_multihop.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
@click.argument('maximum_hop',metavar='<maximum-hop>',type=int,required=True)
def add(as_number,neighbor_address,maximum_hop):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if maximum_hop>255 or maximum_hop<1:
        ctx.fail("maximum hop count (1-255)")
        return
    
    as_number_str = str(as_number)
    maximum_hop_str = str(maximum_hop)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
        
            value = {
                EBGP_MULTIHOP:         'true',
                EBGP_MULTIHOP_TTL:      maximum_hop_str
            }

            _hmset_field_value(r,key,value)

        else: 
            ctx.fail("This BGP not exist")


@ebgp_multihop.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
def remove(as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)

            field = EBGP_MULTIHOP
            field2 = EBGP_MULTIHOP_TTL
            _del_bgp_config(r,key,field)
            _del_bgp_config(r,key,field2)

        else: 
            ctx.fail("This BGP not exist")






@neighbor.group(cls=clicommon.AbbreviationGroup)
def remote_as():
    """Specify a BGP neighbor"""
    pass

@remote_as.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('remote_as_number',metavar='<remote-as-number>',type=int, required=True)
@click.option('--neighbor-address',metavar='<neighbor-address>', default=None,help='Neighbor address')
def add(as_number,remote_as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if remote_as_number>4294967295 or remote_as_number< 1:
        ctx.fail("remove AS number fault (1-4294967295)")
        return


    if neighbor_address is None:
        ctx.fail("Neighbor target error")

    if neighbor_address is not None:
        if check_route_id(neighbor_address) == False:
            ctx.fail("ip address fault")
            return

    as_number_str = str(as_number)
    remove_as_number_str = str(remote_as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
            field = NEIGHBOR_ASN
            value = remove_as_number_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@remote_as.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
def remove(as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            BGP_NEIGHBOR_AF_NODEFAULT_keys = BGP_NEIGHBOR_AF_NODEFAULT+'|'+neighbor_address+'|*'
            _del_bgp_keys(r,BGP_NEIGHBOR_AF_NODEFAULT_keys)


            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
            field = NEIGHBOR_ASN
            _del_bgp_config(r,key,field)

        else: 
            ctx.fail("This BGP not exist")


@remote_as.group(cls=clicommon.AbbreviationGroup)
def external():
    """External BGP peer"""
    pass

@external.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
def enable(as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
            field = NEIGHBOR_ASN
            value = 'external'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")
    

@external.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('neighbor_address',metavar='<neighbor-address>', required=True)
def disable(as_number,neighbor_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_BGP_NEIGHBOR_NODEFAULT(neighbor_address)
            field = NEIGHBOR_ASN
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")











@bgp.group(cls=clicommon.AbbreviationGroup)
def coalesce_time():
    """Subgroup coalesce timer"""
    pass

@coalesce_time.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('number',metavar='<number>',type=int, required=True)
def add(as_number,number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if number>4294967295 or number< 0:
        ctx.fail("number fault (0-4294967295)")
        return

    as_number_str = str(as_number)
    number_str = str(number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = COALESCE_TIME
            value = number_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@coalesce_time.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = COALESCE_TIME
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")









@bgp.group(cls=clicommon.AbbreviationGroup)
def read_quanta():
    """How many packets to read from peer socket per I/O cycle"""
    pass

@read_quanta.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('number',metavar='<number>',type=int, required=True)
def add(as_number,number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if number>10 or number< 1:
        ctx.fail("number fault (1-10)")
        return

    as_number_str = str(as_number)
    number_str = str(number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = READ_QUANTA
            value = number_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@read_quanta.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = READ_QUANTA
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")









@bgp.group(cls=clicommon.AbbreviationGroup)
def write_quanta():
    """How many packets to write to peer socket per run"""
    pass

@write_quanta.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('number',metavar='<number>',type=int, required=True)
def add(as_number,number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if number>64 or number< 1:
        ctx.fail("number fault (1-64)")
        return

    as_number_str = str(as_number)
    number_str = str(number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = WRITE_QUANTA
            value = number_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@write_quanta.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = WRITE_QUANTA
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")












# bgp as-number
@bgp.group(cls=clicommon.AbbreviationGroup)
#@click.option('-v', '--verbose', is_flag=True, help="Enable verbose output")
def as_number():
    """AS number"""
    pass

@as_number.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def add(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    if as_number>4294967295 or as_number< 1 :
        ctx.fail("AS number fault (1-4294967295)")
        return
    as_number_str = str(as_number)
    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    for namespace in namespaces:   
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        asn = _check_bgp_as_number_exist(r,BGP_GLOBALS+'*')
        if asn == '':
            key = assemble_BGP_GLOBALS(as_number_str)
            # vrfkey = VRF_KEY+'|default'
            # vrfield = 'name'
            # vrfname = 'default'
            # _set_bgp_config(r,vrfkey,vrfield,vrfname)
            _set_bgp_as_number(r,key,as_number_str)
            continue
        if asn == as_number_str:
            continue
        else:
            ctx = click.get_current_context()
            ctx.fail("BGP is already running")
            continue


@as_number.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            _del_bgp_as_number(r,key)
        else:
            ctx.fail("This BGP not exist")


# bgp router-id
@bgp.group(cls=clicommon.AbbreviationGroup)
#@click.option('-v', '--verbose', is_flag=True, help="Enable verbose output")
def router_id():
    """Override configured router identifier"""
    pass

@router_id.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('router-id',metavar='<router-id>', required=True)
def add(as_number,router_id):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    if check_route_id(router_id) == False:
        ctx.fail("router-id fault")
        return
    

    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            r = redis.Redis(host='127.0.0.1',port=6379,db=4)
            key = assemble_BGP_GLOBALS(as_number_str)
            field = ROUTER_ID
            #_set_bgp_config(r,key,field,router_id)
            _set_bgp_config(r,key,field,router_id)
        else:
            ctx.fail("This BGP not exist")


@router_id.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
#@click.argument('router-id',metavar='<router-id>', required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            r = redis.Redis(host='127.0.0.1',port=6379,db=4)
            key = assemble_BGP_GLOBALS(as_number_str)
            field = ROUTER_ID
            _del_bgp_config(r,key,field)
        else:
            ctx.fail("This BGP not exist")

# bgp address-family
@bgp.group(cls=clicommon.AbbreviationGroup)
def address_family():
    """disposition Address Family command mode"""
    pass

@address_family.group(cls=clicommon.AbbreviationGroup)
def redistribute():
    """Redistribute information from another routing protocol"""
    pass

@redistribute.group(cls=clicommon.AbbreviationGroup)
def connected():
    """Connected routes (directly attached subnet or host)"""

    pass

@connected.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.option('--metric', type=int, default=None, help='Metric for redistributed routes')
@click.option('--route-map',metavar='<route-map>',default=None)
def add(as_number,address_family,address_family_modifier,metric,route_map):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return
    
    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    if metric is not None:
        if metric>4294967295 or metric< 0:
            ctx.fail("metric fault (0-4294967295)")
            return
        metric_str = str(metric)

    # 参数route-map没做检查

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    src = 'connected'
    dir = 'bgp'
    connectkey = assemble_ROUTE_REDISTRIBUTE(src,dir,address_family)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)

        if _check_route_redistribute_key(r,connectkey):
            ctx.fail("Current configuration object was deleted by another process.")
            return 
        

        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:

            value = {
                SRC_PROTOCO:     'connected',
                DST_PROTOCOL:    'bgp',
                ADDR_FAMILY:     address_family,
            }
           
            if metric is not None:
                value[METRIC] = metric_str
            if route_map is not None:
                value[ROUTE_MAP] = route_map
            _hmset_field_value(r,connectkey,value)
        else:
            ctx.fail("This BGP not exist")
        

@connected.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
def remove(as_number,address_family,address_family_modifier):

    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return
    
    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    src = 'connected'
    dir = 'bgp'
    connectkey = assemble_ROUTE_REDISTRIBUTE(src,dir,address_family)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)

        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue

        if bgp_asn == as_number_str:
            _del_bgp_key(r,connectkey)
        else:
            ctx.fail("This BGP not exist")





@redistribute.group(cls=clicommon.AbbreviationGroup)
def static():
    """Statically configured routes"""
    pass

@static.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.option('--metric', type=int, default=None, help='Metric for redistributed routes')
@click.option('--route-map',metavar='<route-map>',default=None)
def add(as_number,address_family,address_family_modifier,metric,route_map):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return
    
    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    if metric is not None:
        if metric>4294967295 or metric< 0:
            ctx.fail("metric fault (0-4294967295)")
            return
        metric_str = str(metric)

    # 参数route-map没做检查

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    src = 'static'
    dir = 'bgp'
    connectkey = assemble_ROUTE_REDISTRIBUTE(src,dir,address_family)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)

        if _check_route_redistribute_key(r,connectkey):
            ctx.fail("Current configuration object was deleted by another process.")
            return 
        

        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:

            value = {
                SRC_PROTOCO:     'connected',
                DST_PROTOCOL:    'bgp',
                ADDR_FAMILY:     address_family,
            }
           
            if metric is not None:
                value[METRIC] = metric_str
            if route_map is not None:
                value[ROUTE_MAP] = route_map
            _hmset_field_value(r,connectkey,value)
        else:
            ctx.fail("This BGP not exist")
        

@static.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
def remove(as_number,address_family,address_family_modifier):

    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return
    
    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    src = 'static'
    dir = 'bgp'
    connectkey = assemble_ROUTE_REDISTRIBUTE(src,dir,address_family)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)

        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue

        if bgp_asn == as_number_str:
            _del_bgp_key(r,connectkey)
        else:
            ctx.fail("This BGP not exist")








@address_family.group(cls=clicommon.AbbreviationGroup)
def maximum_paths():
    """Forward packets over multiple paths"""
    pass


@maximum_paths.group(cls=clicommon.AbbreviationGroup)
def ibgp():
    """iBGP-multipath"""
    pass


@ibgp.group(cls=clicommon.AbbreviationGroup)
def equal_cluster_length():
    """Match the cluster length"""
    pass


@equal_cluster_length.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('number-of-paths',metavar='<number-of-paths>',type=int, required=True)
#@click.argument('equal-cluster-length',metavar='<equal-cluster-length>',)
def enable(as_number,address_family,address_family_modifier,number_of_paths):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    if number_of_paths>256 or number_of_paths< 1:
        ctx.fail("number-of-paths fault (1-256)")
        return
    
    as_number_str = str(as_number)
    number_of_paths_str = str(number_of_paths)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:  
            key = assemble_BGP_GLOBALS_AF(address_family.upper()+'_'+address_family_modifier.upper())

            value = {
                MAX_IBGP_PATHS:     number_of_paths_str,
                IBGP_EQUAL_CLUSTER_LEN:   'true'
            }

            _hmset_field_value(r,key,value)
        else:
            ctx.fail("This BGP not exist")



@equal_cluster_length.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)

def disable(as_number,address_family,address_family_modifier):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()

        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF(address_family.upper()+'_'+address_family_modifier.upper())
            field2 = IBGP_EQUAL_CLUSTER_LEN
            _del_bgp_config(r,key,field2)
        else:
            ctx.fail("This BGP not exist")




@ibgp.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('number-of-paths',metavar='<number-of-paths>',type=int, required=True)
def add(as_number,address_family,address_family_modifier,number_of_paths):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    if number_of_paths>256 or number_of_paths< 1:
        ctx.fail("number-of-paths fault (1-256)")
        return
    
    as_number_str = str(as_number)
    number_of_paths_str = str(number_of_paths)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF(address_family.upper()+'_'+address_family_modifier.upper())
            field = MAX_IBGP_PATHS
            _set_bgp_config(r,key,field,number_of_paths_str)
        else:
            ctx.fail("This BGP not exist")




@ibgp.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
def remove(as_number,address_family,address_family_modifier):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF(address_family.upper()+'_'+address_family_modifier.upper())
            field = MAX_IBGP_PATHS
            field2 = IBGP_EQUAL_CLUSTER_LEN
            _del_bgp_config(r,key,field)
            if _get_bgp_config(r,key,field):
                _del_bgp_config(r,key,field2)
        else:
            ctx.fail("This BGP not exist")


@maximum_paths.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('number-of-paths',metavar='<number-of-paths>',type=int, required=True)
def add(as_number,address_family,address_family_modifier,number_of_paths):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    if number_of_paths>256 or number_of_paths< 1:
        ctx.fail("number-of-paths fault (1-256)")
        return

    number_of_paths_str = str(number_of_paths)
    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()

        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF(address_family.upper()+'_'+address_family_modifier.upper())
            field = MAX_EBGP_PATHS
            _set_bgp_config(r,key,field,number_of_paths_str)

        else:
            ctx.fail("This BGP not exist")



@maximum_paths.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
def remove(as_number,address_family,address_family_modifier):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF(address_family.upper()+'_'+address_family_modifier.upper())
            field = MAX_EBGP_PATHS
            _del_bgp_config(r,key,field)
        else:
            ctx.fail("This BGP not exist")







@address_family.group(cls=clicommon.AbbreviationGroup)
def neighbor():
    """Specify neighbor router"""
    pass

@neighbor.group(cls=clicommon.AbbreviationGroup)
def activate():
    """Enable the Address Family for this Neighbor"""
    pass

@activate.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('neighbor',metavar='<A.B.C.D/M|X:X::X:X/M>', required=True)
def enable(as_number,address_family,address_family_modifier,neighbor):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查

    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 

        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_NEIGHBOR_AF_NODEFAULT(neighbor,(address_family.upper()+'_'+address_family_modifier.upper()))
            field = ADMIN_STATUS
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else:
            ctx.fail("This BGP not exist")


@activate.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('neighbor',metavar='<A.B.C.D|X:X::X:X>', required=True)
def disable(as_number,address_family,address_family_modifier,neighbor):
    
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查

    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    as_number_str = str(as_number)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_NEIGHBOR_AF_NODEFAULT(neighbor,(address_family.upper()+'_'+address_family_modifier.upper()))
            field = ADMIN_STATUS
            _del_bgp_config(r,key,field)
        else:
            ctx.fail("This BGP not exist")


@address_family.group(cls=clicommon.AbbreviationGroup)
def network():
    """Specify a network to announce via BGP"""
    pass



@network.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('network',metavar='<A.B.C.D/M|X:X::X:X/M>', required=True)
def add(as_number,address_family,address_family_modifier,network):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    as_number_str = str(as_number)
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF_NETWORK((address_family.upper()+'_'+address_family_modifier.upper()) , network)
            field = IP_PREFIX 
            _set_bgp_config(r,key,field,network)
        else:
            ctx.fail("This BGP not exist")
    

@network.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('address-family',metavar='<ipv4|ipv6>', required=True)
@click.argument('address-family-modifier',metavar='<multicast|unicast>', required=True)
@click.argument('network',metavar='<A.B.C.D/M|X:X::X:X/M>', required=True)
def remove(as_number,address_family,address_family_modifier,network):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]

    #参数检查，但是ip地址没有做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if address_family != 'ipv4' and address_family != 'ipv6':
        ctx.fail("address family error")
        return

    if address_family_modifier != 'multicast' and address_family_modifier != 'unicast':
        ctx.fail("address family modifier error")
        return 
    
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    as_number_str = str(as_number)

    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS_AF_NETWORK((address_family.upper()+'_'+address_family_modifier.upper()) , network)
            field = IP_PREFIX
            _del_bgp_config(r,key,field)
        else:
            ctx.fail("This BGP not exist")


@bgp.group(cls=clicommon.AbbreviationGroup)
def bgp():
    """BGP information"""
    pass

@bgp.group(cls=clicommon.AbbreviationGroup)
def suppress_duplicates():
    """Suppress duplicate updates if the route actually not changed"""
    pass

@suppress_duplicates.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = SUPPRE_DUPLICATES
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@suppress_duplicates.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = SUPPRE_DUPLICATES
            value = 'false'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")







@bgp.group(cls=clicommon.AbbreviationGroup)
def suppress_fib_pending():
    """Advertise only routes that are programmed in kernel to peers"""
    pass

@suppress_fib_pending.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = SUPPRESS_FIB_PENDING
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@suppress_fib_pending.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = SUPPRESS_FIB_PENDING
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")









@bgp.group(cls=clicommon.AbbreviationGroup)
def ebgp_requires_policy():
    """Require in and out policy for eBGP peers (RFC8212)"""
    pass


@ebgp_requires_policy.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = EBGP_REQUIRES_POLICY
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@ebgp_requires_policy.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = EBGP_REQUIRES_POLICY
            value = "false"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")













@bgp.group(cls=clicommon.AbbreviationGroup)
def max_med():
    """Advertise routes with max-med"""
    pass







@max_med.group(cls=clicommon.AbbreviationGroup)
def on_startup():
    """Effective on a startup"""
    pass


@max_med.group(cls=clicommon.AbbreviationGroup)
def administrative():
    """Administratively applied,  for an indefinite period"""
    pass

@administrative.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.option('--max-med-value',type=int, default=None, help='Max MED value to be used')
def enable(as_number,max_med_value):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if max_med_value is not None:
        if max_med_value>4294967295 or max_med_value< 0:
            ctx.fail("max_med_value fault (0-4294967295)")
            return
        max_med_value_str = str(max_med_value)

    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            value = {
                    MAX_MED_ADMIN:       'true',
                }
            if max_med_value is not None:
                value[MAX_MED_ADMIN_VALUE] = max_med_value_str
            
            _hmset_field_value(r,key,value)

        else:
            ctx.fail("This BGP not exist")

    

@administrative.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MAX_MED_ADMIN
            field2 = MAX_MED_ADMIN_VALUE
            _del_bgp_config(r,key,field)
            _del_bgp_config(r,key,field2)








@on_startup.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('time-max-med',metavar='<time-max-med>',type=int, required=True)
@click.option('--value', type=int, default=None, help='This is an optional value for med (0-4294967295)')
def add(as_number,time_max_med,value):
    
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if time_max_med>86400 or time_max_med< 5:
        ctx.fail("number fault (5-86400)")
        return

    if value is not None:
        if value>4294967295 or value< 0:
            ctx.fail("value fault (0-4294967295)")
            return
        value_str = str(value)
    

    as_number_str = str(as_number)
    number_str = str(time_max_med)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MAS_MED_TIME
            v = number_str
            _set_bgp_config(r,key,field,v)
            if value is not None:
                field2 = MAX_MED_VAL
                v2 = value_str
                _set_bgp_config(r,key,field2,v2)
        else: 
            ctx.fail("This BGP not exist")
    
@on_startup.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field1 = MAS_MED_TIME
            field2 = MAX_MED_VAL
            _del_bgp_config(r,key,field1)
            _del_bgp_config(r,key,field2)
        else: 
            ctx.fail("This BGP not exist")










@bgp.group(cls=clicommon.AbbreviationGroup)
def default():
    """Configure BGP defaults"""
    pass


@default.group(cls=clicommon.AbbreviationGroup)
def subgroup_pkt_queue_max():
    """subgroup-pkt-queue-max"""
    pass

@subgroup_pkt_queue_max.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('number',metavar='<number>',type=int, required=True)
def add(as_number,number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if number>100 or number< 20:
        ctx.fail("number fault (20-100)")
        return

    as_number_str = str(as_number)
    number_str = str(number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEF_SUBGROUP_PKT_QUE_MAX
            value = number_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@subgroup_pkt_queue_max.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEF_SUBGROUP_PKT_QUE_MAX
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")







@default.group(cls=clicommon.AbbreviationGroup)
def shutdown():
    """Apply administrative shutdown to newly configured peers"""
    pass

@shutdown.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_SHUTDOWN
            value = "true"
            _set_bgp_config(r,key,field,value)


@shutdown.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_SHUTDOWN
            _del_bgp_config(r,key,field)








@default.group(cls=clicommon.AbbreviationGroup)
def show_hostname():
    """Show hostname in certain command outputs"""
    pass

@show_hostname.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_SHOW_HOSTNAME
            value = "true"
            _set_bgp_config(r,key,field,value)



@show_hostname.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_SHOW_HOSTNAME
            _del_bgp_config(r,key,field)












@default.group(cls=clicommon.AbbreviationGroup)
def local_preference():
    """local preference (higher=more preferred)"""
    pass

@local_preference.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('local-preference',metavar='<local-preference>',type=int, required=True)
def add(as_number,local_preference):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if local_preference>4294967295 or local_preference< 0:
        ctx.fail("local preference fault (0-4294967295)")
        return
    
    as_number_str = str(as_number)
    local_preference_str = str(local_preference)
    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_LOCAL_PREFERENCE
            value = local_preference_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")




@local_preference.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_LOCAL_PREFERENCE
            
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")






@default.group(cls=clicommon.AbbreviationGroup)
def ipv4_unicast():
    """Activate ipv4-unicast for a peer by default"""
    pass

@ipv4_unicast.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_IPV4_UNICAST
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@ipv4_unicast.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DEFAULT_IPV4_UNICAST
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")










@bgp.group(cls=clicommon.AbbreviationGroup)
def deterministic_med():
    """Pick the best-MED path among paths advertised from the neighboring AS"""
    pass


@deterministic_med.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DETERMINISTIC_MED
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@deterministic_med.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = DETERMINISTIC_MED
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")














@bgp.group(cls=clicommon.AbbreviationGroup)
def listen():
    """BGP Dynamic Neighbors listen commands"""
    pass

@listen.group(cls=clicommon.AbbreviationGroup)
def limit():
    """Maximum number of BGP Dynamic Neighbors that can be created"""
    pass

@limit.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('limit_number',metavar='<limit_number>',type=int, required=True)
def add(as_number,limit_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if limit_number>65535 or limit_number< 1:
        ctx.fail("limit number fault (1-65535)")
        return

    as_number_str = str(as_number)
    limit_number_str = str(limit_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MAX_DYNAMIC_NEIGHBORS
            value = limit_number_str
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@limit.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return

    as_number_str = str(as_number)

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MAX_DYNAMIC_NEIGHBORS
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")


















@bgp.group(cls=clicommon.AbbreviationGroup)
def graceful_shutdown():
    """Graceful shutdown parameters"""
    pass

@graceful_shutdown.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GRACEFUL_SHUTDOWN
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@graceful_shutdown.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GRACEFUL_SHUTDOWN
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")











@bgp.group(cls=clicommon.AbbreviationGroup)
def disable_ebgp_connected_route_check():
    """Disable checking if nexthop is connected on ebgp sessions"""
    pass

@disable_ebgp_connected_route_check.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = NO_EBGP_CONNECT_RT_CHECK
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")



@disable_ebgp_connected_route_check.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = NO_EBGP_CONNECT_RT_CHECK
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")








@bgp.group(cls=clicommon.AbbreviationGroup)
def route_reflector():
    """Allow modifications made by out route-map"""
    pass

@route_reflector.group(cls=clicommon.AbbreviationGroup)
def allow_outbound_policy():
    """on ibgp neighbors"""
    pass

@allow_outbound_policy.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = RR_ALLOW_OUT_POLICY
            value = "true"
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@allow_outbound_policy.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = RR_ALLOW_OUT_POLICY
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")










@bgp.group(cls=clicommon.AbbreviationGroup)
def cluster_id():
    """cluster-id  Configure Route-Reflector Cluster-id"""
    pass

@cluster_id.group(cls=clicommon.AbbreviationGroup)
def ip_address():
    """Route-Reflector Cluster-id in IP address format"""
    pass

@ip_address.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('ip-address',metavar='<ip-address>', required=True)
def add(as_number,ip_address):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    if check_route_id(ip_address) ==False:
        ctx.fail("ip_address fault")
        return 

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = RR_CLUSTER_ID
            value = ip_address
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@ip_address.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = RR_CLUSTER_ID
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")







@bgp.group(cls=clicommon.AbbreviationGroup)
def log_neighbor_changes():
    """log-neighbor-changes  Log neighbor up/down and reset reason"""
    pass

@log_neighbor_changes.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = LOG_NBR_STATE_CHANGES
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@log_neighbor_changes.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = LOG_NBR_STATE_CHANGES
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")



@bgp.group(cls=clicommon.AbbreviationGroup)
def bestpath():
    """Change the default bestpath selection"""
    pass








@bestpath.group(cls=clicommon.AbbreviationGroup)
def med():
    """MED attribute"""
    pass


@med.group(cls=clicommon.AbbreviationGroup)
def missing_as_worst():
    """Treat missing MED as the least preferred one"""
    pass

@missing_as_worst.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MED_MISS_AS_WORST
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@missing_as_worst.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MED_MISS_AS_WORST
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")








@med.group(cls=clicommon.AbbreviationGroup)
def confed():
    """Compare MED among confederation paths"""
    pass

@confed.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MED_CONFED
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@confed.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = MED_CONFED
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")









@bestpath.group(cls=clicommon.AbbreviationGroup)
def compare_routerid():
    """Compare router-id for identical EBGP paths"""
    pass

@compare_routerid.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = EXTERNAL_COM_ROUTER_ID
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@compare_routerid.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = EXTERNAL_COM_ROUTER_ID
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")

@bestpath.group(cls=clicommon.AbbreviationGroup)
def as_path():
    """AS-path attribute"""
    pass


@as_path.group(cls=clicommon.AbbreviationGroup)
def multipath_relax():
    """Allow load sharing across routes that have different AS paths (but same length)"""
    pass



@multipath_relax.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = LOAD_BALANCE_MP_RELAX
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@multipath_relax.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field1 = LOAD_BALANCE_MP_RELAX
            field_as_set = AS_PATH_MP_AS_SET
            _del_bgp_config(r,key,field1)
            _del_bgp_config(r,key,field_as_set)
        else: 
            ctx.fail("This BGP not exist")








@multipath_relax.group(cls=clicommon.AbbreviationGroup)
def as_set():
    """Generate an AS_SET"""
    pass

@as_set.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    

    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = AS_PATH_MP_AS_SET
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@as_set.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = AS_PATH_MP_AS_SET
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")





@as_path.group(cls=clicommon.AbbreviationGroup)
def confed():
    """AS-path attribute"""
    pass

@confed.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = COMPARE_CONFED_AS_PATH
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@confed.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = COMPARE_CONFED_AS_PATH
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")









@as_path.group(cls=clicommon.AbbreviationGroup)
def ignore():
    """Ignore as-path length in selecting a route"""
    pass

@ignore.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = IGNORE_AS_PATH_LENGTH
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@ignore.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = IGNORE_AS_PATH_LENGTH
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")



@bgp.group(cls=clicommon.AbbreviationGroup)
def always_compare_med():
    """Allow comparing MED from different neighbors"""
    pass

@always_compare_med.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = ALWAYS_COMPARE_MED
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")

@always_compare_med.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = ALWAYS_COMPARE_MED
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")





@bgp.group(cls=clicommon.AbbreviationGroup)
def graceful_restart():
    """Graceful restart configuration parameters"""
    pass

@graceful_restart.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']

    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GRACEFUL_RESTART_ENABLE
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")
        
@graceful_restart.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GRACEFUL_RESTART_ENABLE
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")


@graceful_restart.group(cls=clicommon.AbbreviationGroup)
def preserve_fw_state():
# @click.argument('as-number',metavar='<as-number>',type=int, required=True)
    pass

@preserve_fw_state.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def enable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GR_PRESERVE_FW_STATE
            value = 'true'
            _set_bgp_config(r,key,field,value)
        else: 
            ctx.fail("This BGP not exist")


@preserve_fw_state.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def disable(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)
    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue
        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GR_PRESERVE_FW_STATE
            _del_bgp_config(r,key,field)
        else: 
            ctx.fail("This BGP not exist")


@graceful_restart.group(cls=clicommon.AbbreviationGroup)
def restart_time():
# @click.argument('as-number',metavar='<as-number>',type=int, required=True)
    pass

@restart_time.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('delay-value',metavar='<delay_value>',type=int, required=True)
def add(as_number,delay_value):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if delay_value>4095 or delay_value<0:
        ctx.fail("delay value fault (0-4095)")
        return
    
    as_number_str = str(as_number)
    delay_value_str = str(delay_value)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue

        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GR_RESTART_TIME
            value = delay_value_str
            _set_bgp_config(r,key,field,value)
        else:
            ctx.fail("This BGP not exist")

@restart_time.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue

        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GR_RESTART_TIME
            _del_bgp_config(r,key,field)
        else:
            ctx.fail("This BGP not exist")




@graceful_restart.group(cls=clicommon.AbbreviationGroup)
def stalepath_time():
# @click.argument('as-number',metavar='<as-number>',type=int, required=True)
    pass

@stalepath_time.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
@click.argument('delay-value',metavar='<delay_value>',type=int, required=True)
def add(as_number,delay_value):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    if delay_value>4095 or delay_value< 1:
        ctx.fail("delay-number fault (1-4095)")
        return
    
    as_number_str = str(as_number)
    delay_value_str = str(delay_value)
    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue

        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GR_STALE_ROUTES_TIME
            value = delay_value_str
            _set_bgp_config(r,key,field,value)
        else:
            ctx.fail("This BGP not exist")



@stalepath_time.command()
@click.argument('as-number',metavar='<as-number>',type=int, required=True)
def remove(as_number):
    ctx = click.get_current_context()
    namespaces = [DEFAULT_NAMESPACE]
    
    #参数检查：但是router-id未做检查
    if as_number>4294967295 or as_number< 1:
        ctx.fail("AS number fault (1-4294967295)")
        return
    
    as_number_str = str(as_number)

    if multi_asic.is_multi_asic():
        ns_list = multi_asic.get_all_namespaces()
        namespaces = ns_list['front_ns']
    r = redis.Redis(host='127.0.0.1',port=6379,db=4)
    for namespace in namespaces: 
        config_db =  ConfigDBConnector(use_unix_socket_path=True, namespace=namespace)
        config_db.connect()
        bgp_asn = _get_bgp_as_number(as_number_str)
        if bgp_asn == '':
            ctx.fail("BGP is null")
            continue

        if bgp_asn == as_number_str:
            key = assemble_BGP_GLOBALS(as_number_str)
            field = GR_STALE_ROUTES_TIME
            _del_bgp_config(r,key,field)
        else:
            ctx.fail("This BGP not exist")