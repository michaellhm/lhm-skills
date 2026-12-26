"""One campaign and conversion. Invoked as the existing unprivileged Ads reader."""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def read(customer, manager, action, campaign):
    home = Path('/home/claudeworker')
    cfg = json.loads((home/'.config/lhm-bridge/voyager-review.mcp.json').read_text())['mcpServers']['GoogleAds']
    if set(cfg['env']) != {'GOOGLE_APPLICATION_CREDENTIALS', 'GOOGLE_ADS_CREDENTIALS'}:
        raise ValueError('Unexpected provider profile')
    params = StdioServerParameters(command=sys.executable, args=['-m', 'ads_mcp.server'],
                                   env={**cfg['env'], 'HOME': str(home)})
    async with stdio_client(params) as streams, ClientSession(*streams) as api:
        await api.initialize()

        async def one(fields, source, ident):
            query = f'SELECT customer.id, customer.descriptive_name, {fields} FROM {source} WHERE {source}.id = {int(ident)}'
            result = await api.call_tool('execute_gaql', arguments={
                'customer_id': customer, 'login_customer_id': manager, 'query': query})
            if result.isError:
                raise ValueError('Ads read failed')
            rows = result.structuredContent or json.loads(result.content[0].text)
            if isinstance(rows, dict):
                rows = rows['result']
            row, = rows
            return row

        conversion = await one('conversion_action.id, conversion_action.name, conversion_action.status, '
                               'conversion_action.type, conversion_action.primary_for_goal', 'conversion_action', action)
        settings = await one('campaign.id, campaign_budget.amount_micros, campaign.target_spend.cpc_bid_ceiling_micros',
                             'campaign', campaign)
        print(json.dumps([conversion, settings]))


if __name__ == '__main__':
    if os.getuid() == 0 or not all(x.isdecimal() for x in sys.argv[1:]):
        raise SystemExit(2)
    asyncio.run(read(*sys.argv[1:]))
