"""Shared bounded date and text filters for administrator log views."""
import time
from urllib.parse import urlencode
from fastapi import HTTPException


def read_filters(request):
    raw=request.query_params.get('days','90')
    if raw not in ('7','30','60','90'):raise HTTPException(400,'Choose a valid log period')
    search=request.query_params.get('q','').strip()
    if len(search)>200:raise HTTPException(400,'Search text is too long')
    days=int(raw)
    def link(path,**extra):
        params={'days':days}
        if search:params['q']=search
        params.update({key:value for key,value in extra.items() if value is not None})
        return path+'?'+urlencode(params)
    return days,search,int(time.time())-days*86400,link
