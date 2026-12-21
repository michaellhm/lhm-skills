"""Fail-closed GSC facade. Expose this facade, never the unrestricted connection."""
from datetime import date
from urllib.parse import urlsplit

PROPERTY = 'https://www.mhealth.com.au/'
SCOPE = 'https://www.googleapis.com/auth/webmasters.readonly'
QUERY = 'GOOGLE_SEARCH_CONSOLE_SEARCH_ANALYTICS_QUERY'
INSPECT = 'GOOGLE_SEARCH_CONSOLE_INSPECT_URL'


class ReadOnlyGSC:
    def __init__(self, execute, *, account_id, granted_scopes, scope_verified=False):
        if not scope_verified or set(granted_scopes) != {SCOPE}:
            raise ValueError('Verified exact read-only Google grant required')
        if not isinstance(account_id, str) or not account_id.strip():
            raise ValueError('Exact active account binding required')
        self.execute = execute
        self.account_id = account_id

    def call(self, tool, arguments):
        if not isinstance(arguments, dict) or arguments.get('site_url') != PROPERTY:
            raise ValueError('Only exact mhealth URL-prefix property is allowed')
        if tool == QUERY:
            allowed = {'site_url','start_date','end_date','row_limit','start_row',
                       'dimensions','search_type','data_state','aggregation_type',
                       'dimension_filter_groups'}
            if set(arguments) - allowed:
                raise ValueError('Unknown query arguments')
            start, end = date.fromisoformat(arguments['start_date']), date.fromisoformat(arguments['end_date'])
            if start > end or (end-start).days > 499:
                raise ValueError('Bounded chronological date range required')
            if type(arguments.get('row_limit',1)) is not int or not 1 <= arguments.get('row_limit',1) <= 25000:
                raise ValueError('Invalid row limit')
            if type(arguments.get('start_row',0)) is not int or arguments.get('start_row',0) < 0:
                raise ValueError('Invalid pagination offset')
            if arguments.get('data_state','final') != 'final':
                raise ValueError('Only final data is allowed')
        elif tool == INSPECT:
            if set(arguments) - {'site_url','inspection_url','language_code'}:
                raise ValueError('Unknown inspection arguments')
            u = urlsplit(arguments.get('inspection_url',''))
            if u.scheme != 'https' or u.netloc != 'www.mhealth.com.au' or u.username or u.password or u.fragment:
                raise ValueError('Inspection URL must be under exact mhealth host')
        else:
            # In particular: no ADD_SITE, sitemap submission, generic proxy,
            # list_sites (unrelated property disclosure), account or OAuth tools.
            raise ValueError('Tool is outside read-only property allowlist')
        return self.execute(tool, dict(arguments), account_id=self.account_id)
