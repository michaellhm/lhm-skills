"""Select one approved client/property/account; never infer access from email."""
from urllib.parse import urlsplit

def binding(registry, *, client_id, property_url, identity):
    if registry.get('schema_version') != 1:
        raise ValueError('Unsupported GSC registry')
    accounts=registry.get('accounts',{})
    account=accounts.get(identity)
    if not account or account.get('status') != 'verified':
        raise ValueError('Identity is not an active verified connection')
    rows=[r for r in registry.get('properties',[]) if r.get('client_id')==client_id
          and r.get('property_url')==property_url and identity in r.get('identities',[])
          and r.get('approved') is True]
    if len(rows)!=1:
        raise ValueError('Exact unique approved client/property binding required')
    parsed=urlsplit(property_url)
    if parsed.scheme!='https' or parsed.netloc!=parsed.hostname or parsed.query or parsed.fragment or not property_url.endswith('/'):
        raise ValueError('Invalid URL-prefix property')
    fields=['account_id','auth_config_id','user_id']
    if any(not isinstance(account.get(k),str) or not account[k] for k in fields):
        raise ValueError('Incomplete provider account binding')
    return {**{k:account[k] for k in fields},'property_url':property_url}
