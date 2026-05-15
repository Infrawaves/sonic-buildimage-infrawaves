import click
import ipaddress
import re
from swsscommon.swsscommon import ConfigDBConnector
from .validated_config_db_connector import ValidatedConfigDBConnector
from jsonpatch import JsonPatchConflict
from jsonpointer import JsonPointerException
import utilities_common.cli as clicommon

#
# [ COMMANDS BY INFRAWAVES START ]
#

# CFG_TC_TO_QUEUE_MAP_TABLE_NAME,
# CFG_SCHEDULER_TABLE_NAME,
# CFG_DSCP_TO_TC_MAP_TABLE_NAME,
# CFG_MPLS_TC_TO_TC_MAP_TABLE_NAME,
# CFG_DOT1P_TO_TC_MAP_TABLE_NAME,
# CFG_QUEUE_TABLE_NAME,
# CFG_PORT_QOS_MAP_TABLE_NAME,
# CFG_WRED_PROFILE_TABLE_NAME,
# CFG_TC_TO_PRIORITY_GROUP_MAP_TABLE_NAME,
# CFG_PFC_PRIORITY_TO_PRIORITY_GROUP_MAP_TABLE_NAME,
# CFG_PFC_PRIORITY_TO_QUEUE_MAP_TABLE_NAME,
# CFG_DSCP_TO_FC_MAP_TABLE_NAME,
# CFG_EXP_TO_FC_MAP_TABLE_NAME,
# CFG_TC_TO_DOT1P_MAP_TABLE_NAME,
# CFG_TC_TO_DSCP_MAP_TABLE_NAME

# ALL
# cmd: qosmap tc_to_queue
# cmd: qosmap dscp_to_tc
# cmd: qosmap mpls_to_tc
# cmd: qosmap dot1p_to_tc
# cmd: qosmap tc_to_pg
# cmd: qosmap pfc_priority_to_pg
# cmd: qosmap pfc_priority_to_queue
# cmd: qosmap dscp_to_fc [done]
# cmd: qosmap exp_to_fc
# cmd: qosmap tc_to_dot1p
# cmd: qosmap tc_to_dscp

# cmd: qosmap scheduler
# cmd: qosmap queue
# cmd: qosmap port_qosmap
# cmd: qosmap wred_profile


@click.group()
@click.pass_context
def qosmap(ctx):
    """QoS map command line"""
    config_db = ConfigDBConnector()
    config_db.connect()
    ctx.obj = {'db': config_db}

@qosmap.group()
@click.pass_context
def dscp_to_tc(ctx):
    """Qos map for DSCP to TC"""
    pass

# cmd: qosmap set dscp_to_tc
@dscp_to_tc.command("add")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('dscp', metavar='<dscp>', required=True, type=click.IntRange(0, 63))
@click.argument('tc', metavar='<tc>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def add(ctx, map_name, dscp, tc):
    """Add or modify qos map for DSCP to TC"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    config_db.mod_entry("DSCP_TO_TC_MAP", map_name, {str(dscp): tc})
dscp_to_tc.add_command(add)


# cmd: qosmap unset dscp_to_tc
@dscp_to_tc.command("unset")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('dscp', metavar='<dscp>', required=True, type=click.IntRange(0, 63))
@click.pass_context
def unset(ctx, map_name, dscp):
    """Unset qos map for DSCP to TC"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    
    map_entry = config_db.get_entry("DSCP_TO_TC_MAP", map_name)
    if str(dscp) in map_entry:
        map_entry.pop(str(dscp))

    if not map_entry:
        existing_ports_map = config_db.get_table("PORT_QOS_MAP")
        for k, v in existing_ports_map.items():
            port = k
            referenced_profile = v.get('dscp_to_tc_map')
            if referenced_profile and referenced_profile == map_name:
                ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))
        config_db.set_entry("DSCP_TO_TC_MAP", map_name, None)
    else:
        config_db.set_entry("DSCP_TO_TC_MAP", map_name, map_entry)

dscp_to_tc.add_command(unset)

# cmd: qosmap dscp_to_tc remove 
@dscp_to_tc.command("remove")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.pass_context
def remove(ctx, map_name):
    """Remove qos map for DSCP to TC"""

    config_db = ValidatedConfigDBConnector(ctx.obj['db'])

    map_entry = config_db.get_entry("DSCP_TO_TC_MAP", map_name)
    if not map_entry:
        return

    existing_ports_map = config_db.get_table("PORT_QOS_MAP")
    for k, v in existing_ports_map.items():
        port = k
        referenced_profile = v.get('dscp_to_tc_map')
        if referenced_profile and referenced_profile == map_name:
            ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))

    config_db.set_entry("DSCP_TO_TC_MAP", map_name, None)

dscp_to_tc.add_command(remove)

@qosmap.group()
@click.pass_context
def tc_to_queue(ctx):
    """Qos map for TC to Queue"""
    pass

# cmd: qosmap set tc_to_queue
@tc_to_queue.command("add")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('tc', metavar='<tc>', required=True, type=click.IntRange(0, 7))
@click.argument('queue', metavar='<queue>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def add(ctx, map_name, tc, queue):
    """Add or modify qos map for TC to Queue"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    config_db.mod_entry("TC_TO_QUEUE_MAP", map_name, {str(tc): queue})
tc_to_queue.add_command(add)

# cmd: qosmap unset tc_to_queue
@tc_to_queue.command("unset")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('tc', metavar='<tc>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def unset(ctx, map_name, tc):
    """Unset qos map for TC to Queue"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    
    map_entry = config_db.get_entry("TC_TO_QUEUE_MAP", map_name)
    if str(tc) in map_entry:
        map_entry.pop(str(tc))

    if not map_entry:
        existing_ports_map = config_db.get_table("PORT_QOS_MAP")
        for k, v in existing_ports_map.items():
            port = k
            referenced_profile = v.get('tc_to_queue_map')
            if referenced_profile and referenced_profile == map_name:
                ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))
        config_db.set_entry("TC_TO_QUEUE_MAP", map_name, None)
    else:
        config_db.set_entry("TC_TO_QUEUE_MAP", map_name, map_entry)

tc_to_queue.add_command(unset)

# cmd: qosmap remove tc_to_queue
@tc_to_queue.command("remove")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.pass_context
def remove(ctx, map_name):
    """Remove qos map for TC to Queue"""

    config_db = ValidatedConfigDBConnector(ctx.obj['db'])

    map_entry = config_db.get_entry("TC_TO_QUEUE_MAP", map_name)
    if not map_entry:
        return

    existing_ports_map = config_db.get_table("PORT_QOS_MAP")
    for k, v in existing_ports_map.items():
        port = k
        referenced_profile = v.get('tc_to_queue_map')
        if referenced_profile and referenced_profile == map_name:
            ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))

    config_db.set_entry("TC_TO_QUEUE_MAP", map_name, None)

tc_to_queue.add_command(remove)

@qosmap.group()
@click.pass_context
def tc_to_pg(ctx):
    """Qos map for TC to priority-group"""
    pass

# cmd: qosmap set tc_to_pg
@tc_to_pg.command("add")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('tc', metavar='<tc>', required=True, type=click.IntRange(0, 7))
@click.argument('pg', metavar='<pg>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def add(ctx, map_name, tc, pg):
    """Add or modify qos map for TC to priority-group"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    config_db.mod_entry("TC_TO_PRIORITY_GROUP_MAP", map_name, {str(tc): pg})
tc_to_pg.add_command(add)

# cmd: qosmap unset tc_to_pg
@tc_to_pg.command("unset")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('tc', metavar='<tc>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def unset(ctx, map_name, tc):
    """Unset qos map for TC to priority-group"""

    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    
    map_entry = config_db.get_entry("TC_TO_PRIORITY_GROUP_MAP", map_name)
    if str(tc) in map_entry:
        map_entry.pop(str(tc))

    if not map_entry:
        existing_ports_map = config_db.get_table("PORT_QOS_MAP")
        for k, v in existing_ports_map.items():
            port = k
            referenced_profile = v.get('tc_to_pg_map')
            if referenced_profile and referenced_profile == map_name:
                ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))
        config_db.set_entry("TC_TO_PRIORITY_GROUP_MAP", map_name, None)
    else:
        config_db.set_entry("TC_TO_PRIORITY_GROUP_MAP", map_name, map_entry)
tc_to_pg.add_command(unset)

# cmd: qosmap remove tc_to_pg
@tc_to_pg.command("remove")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.pass_context
def remove(ctx, map_name):
    """Remove qos map for TC to priority-group"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])

    map_entry = config_db.get_entry("TC_TO_PRIORITY_GROUP_MAP", map_name)
    if not map_entry:
        return

    existing_ports_map = config_db.get_table("PORT_QOS_MAP")
    for k, v in existing_ports_map.items():
        port = k
        referenced_profile = v.get('tc_to_pg_map')
        if referenced_profile and referenced_profile == map_name:
            ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))

    config_db.set_entry("TC_TO_PRIORITY_GROUP_MAP", map_name, None)
tc_to_pg.add_command(remove)

@qosmap.group()
@click.pass_context
def pfc_priority_to_queue(ctx):
    """Qos map for priority to Queue"""
    pass

# cmd: qosmap set pfc_priority_to_queue
@pfc_priority_to_queue.command("add")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('priority', metavar='<priority>', required=True, type=click.IntRange(0, 7))
@click.argument('queue', metavar='<queue>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def add(ctx, map_name, priority, queue):
    """Add or modify qosmap for PFC priority to queue"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    config_db.mod_entry("MAP_PFC_PRIORITY_TO_QUEUE", map_name, {str(priority): queue})
pfc_priority_to_queue.add_command(add)


# cmd: qosmap unset pfc_priority_to_queue
@pfc_priority_to_queue.command("unset")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.argument('priority', metavar='<priority>', required=True, type=click.IntRange(0, 7))
@click.pass_context
def unset(ctx, map_name, priority):
    """Unset qosmap for PFC priority to queue"""

    config_db = ValidatedConfigDBConnector(ctx.obj['db'])
    
    map_entry = config_db.get_entry("MAP_PFC_PRIORITY_TO_QUEUE", map_name)
    if str(priority) in map_entry:
        map_entry.pop(str(priority))

    if not map_entry:
        existing_ports_map = config_db.get_table("PORT_QOS_MAP")
        for k, v in existing_ports_map.items():
            port = k
            referenced_profile = v.get('pfc_to_queue_map')
            if referenced_profile and referenced_profile == map_name:
                ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))
        config_db.set_entry("MAP_PFC_PRIORITY_TO_QUEUE", map_name, None)
    else:
        config_db.set_entry("MAP_PFC_PRIORITY_TO_QUEUE", map_name, map_entry)
pfc_priority_to_queue.add_command(unset)

# cmd: qosmap remove pfc_priority_to_queue
@pfc_priority_to_queue.command("remove")
@click.argument('map_name', metavar='<map_name>', required=True, type=str)
@click.pass_context
def remove(ctx, map_name):
    """Remove qosmap for PFC priority to queue"""
    config_db = ValidatedConfigDBConnector(ctx.obj['db'])

    map_entry = config_db.get_entry("MAP_PFC_PRIORITY_TO_QUEUE", map_name)
    if not map_entry:
        return

    existing_ports_map = config_db.get_table("PORT_QOS_MAP")
    for k, v in existing_ports_map.items():
        port = k
        referenced_profile = v.get('pfc_to_queue_map')
        if referenced_profile and referenced_profile == map_name:
            ctx.fail("This map profile {} is referenced by {} and can't be removed".format(map_name, port))

    config_db.set_entry("MAP_PFC_PRIORITY_TO_QUEUE", map_name, None)

pfc_priority_to_queue.add_command(remove)

