import click
import utilities_common.cli as clicommon
from .validated_config_db_connector import ValidatedConfigDBConnector
import re

@click.group()
def copp():
    """COPP (Control Plane Policing) configuration tasks"""
    pass

@copp.group(name='group')
def copp_group():
    """COPP_GROUP configuration tasks"""
    "<group-id>  You can choose number or default mode"
    pass

@copp_group.command('modify')
@click.argument('group-id', metavar='<group_id>', required=True, type=str)
@click.option('--queue', metavar='<queue>', type=int, help='Queue number')
@click.option('--cbs', metavar='<cbs>', type=int, help='Committed burst size, meter_type default packets')
@click.option('--cir', metavar='<cir>', type=int, help='Committed information rate, meter_type default packets ')
@click.option('--pbs', metavar='<pbs>', type=int, help='Peak Burst Size, meter_type default packets ')
@click.option('--pir', metavar='<pir>', type=int, help='Peak Information Rate, meter_type default packets ')
@clicommon.pass_db
def modify_copp_group(db, group_id, queue=None, cbs=None, cir=None, pbs=None, pir=None):
    """Modify a COPP GROUP rule"""
    "<group_id>  You can select the number mode or the default mode to modify the configuration of your existing groups "
    config_db = ValidatedConfigDBConnector(db.cfgdb) 
    ctx = click.get_current_context()
    
    if not re.match(r"^\d+$|^default$", group_id):
        raise click.BadParameter('group_id must be "default" or a number')

    if group_id == 'default':
        if clicommon.check_if_copp_default_gid_exist(db, group_id):

            # 使用当前配置或默认配置作为基础
            fvs = {} 

            # 仅更新非None的参数
            if queue is not None:
                fvs['queue'] = queue
            if cbs is not None: fvs['cbs'] = cbs
            if cir is not None: fvs['cir'] = cir
            if pbs is not None: fvs['pbs'] = pbs
            if pir is not None: fvs['pir'] = pir


            config_db.set_entry('COPP_GROUP', group_id, fvs)
            print(f"COPP GROUP {group_id} have been modified and configured as: {fvs}")
        else:
            ctx.fail("{} not exists".format(group_id))
    else:
            if queue == None:
                raise click.UsageError("Queue number is required for this table")

            fvs = {} 
            if cbs is not None: fvs['cbs'] = cbs
            if cir is not None: fvs['cir'] = cir
            if pbs is not None: fvs['pbs'] = pbs
            if pir is not None: fvs['pir'] = pir
            
            if clicommon.check_if_coppgid_exist(db, queue, group_id):
                # print(fvs)
                config_db.set_entry('COPP_GROUP', 'queue{}_group{}'.format(queue, group_id), fvs)
                print(f"COPP GROUP queue{queue}_group{group_id} have been modifed and configured as: {fvs}")   
            else:
                ctx.fail("queue{}_group{} not exists".format(queue, group_id))

@copp_group.command('remove')
@click.argument('group-id', metavar='<group-id>', required=True, type=str)
@click.option('--queue', metavar='<queue>', type=int, help='Queue number')
@clicommon.pass_db

def remove_copp_group(db, group_id, queue=None):
    """COPP GROUP rules configured by users are deleted and the default rules are restored"""
    config_db = ValidatedConfigDBConnector(db.cfgdb)

    if not re.match(r"^\d+$|^default$", group_id):
        raise click.BadParameter('group_id must be "default" or a number')

    ctx = click.get_current_context()
    
    if group_id == 'default':
        key = group_id
        copp_keys = config_db.get_keys('COPP_GROUP')
        # print(copp_keys,key)
        if key not in copp_keys:
            #print(name,copp_keys)
            ctx.fail("COPP {} does not exist".format(group_id))
            
        try:
            config_db.set_entry('COPP_GROUP', key, None)
            print("COPP_GROUP {} has been deleted".format(key))
        except Exception as e:
            print("Failed to delete COPP_GROUP {}. Error: {}".format(key, e))
    else:

        if queue == None:
            raise click.UsageError("Queue number is required for this table")
                
        key = 'queue{}_group{}'.format(queue, group_id)
        # 获取 'COPP' 表中的所有键
        copp_keys = config_db.get_keys('COPP_GROUP')
        # print(copp_keys,key)
        if key not in copp_keys:
            #print(name,copp_keys)
            ctx.fail("COPP queue{}_group{} does not exist".format(queue, group_id))
            
        try:
            config_db.set_entry('COPP_GROUP', key, None)
            print("COPP_GROUP {} has been deleted".format(key))
        except Exception as e:
            print("Failed to delete COPP_GROUP {}. Error: {}".format(key, e))
