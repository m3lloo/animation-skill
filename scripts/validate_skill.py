"""Checks that the skill files are consistent. No packages needed. Exit code 1 on any error."""
import ast,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K=os.path.join(R,'animation'); err=[]
read=lambda *p:open(os.path.join(R,*p),encoding='utf8').read()
for f in ('README.md','LICENSE','CHANGELOG.md','AI-SETUP.md','AGENTS.md','SECURITY.md','CONTRIBUTING.md','CODE_OF_CONDUCT.md','.gitignore','animation/SKILL.md','animation/VERSION'):
    if not os.path.exists(os.path.join(R,f)): err.append(f'missing required file: {f}')
if err: sys.exit('\n'.join(err))
skill=read('animation','SKILL.md'); fm=re.match(r'---\n(.*?)\n---\n',skill,re.S)
if not fm or not re.search(r'^name: animation$',fm[1],re.M) or not re.search(r'^description: \S',fm[1],re.M): err.append('SKILL.md needs frontmatter with "name: animation" and a description')
elif len(re.search(r'^description: (.*)$',fm[1],re.M)[1])>1024: err.append('SKILL.md description is over 1024 characters')
files=[os.path.relpath(os.path.join(d,f),R).replace(os.sep,'/') for d,ds,fs in os.walk(R) for f in fs if '.git' not in os.path.relpath(d,R).split(os.sep) and '__pycache__' not in d]
for f in files:
    if re.search(r'\.(mp4|mov|mp3|wav|m4a|blend1?|png|jpe?g)$',f) and f!='animation/assets/face-smile.png': err.append(f'media does not belong in the repository: {f}')
    if not f.endswith(('.md','.py','.yml')): continue
    t=read(f)
    if re.search(r'[A-Z]:[\\/]Users[\\/]\w|/home/\w+/|/Users/\w+/',t) and f!='scripts/validate_skill.py': err.append(f'personal path in {f}')
    if f.endswith('.py'):
        try: ast.parse(t)
        except SyntaxError as e: err.append(f'{f}: {e}')
    if f.startswith('animation/') and f.endswith('.md'):
        for m in set(re.findall(r'`(?:[^`]*?[ /])?((?:references|scripts|assets)/[\w./-]+\.(?:md|py|png))',t)):
            if not os.path.exists(os.path.join(K,m)): err.append(f'{f} names a missing file: {m}')
    if re.match(r'animation/(references|scripts)/.+\.(md|py)$',f) and f[len('animation/'):] not in skill: err.append(f'SKILL.md does not list {f}')
    if f.endswith('.md') and '/' not in f:
        for m in re.findall(r'\]\((?!https?:)([^)#]+)\)',t):
            if not os.path.exists(os.path.join(R,m)): err.append(f'{f} links to a missing file: {m}')
v=read('animation','VERSION').strip()
if not re.fullmatch(r'\d+\.\d+\.\d+',v): err.append('VERSION is not MAJOR.MINOR.PATCH')
if f'## [{v}]' not in read('CHANGELOG.md'): err.append(f'CHANGELOG.md has no entry for {v}')
if f'version-{v}-' not in read('README.md'): err.append(f'README badge does not show {v}')
print('\n'.join('ERROR '+e for e in err) or f'OK: {len(files)} files, version {v}'); sys.exit(bool(err))
