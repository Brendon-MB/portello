"""Check/fix bundled English heading/button casing without changing stable keys."""
import argparse
import ast
import json
import re
from pathlib import Path
from jinja2 import Environment,nodes

ROOT=Path(__file__).resolve().parents[1]
SMALL=set('a an the and as at but by for from if in into nor of on onto or over per than to upon via with without yet'.split())
TOKEN=re.compile(r'\$?\{[^{}]+\}|[A-Za-z][A-Za-z’\']*|[0-9]+')


def title_case(text):
    tokens=list(TOKEN.finditer(text));result=[];end=0
    for index,token in enumerate(tokens):
        word=token[0];previous=tokens[index-1][0].lower() if index else ''
        boundary=index==0 or bool(re.search(r'[.!?:·|]\s*$',text[tokens[index-1].end():token.start()]))
        particle=word.lower() in {'in','out','up','off','on'} and previous in {'sign','signed','log','logging','set','turn','switch','check'}
        if word.startswith(('{','${')) or word[0].isdigit():value=word
        elif word.lower() in SMALL and not boundary and index!=len(tokens)-1 and not particle:value=word.lower()
        else:value=word[0].upper()+word[1:]
        result.extend((text[end:token.start()],value));end=token.end()
    result.append(text[end:]);return ''.join(result)


def source_keys(catalog):
    keys=set()
    for path in (ROOT/'app/templates').glob('*.html'):
        for match in re.finditer(r'<(?:h[1-6]|button|summary)\b[^>]*>(.*?)</(?:h[1-6]|button|summary)>|<a\b[^>]*class=[\'\"][^\'\"]*\bbutton\b[^\'\"]*[\'\"][^>]*>(.*?)</a>',path.read_text(),re.S):
            try:tree=Environment().parse(match[1] or match[2])
            except Exception:continue
            for call in tree.find_all(nodes.Call):
                if isinstance(call.node,nodes.Name) and call.node.name=='_':
                    for arg in call.args:
                        for item in [arg,*arg.find_all(nodes.Const)]:
                            if isinstance(item,nodes.Const) and isinstance(item.value,str) and item.value[:1].isupper():keys.add(item.value)
    for path in (ROOT/'app/static').glob('*.js'):
        for match in re.finditer(r"\b(?:el\(\s*'h[1-6]'\s*,|button\()([^;\n]*?)(?:\);|;|\n)",path.read_text()):
            for literal in re.finditer(r"'((?:\\.|[^'\\])*)'",match[1]):
                try:value=ast.literal_eval(literal[0])
                except (ValueError,SyntaxError):continue
                if value in catalog:keys.add(value)
    # Palette buttons use dynamic tuple/dictionary labels rather than literal button calls.
    studio=(ROOT/'app/static/studio.js').read_text()
    keys.update(re.findall(r"\['[^']+','([^']+)','[^']+'\]",studio))
    keys.update(value for value in re.findall(r"widget_\w+:'([^']+)'",studio) if value[:1].isupper())
    for module in ('account_blocks.py','header.py'):
        for node in ast.walk(ast.parse((ROOT/'app'/module).read_text())):
            if isinstance(node,ast.Assign) and any(isinstance(target,ast.Name) and target.id=='BLOCKS' for target in node.targets):
                keys.update(row[1] for row in ast.literal_eval(node.value))
    # Include dynamic menu/status headings already presented in title case.
    for key,value in catalog.items():
        words=[m[0] for m in TOKEN.finditer(value) if not m[0].startswith(('{','${')) and not m[0][0].isdigit()]
        if words and len(words)<=15 and all(word[0].isupper() or word.lower() in SMALL for word in words):keys.add(key)
    return keys & catalog.keys()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--fix',action='store_true');args=parser.parse_args()
    path=ROOT/'app/locales/en.json';catalog=json.loads(path.read_text())
    changes={key:(catalog[key],title_case(catalog[key])) for key in source_keys(catalog) if catalog[key]!=title_case(catalog[key])}
    if args.fix:
        for locale in (ROOT/'app/locales').glob('*.json'):
            values=json.loads(locale.read_text())
            for key,(before,after) in changes.items():
                if values.get(key)==before:values[key]=after
            locale.write_text(json.dumps(values,ensure_ascii=False,indent=2)+'\n')
        print(f'Corrected {len(changes)} English heading/button labels.');return
    if changes:
        for key,(before,after) in sorted(changes.items()):print(f'{before} -> {after}')
        raise SystemExit(1)
    print('English heading/button title-case check passed.')

if __name__=='__main__':main()
