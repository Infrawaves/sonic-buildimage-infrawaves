import click
import utilities_common.cli as clicommon
from swsscommon.swsscommon import ConfigDBConnector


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


@click.group(cls=clicommon.AliasedGroup)
def telemetry():
    """Show snmp trap server ip"""
    pass



@telemetry.group(cls=clicommon.AliasedGroup)
def dialout():
    """telemetry dialout"""
    pass

@dialout.command()
def distination():
    config_db = ConfigDBConnector()
    config_db.connect()
    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_DISTINATION)
    output = ""
    if DST_ADDR in value_get:
        temp = value_get.get(DST_ADDR)
        lst = temp.split(',')
        for i in lst:
            i_tmp = i.split(':')
            output += 'config telemetry dialout distination add ' + i_tmp[0] + ' ' + i_tmp[1] +'\n'
        click.echo(output.rstrip('\n'))

@dialout.command()
def src_ip():
    config_db = ConfigDBConnector()
    config_db.connect()
    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_GLOBAL)
    output = ""
    if value_get and value_get.get(SRC_IP):
        output += 'config telemetry dialout src-ip add ' + value_get.get(SRC_IP) + '\n'

    click.echo(output.rstrip('\n'))


@dialout.command()
def Subscription():
    config_db = ConfigDBConnector()
    config_db.connect()
    output = ""
    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_SEBSCRIPTION+SFP)
    if value_get and value_get.get(REPORT_INTERVAL):
        output += 'config telemetry dialout subscription sfp add --report_interval ' + value_get.get(REPORT_INTERVAL) + '\n'

    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_SEBSCRIPTION+LLDP)
    if value_get and value_get.get(REPORT_INTERVAL):
        output += 'config telemetry dialout subscription neighbor add --report_interval ' + value_get.get(REPORT_INTERVAL) + '\n'

    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_SEBSCRIPTION+INTERFACE_COUNTER)
    if value_get and value_get.get(REPORT_INTERVAL):
        output += 'config telemetry dialout subscription interface-counter add --report_interval ' + value_get.get(REPORT_INTERVAL) + '\n'

    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_SEBSCRIPTION+QUEUE_COUNTER)
    if value_get and value_get.get(REPORT_INTERVAL):
        output += 'config telemetry dialout subscription queue-counter add --report_interval ' + value_get.get(REPORT_INTERVAL) + '\n'

    value_get = config_db.get_entry(TELEMETRY,TELEMETRY_SEBSCRIPTION+QUEUE_COUNTER)
    if value_get and value_get.get(REPORT_INTERVAL):
        output += 'config telemetry dialout subscription performanc add --report_interval ' + value_get.get(REPORT_INTERVAL) + '\n'

    click.echo(output.rstrip('\n'))

