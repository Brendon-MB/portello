"""Migrate legacy inline statistics while preserving authored application placement."""
from copy import deepcopy


def admin_row(block):
    audience=block.get('audience')
    return (not audience.get('everyone') and audience.get('admins') and not audience.get('groups')) if audience else block.get('visibility')=='admins'


def statistics_block(ident='tracearr-statistics',order=30,**options):
    return dict(id=ident,kind='widget_tracearr',region='main',span=12,order=order,title='',body='',show_logo=True,metrics=options.get('metrics',['watch_time','favorite']),period=options.get('period','week'),**{k:v for k,v in options.items() if k in ('visibility','audience','groups','priority')})


def normalize(value,db):
    value=deepcopy(value)
    if value.get('page','home')!='home':return value
    rows=value['blocks'];used={b['id'] for b in rows};old_info=None;old_audience={}
    def unique(seed):
        base=seed;n=1
        while seed in used:n+=1;seed=base+'-'+str(n)
        used.add(seed);return seed
    for row in rows:
        if row['kind']!='applications' or 'tracearr' not in row.get('applications',[]):continue
        behavior = row.get('application_behaviors', {}).get('tracearr')
        if behavior and behavior.get('mode') == 'embedded':
            behavior['mode'] = 'direct'
        info=row.get('information',{}).pop('tracearr',None)
        if info is not None and old_info is None:old_info=info;old_audience={k:deepcopy(row[k]) for k in ('visibility','audience') if k in row}
    from .tracearr import configured
    if old_info is not None and configured(db) and not any(b['kind']=='widget_tracearr' for b in rows):
        options={**(old_info or {}),**old_audience};options.pop('enabled',None)
        stats=statistics_block(unique('tracearr-statistics'),**options)
        target=next((i for i,b in enumerate(rows) if b['kind']=='applications' and admin_row(b)),len(rows))
        rows.insert(target,stats)
    for i,b in enumerate(rows):b['order']=(i+1)*10
    return value
