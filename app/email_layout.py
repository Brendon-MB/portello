"""Render sanitized editor fragments using presentation tables for email clients."""
from html.parser import HTMLParser
from html import escape

VOID={'img','br','hr'}
class Parser(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.root=['root',{},[]];self.stack=[self.root]
    def handle_starttag(self,tag,attrs):
        node=[tag,dict(attrs),[]];self.stack[-1][2].append(node)
        if tag not in VOID:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i][0]==tag:self.stack=self.stack[:i];break
    def handle_data(self,text):self.stack[-1][2].append(text)

def styles(value):return dict((k.strip().lower(),v.strip()) for part in value.split(';') if ':' in part for k,v in [part.split(':',1)])
def attrs(value):return ''.join(' '+k+'="'+escape(v or '',quote=True)+'"' for k,v in value.items())
def table(content,align):return '<table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0"><tr><td align="'+align+'">'+content+'</td></tr></table>'

def compatible(fragment):
    parser=Parser();parser.feed(fragment)
    def render(node,alignment='left'):
        if isinstance(node,str):return escape(node)
        tag,a,children=node;a=dict(a);style=styles(a.get('style',''))
        align=style.get('text-align',alignment)
        if style.get('margin-left')=='auto':align='center' if style.get('margin-right')=='auto' else 'right'
        if align not in ('left','center','right'):align='left'
        content=''.join(render(child,align) for child in children)
        if tag=='root':return content
        if tag=='img':
            a['style']=a.get('style','')+';display:block;border:0;max-width:100%;height:auto'
            return table('<img'+attrs(a)+'>',align)
        if tag=='a' and style.get('background-color'):
            background=style.pop('background-color');padding=style.pop('padding','10px 18px')
            style.pop('display',None);style.pop('margin-left',None);style.pop('margin-right',None)
            a['style']=';'.join(k+':'+v for k,v in style.items())
            button='<table role="presentation" border="0" cellpadding="0" cellspacing="0"><tr><td bgcolor="'+escape(background,quote=True)+'" style="background-color:'+escape(background,quote=True)+';padding:'+escape(padding,quote=True)+'"><a'+attrs(a)+'>'+content+'</a></td></tr></table>'
            return table(button,align)
        if tag=='p' and '<table' in content:tag='div'
        return '<'+tag+attrs(a)+'>'+content+('' if tag in VOID else '</'+tag+'>')
    return render(parser.root)

def document(fragment):
    return '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;padding:16px;background:#fff;color:#222;font-family:Arial,sans-serif;line-height:1.6"><table role="presentation" width="100%" border="0" cellpadding="0" cellspacing="0"><tr><td align="center"><table role="presentation" width="640" border="0" cellpadding="0" cellspacing="0" style="width:100%;max-width:640px"><tr><td>'+compatible(fragment)+'</td></tr></table></td></tr></table></body></html>'
