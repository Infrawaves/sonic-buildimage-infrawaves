import click
import utilities_common.cli as clicommon
from tabulate import tabulate
from swsscommon.swsscommon import SonicV2Connector
#
# 'copp' command ("show copp")
#
@click.group(cls=clicommon.AliasedGroup)
def copp():
    """Show copp related information"""
    pass

@copp.command()
@clicommon.pass_db
def group(db):
    """Show COPP Group configuration"""
    config_db = db.cfgdb
    copp_group_data = config_db.get_table('COPP_GROUP')
    header = ['Group ID', 'CBS', 'CIR', 'PBS', 'PIR']
    body = [[gid, data.get('cbs'), data.get('cir'), data.get('pbs'), data.get('pir')] for gid, data in copp_group_data.items()]
    click.echo(tabulate(body, header, tablefmt="pretty"))

@copp.command()
@clicommon.pass_db    
def information(db):
    db = SonicV2Connector(use_unix_socket_path=False)
    db.connect(db.APPL_DB)

    # 获取 COPP_TABLE 下所有的键
    keys = db.keys(db.APPL_DB, "COPP_TABLE:*")
    if not keys:
        print("No data in COPP_TABLE")
        return

    for key in keys:
        # 获取每个键下的所有字段和值
        copp_info = db.get_all(db.APPL_DB, key)
        print(f"{key}")
        click.echo("-" * 20)
        for field, value in copp_info.items():
            print(f"  {field}: {value}")
        print("\n")
