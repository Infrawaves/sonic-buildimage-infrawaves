import click
import utilities_common.cli as clicommon
from swsscommon.swsscommon import ConfigDBConnector


# SNMP TRAP KEY
SNMP_TRAP_SERVER_IP_PORT    = "SNMP_TRAP_SERVER"

#snmp trap field

SERVER_IP_PORT       = "serverip_port"

@click.group(cls=clicommon.AliasedGroup)
def snmp_trap():
    """Show snmp trap server ip"""
    pass

@snmp_trap.command()
def server():
    config_db = ConfigDBConnector()
    config_db.connect()

    keys = config_db.get_keys(SNMP_TRAP_SERVER_IP_PORT)
    output = ""
    for key in keys:
        result = key.split(':')
        output += "config snmp-trap add " + result[0] + ' --port ' + result[1] + '\n'

    click.echo(output.rstrip('\n'))