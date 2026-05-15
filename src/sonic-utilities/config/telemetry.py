import click
import redis
import re

import utilities_common.cli as clicommon
from .utils import log
from swsscommon.swsscommon import ConfigDBConnector
from sonic_py_common import device_info, multi_asic

#key
TELEMETRY                 = 'TELEMETRY_CLIENT'
TELEMETRY_GLOBAL          = 'Global'
TELEMETRY_DISTINATION     = 'DestinationGroup_HS'
TELEMETRY_SEBSCRIPTION    = 'Subscription_'

#field
ENCODING                  = 'encoding'
RETRY_INTERVAL            = 'retry_interval'
SRC_IP                    = 'src_ip'
UNIDIRECTIONAL            = 'unidirectional'

DST_ADDR                  = 'dst_addr'

DST_GROUP                 = 'dst_group'
PATH_TARGET               = 'path_target'
PATH                      = 'paths'
REPORT_INTERVAL           = 'report_interval'
REPORT_TYPE               = 'report_type'

SFP                       = 'HS_SFP'
LLDP                      = 'HS_LLDP'
INTERFACE_COUNTER         = 'HS_INFT_COUNTER'
QUEUE_COUNTER             = 'HS_COUNTER'
CPU_MEMORY                = 'HS_PERFORMANC'



def check_route_id(ip_address):
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'  
    if re.match(pattern, ip_address):
        octets = ip_address.split('.')
        if all(0 <= int(octet) <= 255 for octet in octets):
            return True
    return False


@click.group(cls=clicommon.AbbreviationGroup)
def telemetry():
    """telemetry"""
    pass

@telemetry.group(cls=clicommon.AbbreviationGroup)
def dialout():
    """telemetry dialout"""
    pass

@dialout.group(cls=clicommon.AbbreviationGroup)
def src_ip():
    """The source IP address of the device connection. 
    If not specified, the device management IP address will be used"""
    pass

@src_ip.command()
@click.argument("ip",metavar='<ip>',required=True)
def add(ip):
    config_db = ConfigDBConnector()
    config_db.connect()
    ctx = click.get_current_context()
    if check_route_id(ip) == False:
        ctx.fail("ip address fault")
        return

    value = {
        ENCODING:           'JSON_IETF',
        RETRY_INTERVAL:     '30',
        SRC_IP:              ip,
        UNIDIRECTIONAL:     'true',
    }

    config_db.set_entry(TELEMETRY, TELEMETRY_GLOBAL, value)


@src_ip.command()
def remove():
    config_db = ConfigDBConnector()
    config_db.connect()

    config_db.mod_entry(TELEMETRY,TELEMETRY_GLOBAL,None)








@dialout.group(cls=clicommon.AbbreviationGroup)
def distination():
    """diatination ip"""
    pass

@distination.command()
@click.argument("dis_ip",metavar='<dis_ip>',required=True)
@click.argument("port",metavar='<port>',required=True)
def add(dis_ip,port):

    config_db = ConfigDBConnector()
    config_db.connect()
    ctx = click.get_current_context()
    if check_route_id(dis_ip) == False:
        ctx.fail("ip address fault")
        return


    add_ip = dis_ip + ':' + port
    dis_ip = ''
    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_DISTINATION)


    if DST_ADDR in value_get:
        temp = value_get[DST_ADDR]
        lst = temp.split(',')
        if add_ip in lst:
            return 
        dis_ip = temp+','+ add_ip
    else:
        dis_ip = add_ip

    value = {
        DST_ADDR:     dis_ip,
    }

    config_db.set_entry(TELEMETRY, TELEMETRY_DISTINATION, value)
    

@distination.command()
@click.argument("serverip",metavar='<serveripr>',required=True)
@click.argument("port",metavar='<port>',required=True)
def remove(serverip,port):
    config_db = ConfigDBConnector()
    config_db.connect()
    ctx = click.get_current_context()
    if check_route_id(serverip) == False:
        ctx.fail("ip address fault")
        return
    
    remove_ip = serverip + ':' + port
    dis_ip = ''
    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_DISTINATION)

    if DST_ADDR not in value_get:
        return 
    
    temp = value_get[DST_ADDR]

    lst = temp.split(',')

    if remove_ip not in lst:
        return 
    
    while remove_ip in lst:
        lst.remove(remove_ip)
    

    dis_ip = ",".join(lst)

    value = {
        DST_ADDR:     dis_ip,
    }

    config_db.set_entry(TELEMETRY, TELEMETRY_DISTINATION, value)
    

@dialout.group(cls=clicommon.AbbreviationGroup)
def subscription():
    """Subscription service"""
    pass

@subscription.group(cls=clicommon.AbbreviationGroup)
def sfp():
    """Subscription sfp"""
    pass

@sfp.command()
@click.option('--report_interval',metavar='<report_interval>',default=None, help='default 5000ms')
def add(report_interval):

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + SFP

    if report_interval is None:
        report_interval_str = '5000'
    else:
        report_interval_str = report_interval
    value = {
        DST_GROUP:     'HS',
        PATH_TARGET:   'STATE_DB',
        PATH:          "TRANSCEIVER_DOM_SENSOR/Ethernet*,TRANSCEIVER_INFO/Ethernet*",
        REPORT_INTERVAL: report_interval_str,
        REPORT_TYPE:    'periodic',
    }

    config_db.set_entry(TELEMETRY, key, value)


@sfp.command()
def remove():

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + SFP

    config_db.mod_entry(TELEMETRY,key,None)

@subscription.group(cls=clicommon.AbbreviationGroup)
def neighbor():
    """Subscription neighbor"""
    pass

@neighbor.command()
@click.option('--report_interval',metavar='<report_interval>',default=None, help='default 5000ms')
def add(report_interval):

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + LLDP

    if report_interval is None:
        report_interval_str = '5000'
    else:
        report_interval_str = report_interval
    value = {
        DST_GROUP:     'HS',
        PATH_TARGET:   'OTHERS',
        PATH:          "lldp/Ethernet*",
        REPORT_INTERVAL: report_interval_str,
        REPORT_TYPE:    'periodic',
    }

    config_db.set_entry(TELEMETRY, key, value)


@sfp.command()
def remove():

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + LLDP

    config_db.mod_entry(TELEMETRY,key,None)



@subscription.group(cls=clicommon.AbbreviationGroup)
def interface_counter():
    """Subscription interface counter"""
    pass

@interface_counter.command()
@click.option('--report_interval',metavar='<report_interval>',default=None, help='default 5000ms')
def add(report_interval):

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + INTERFACE_COUNTER

    if report_interval is None:
        report_interval_str = '5000'
    else:
        report_interval_str = report_interval
    value = {
        DST_GROUP:     'HS',
        PATH_TARGET:   'COUNTERS_DB',
        PATH:          "COUNTERS/Ethernet*",
        REPORT_INTERVAL: report_interval_str,
        REPORT_TYPE:    'periodic',
    }

    config_db.set_entry(TELEMETRY, key, value)


@interface_counter.command()
def remove():

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + INTERFACE_COUNTER

    config_db.mod_entry(TELEMETRY,key,None)




@subscription.group(cls=clicommon.AbbreviationGroup)
def queue_counter():
    """Subscription queue counter"""
    pass

@queue_counter.command()
@click.option('--report_interval',metavar='<report_interval>',default=None, help='default 5000ms')
def add(report_interval):

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + QUEUE_COUNTER

    if report_interval is None:
        report_interval_str = '5000'
    else:
        report_interval_str = report_interval
    value = {
        DST_GROUP:     'HS',
        PATH_TARGET:   'COUNTERS_DB',
        PATH:          "COUNTERS/Ethernet*/Queues",
        REPORT_INTERVAL: report_interval_str,
        REPORT_TYPE:    'periodic',
    }

    config_db.set_entry(TELEMETRY, key, value)


@queue_counter.command()
def remove():

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + QUEUE_COUNTER

    config_db.mod_entry(TELEMETRY,key,None)






@subscription.group(cls=clicommon.AbbreviationGroup)
def performanc():
    """Subscription queue counter"""
    pass

@performanc.command()
@click.option('--report_interval',metavar='<report_interval>',default=None, help='default 5000ms')
def add(report_interval):

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + CPU_MEMORY

    if report_interval is None:
        report_interval_str = '5000'
    else:
        report_interval_str = report_interval
    value = {
        DST_GROUP:     'HS',
        PATH_TARGET:   'OTHERS',
        PATH:          "cpu/memory",
        REPORT_INTERVAL: report_interval_str,
        REPORT_TYPE:    'periodic',
    }

    config_db.set_entry(TELEMETRY, key, value)


@queue_counter.command()
def remove():

    config_db = ConfigDBConnector()
    config_db.connect()
    #ctx = click.get_current_context()

    key = TELEMETRY_SEBSCRIPTION + CPU_MEMORY

    config_db.mod_entry(TELEMETRY,key,None)