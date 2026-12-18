#!/usr/bin/env python3
"""Mac Moon installer. Python 3.9+, standard library only."""
import argparse, datetime, hashlib, json, os, platform, pwd, re, shutil, stat
import subprocess as sp
import sys, tempfile, uuid
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]
ASSETS = PACK / 'assets'
FORMULAE = 'starship yazi fd ripgrep fzf zsh-autosuggestions zsh-syntax-highlighting'.split()
CASKS = ['kitty', 'font-jetbrains-mono-nerd-font']
TRACKPADS = ['com.apple.AppleMultitouchTrackpad','com.apple.driver.AppleBluetoothMultitouch.trackpad']
PREFS = [('com.apple.dock','autohide',True), ('-g','_HIHideMenuBar',True),
         ('com.apple.dock','showMissionControlGestureEnabled',True)]
for domain in TRACKPADS:
    for fingers,axis,value in [('Three','Horiz',0),('Four','Horiz',0),('Three','Vert',0),('Four','Vert',2)]:
        PREFS.append((domain, 'Trackpad'+fingers+'Finger'+axis+'SwipeGesture',value))
LEGACY_WALL = 'Pictures/MacMoon/cloud-steps.png'  # Only for restoring pre-v3 backups.
LEGACY_SHA = 'df62c406e62db7e182f774321fe3272c4adbab445f0075ada219fd3544bd1ac0'
TRAIL = 'Library/Application Support/MacMoon/backups'
START, END = '# >>> mac-moon >>>', '# <<< mac-moon <<<'
OMZFLAG = '.config/zsh/mac-moon/enable-omz'
def run(cmd, **kw):
    return sp.run([str(x) for x in cmd], check=True, **kw)
def read(cmd):
    return run(cmd, stdout=sp.PIPE, text=True).stdout.strip()
def sign(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None
def safe(root, rel):
    rel = Path(rel)
    if rel.is_absolute() or '..' in rel.parts or not rel.parts:
        raise ValueError('无效的相对路径')
    dest = root
    for part in rel.parts:
        dest = dest / part
        if dest.is_symlink():
            raise RuntimeError(f'检测到软链接，已保护原文件。请先确认该配置由谁管理  {dest}')
    return dest
def write(path, data, mode=0o600):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.mac-moon-')
    try:
        with os.fdopen(fd,'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp,mode)
        os.replace(temp,path)
    finally:
        if os.path.exists(temp): os.unlink(temp)
def marked(content, body):
    text = content.decode('utf-8')
    block = START+'\n'+body+'\n'+END
    if START in text or END in text:
        if text.count(START)!=1 or text.count(END)!=1 or text.index(END)<text.index(START):
            raise ValueError('托管段不完整，请先检查 mac-moon 标记')
        return (text[:text.index(START)]+block+text[text.index(END)+len(END):]).encode()
    return (text+('' if not text or text.endswith('\n') else '\n')+block+'\n').encode()
def validate_pack():
    inventory=json.loads((PACK/'scripts/checksums.json').read_text())
    if not inventory: raise ValueError('资源清单为空')
    for rel,digest in inventory.items():
        if sign(safe(PACK,rel).read_bytes())!=digest: raise RuntimeError('资源校验未通过  '+rel)
    actual={p.relative_to(PACK).as_posix() for p in ASSETS.rglob('*') if p.is_file() and p.name!='.DS_Store' and not p.name.startswith('._')}
    if actual!={x for x in inventory if x.startswith('assets/')}:
        raise RuntimeError('配置文件清单有变化，停止加载')
    return inventory
def machine_ok():
    if platform.system()!='Darwin': return False
    return int(platform.mac_ver()[0].split('.')[0]) >= 26 and sp.run(
        ['/usr/sbin/sysctl','-n','hw.optional.arm64'],capture_output=True,text=True).stdout.strip()=='1'
def find_brew():
    return shutil.which('brew') or next((x for x in ['/opt/homebrew/bin/brew','/usr/local/bin/brew'] if Path(x).exists()),None)
def packages(terminal,apply):
    brew = find_brew()
    if not brew and apply:
        if not sys.stdin.isatty():
            raise RuntimeError('缺少 Homebrew。请在交互式终端运行 Install.command 完成官方安装及系统验证。')
        print('将调用 Homebrew 官方安装器，系统验证请本人在终端完成。',flush=True)
        with tempfile.TemporaryDirectory() as td:
            bootstrap=Path(td)/'homebrew-install.sh'
            run(['/usr/bin/curl','--proto','=https','--proto-redir','=https','-fsSL','--retry','2',
                 'https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh','-o',bootstrap])
            run(['/bin/bash',bootstrap])
        brew=find_brew()
        if not brew: raise RuntimeError('未找到可用的 Homebrew')
    if not brew: return ['Homebrew']+FORMULAE+CASKS+([] if terminal else ['omniwm'])
    missing=[]
    for kind,names in [('--formula',FORMULAE),('--cask',CASKS+([] if terminal else ['omniwm']))]:
        installed=set(read([brew,'list',kind,'-1']).splitlines())
        todo=[]
        for name in names:
            app={'kitty':'kitty.app','omniwm':'OmniWM.app'}.get(name)
            if app and any((d/app).exists() for d in [Path('/Applications'),Path.home()/'Applications']): continue
            if name not in installed or app: todo.append(name)
        if todo:
            missing.extend(todo)
            if apply:
                print('安装依赖  '+' '.join(todo),flush=True)
                run([brew,'install',kind]+todo)
    return missing
def app_themes(home,files,args):
    base=ASSETS/'apps'
    vs='Library/Application Support/Code/User/settings.json'
    try:
        path=safe(home,vs)
        if path.is_file() or path.parent.is_dir():
            def unique(items):
                if len(dict(items))!=len(items):raise ValueError()
                return dict(items)
            obj=json.loads((path.read_text() if path.is_file() else '').strip() or '{}',object_pairs_hook=unique)
            if not isinstance(obj,dict):raise ValueError()
            for key,v in json.loads((base/'vscode.json').read_text()).items():
                if isinstance(v,dict):
                    if not isinstance(obj.get(key,{}),dict):raise ValueError()
                    v={**obj.get(key,{}),**v}
                obj[key]=v
            files[vs]=((json.dumps(obj,indent=4,ensure_ascii=False)+'\n').encode(),0o600)
    except (ValueError,RuntimeError,OSError):
        print('保留有注释、符号链接或特殊格式的 VS Code 设置，请按验收文档合并。')
    if not args.codex_dark:return
    rel='.codex/config.toml'
    try:
        if not args.sandbox and Path(os.environ.get('CODEX_HOME') or home/'.codex')!=home/'.codex':
            raise ValueError()
        path=safe(home,rel)
        if not path.is_file():return
        src=path.read_text()
        theme=(base/'appearance.toml').read_text()
        header=re.compile(r'(?m)^\[desktop\][ \t]*$')
        if all(line in src.splitlines() for line in theme.splitlines()):return
        if re.search(r'appearance(?:Theme|DarkChromeTheme|DarkCodeThemeId)',src):raise ValueError()
        if header.search(src):
            new=header.sub(lambda m:m.group(0)+'\n'+theme.rstrip(),src,count=1)
        else:
            new=src.rstrip()+'\n\n[desktop]\n'+theme
        # Compare parsed settings before saving. Never send the user's config to an external service.
        check="""import sys,tomllib
a,b,theme=sys.stdin.buffer.read().decode().split(chr(0))
old=tomllib.loads(a)
old.setdefault('desktop',{}).update(tomllib.loads(theme))
if tomllib.loads(b)!=old:sys.exit(1)
"""
        for py in dict.fromkeys([sys.executable,shutil.which('python3'),'/opt/homebrew/bin/python3','/usr/local/bin/python3']):
            if not py or not Path(py).is_file():continue
            proc=sp.run([py,'-I','-c',check],input=('\0'.join((src,new,theme))).encode(),stdout=sp.DEVNULL,stderr=sp.DEVNULL)
            if proc.returncode==0:
                files[rel]=(new.encode(),0o600)
                return
        raise ValueError()
    except (ValueError,RuntimeError,OSError):
        print('保留现有 Codex 主题或非标准配置。可在外观中导入 assets/apps/Codex-Moon.txt。')

# New installations start with WeChat only. Reuse a previous integration only
# when both managed entries are present, never based on installed applications.
HI_ENTRIES={
    '.config/omniwm/settings.luau':(
        b'        -- @OPTIONAL_CHAT_RULE@',
        b'        { bundleId = "com.electron.redcity", assignToWorkspace = "3" },'),
    '.config/omniwm/shell/widgets/chat-badges/init.luau':(
        b'        -- @OPTIONAL_CHAT_BADGE@',
        b'        item(labels, "com.electron.redcity", "com.electron.redcity", "Hi"),'),
}

SHELL_DIR='.config/omniwm/shell/'
BADGES=SHELL_DIR+'widgets/chat-badges/init.luau'
# In the source template, the pixel variant is a Luau long comment.
# Strip it and keep the following classic body, or substitute it for that body.
BAR_SECTION=re.compile(rb'^ *--\[=\[@pixel\n(.*?)^ *@pixel\]=\]\n(.*?)^ *-- @end-bar@\n',re.M|re.S)

def render_bar(blob,theme,with_hi):
    blob=BAR_SECTION.sub(lambda m:m.group(1 if theme=='pixel' else 2),blob)
    if b'@pixel' in blob or b'@end-bar@' in blob:
        raise ValueError('顶栏模板标记不完整')
    divider=b'        -- @OPTIONAL_CHAT_DIVIDER@\n'
    return blob.replace(divider,b'        ui.box{ w = 1, h = 12, fill = "#756D83" },\n' if with_hi else b'')

def prepare(home,prefix,args,inventory):
    files={}
    def old(rel):
        p=safe(home,rel)
        return p.read_bytes() if p.exists() else b''
    if args.register_only:
        skills=Path(os.environ.get('CODEX_HOME') or home/'.codex') if not args.sandbox else home/'.codex'
        dest=skills/'skills/mac-moon'
        if dest.resolve()==PACK: return files
        if not dest.is_absolute() or home not in dest.parents: raise RuntimeError('CODEX_HOME 在主目录外，请手动复制整个 mac-moon 文件夹')
        for name in list(inventory)+['scripts/checksums.json']:
            f=safe(PACK,name)
            files[(dest.relative_to(home)/name).as_posix()]=(f.read_bytes(),0o755 if name=='Install.command' else 0o600)
        return files
    if not args.terminal_only:
        if args.bar_only and not all(marker in old(SHELL_DIR+'shell.luau')
                                     for marker in (b'profile = "wayline"',b'"chat-badges"',b'"lake"')):
            raise RuntimeError('--bar-only 需要已安装的云阶 Wayline 顶栏，请先完整部署')
        if args.with_hi is None:
            # Switching only the bar must not depend on or change any workspace rules.
            args.with_hi=all(line in old(rel).splitlines() for rel,(_,line) in HI_ENTRIES.items()
                             if not args.bar_only or rel==BADGES)
        was_pixel=b'font = "Moon Arcade"' in old(SHELL_DIR+'wayline/lib/look.luau')
        if args.bar_theme is None:
            args.bar_theme='pixel' if was_pixel else 'classic'
        print('顶栏主题  '+('Moon Arcade 像素' if args.bar_theme=='pixel' else 'Wayline 经典'))
        # The font and Apple button have no classic counterpart. Only remove
        # byte-identical packaged files, never someone else's widget or font.
        for name in sorted(inventory):
            if not name.startswith('assets/bar/pixel/'):continue
            rel=SHELL_DIR+name[len('assets/bar/pixel/'):]
            data=safe(PACK,name).read_bytes()
            target=safe(home,rel)
            if target.exists() and target.read_bytes()!=data:
                if was_pixel or args.bar_theme=='pixel':
                    raise RuntimeError('顶栏同名文件已自定义，请先合并  '+rel)
                continue
            files[rel]=(data if args.bar_theme=='pixel' else None,0o600)
        print(('聊天角标  ' if args.bar_only else '聊天角标与工作区  ')+('微信、Hi' if args.with_hi else '微信'))
    for name in sorted(inventory):
        if not name.startswith('assets/config/'): continue
        rel='.config/'+name[len('assets/config/'):]
        if args.terminal_only and rel.startswith('.config/omniwm/'):continue
        if args.bar_only and not rel.startswith(SHELL_DIR):continue
        blob=safe(PACK,name).read_bytes()
        if rel.startswith(SHELL_DIR) and b'--[=[@pixel' in blob:
            blob=render_bar(blob,args.bar_theme,args.with_hi)
        elif args.bar_only:continue
        if rel.endswith(('/theme.conf','/init.zsh')):
            blob=blob.replace(b'@PREFIX@',str(prefix).encode())
        if rel in HI_ENTRIES:
            marker,line=HI_ENTRIES[rel]
            if blob.count(marker+b'\n')!=1:
                raise RuntimeError('聊天组件模板无效  '+rel)
            blob=blob.replace(marker+b'\n',line+b'\n' if args.with_hi else b'')
        if rel=='.config/omniwm/settings.luau':
            # Reuse IDs by workspace name. Never import another Mac's identifiers.
            previous=old(rel).decode()
            groups=re.findall(r'\bid\s*=\s*"([0-9A-Fa-f-]{36})"(?:(?!\bid\s*=).)*?\bname\s*=\s*"([1-9])"',previous,re.S)
            found={n:k for k,n in groups}
            for i in range(1,10):
                ident=found.get(str(i)) or str(uuid.uuid4()).upper()
                blob=blob.replace(('@UUID%d@'%i).encode(),ident.encode())
        if rel.startswith(SHELL_DIR) and rel.endswith('.luau'):
            # Do not rewrite live widgets solely to strip trailing whitespace.
            before=old(rel)
            if before!=blob and re.sub(rb'[ \t]+(?=\n)',b'',before)==blob:
                blob=before
        files[rel]=(blob,0o600)
    if args.bar_only:return files
    if not args.terminal_only and not args.no_app_themes:
        app_themes(home,files,args)
    kitty='.config/kitty/kitty.conf'
    cfg=old(kitty)
    if b'include mac-moon/theme.conf' not in cfg or START.encode() in cfg:
        cfg=marked(cfg,'include mac-moon/theme.conf')
    files[kitty]=(cfg,0o600)
    shell=old('.zshrc')
    if not shell.strip() or old(OMZFLAG):
        files[OMZFLAG]=(b'git\n',0o600)
    # Upgrade the exact original bounded fragment only. Other shell code stays intact.
    head='# >>> Rosé Pine Moon · interactive shell >>>'.encode()
    tail='# <<< Rosé Pine Moon · interactive shell <<<'.encode()
    if shell.count(head)==shell.count(tail)==1 and shell.index(head)<shell.index(tail):
        legacy=shell[shell.index(head):shell.index(tail)+len(tail)]
        if sign(legacy)==(ASSETS/'legacy-fragment.sha256').read_text().strip():
            shell=shell.replace(legacy,START.encode()+b'\n'+END.encode())
        else:raise RuntimeError('原有 Rosé Pine Shell 片段已自定义，请先检查，避免重复初始化')
    files['.zshrc']=(marked(shell,'[[ -r "$HOME/.config/zsh/mac-moon/init.zsh" ]] && source "$HOME/.config/zsh/mac-moon/init.zsh"'),0o600)
    return files
def check_zsh(data):
    run(['/bin/zsh','-fn'],input=data)
def diff(home,files):
    changes=[]
    for rel,(data,mode) in files.items():
        p=safe(home,rel)
        if p.exists() and not p.is_file(): raise RuntimeError('目标不是普通文件  '+str(p))
        before=p.read_bytes() if p.exists() else None
        if before==data:continue
        if p.exists():mode=stat.S_IMODE(p.stat().st_mode)
        if rel.endswith(('.zshrc','.zsh')):check_zsh(data)
        changes.append((rel,before,data,mode))
    return changes
def pref(domain,key):
    cmd=['/usr/bin/defaults','read',domain,key]
    result=sp.run(cmd,capture_output=True,text=True)
    if result.returncode:
        if 'does not exist' in result.stderr or 'does not exist' in result.stdout: return None
        raise RuntimeError('无法读取系统偏好  '+key+' '+result.stderr.strip())
    value=result.stdout.strip()
    if re.fullmatch(r'-?\d+',value):return int(value)
    if value.lower() in ('true','yes','false','no'):return int(value.lower() in ('true','yes'))
    raise RuntimeError('偏好值类型不匹配  '+key)
def set_pref(domain,key,value,boolean):
    cmd=['/usr/bin/defaults']
    if value is None:
        if pref(domain,key) is not None:run(cmd+['delete',domain,key])
    else:
        run(cmd+['write',domain,key]+(['-bool','true' if value else 'false'] if boolean else ['-int',str(value)]))
    if pref(domain,key)!=value:raise RuntimeError('偏好写入校验失败  '+key)
def desktops():
    return json.loads(read(['/usr/bin/swift',PACK/'scripts/wallpaper.swift','read']))
def set_desktop(screen,path):
    run(['/usr/bin/swift',PACK/'scripts/wallpaper.swift','set',screen,path])
def system_diff(home,args):
    prefs=[]; screens=[]
    if args.bar_only or args.terminal_only or args.register_only or args.sandbox:return prefs,screens
    if not args.no_system:
        for domain,key,after in PREFS:
            before=pref(domain,key)
            if before!=after:prefs.append({'domain':domain,'key':key,'before':before,'after':after})
    return prefs,screens

def refresh_dock(prefs):
    if any(x['domain']=='com.apple.dock' and x['key']=='autohide' for x in prefs):
        sp.run(['/usr/bin/killall','-u',pwd.getpwuid(os.getuid()).pw_name,'Dock'],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
def save_report(folder,report):
    write(folder/'manifest.json',json.dumps(report,ensure_ascii=False,indent=2).encode())
def restore(home,folder,sandbox):
    report=json.loads(safe(folder,'manifest.json').read_text())
    if bool(report.get('sandbox'))!=bool(sandbox) or report['home']!=str(home):
        raise RuntimeError('备份和当前用户目录不一致')
    blocked=[]
    if not sandbox:
        for row in report['screens']:
            try:
                current=desktops().get(row['screen'])
                if current==row['before']:continue
                if current!=row['after'] or not Path(row['before']).exists():
                    blocked.append('壁纸已修改、旧壁纸不可用或屏幕未连接')
                    continue
                set_desktop(row['screen'],row['before'])
            except Exception as e: blocked.append('壁纸  '+str(e))
        for row in reversed(report['prefs']):
            d,k,b,a=[row[x] for x in ('domain','key','before','after')]
            if (d,k,a) not in PREFS:raise RuntimeError('未知的系统偏好')
            try:
                current=pref(d,k)
                if current==b:continue
                if current!=a:blocked.append(d+' '+k);continue
                set_pref(d,k,b,isinstance(a,bool))
            except Exception as e:blocked.append(k+' '+str(e))
        refresh_dock(report['prefs'])
    for item in reversed(report['files']):
        rel=item['path']
        if rel==LEGACY_WALL and blocked:blocked.append(rel);continue
        try:
            p=safe(home,rel)
            current=sign(p.read_bytes() if p.exists() else None)
            if current==item['before']:continue
            if current!=item['after']:blocked.append(rel);continue
            if item['before'] is None:
                p.unlink()
            else:
                b=safe(folder,'old/'+rel).read_bytes()
                if sign(b)!=item['before']:raise RuntimeError('备份校验失败')
                write(p,b,item['mode'])
        except Exception as e:blocked.append(rel+' '+str(e))
    report['state']='partial' if blocked else 'restored'
    save_report(folder,report)
    print('恢复记录  '+str(folder))
    if blocked:
        print('以下项目已变化或无法恢复，予以保留  '+'、'.join(blocked))
        return 3
    print('已还原本次更改。保留软件、依赖和个人权限设置。')
    return 0
def choose_backup(home,target,sandbox):
    base=safe(home,TRAIL)
    if target!='latest':
        if not re.fullmatch(r'\d{8}-\d{6}-[0-9a-f]{8}',target): raise ValueError('请传入备份编号')
        return safe(base,target)
    # Several quick theme switches may share a timestamp. UUIDs are not ordered.
    def backup_order(path):
        return (path.parent.name[:15],path.parent.stat().st_birthtime)
    for path in sorted(base.glob('*/manifest.json'),key=backup_order,reverse=True):
        item=json.loads(safe(base,path.relative_to(base)).read_text())
        if item['state']!='restored' and not item.get('register') and item.get('sandbox')==bool(sandbox):
            return path.parent
    raise RuntimeError('未找到可恢复的桌面备份')
def apply_changes(home,changes,prefs,screens,args):
    if not (changes or prefs or screens):
        print('配置已一致，没有重复写入。')
        return
    uid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-')+uuid.uuid4().hex[:8]
    folder=safe(home,TRAIL+'/'+uid)
    folder.mkdir(mode=0o700,parents=True)
    report={'home':str(home),'state':'prepared','register':args.register_only,'sandbox':bool(args.sandbox),
            'files':[],'prefs':prefs,'screens':screens}
    for rel,b,a,mode in changes:
        if b is not None:write(safe(folder,'old/'+rel),b)
        report['files'].append(dict(path=rel,before=sign(b),after=sign(a),mode=mode))
    save_report(folder,report)
    print('本次备份  '+str(folder),flush=True)
    try:
        for rel,b,a,mode in changes:
            p=safe(home,rel)
            if (p.read_bytes() if p.exists() else None)!=b:raise RuntimeError('目标已在安装过程中变动  '+rel)
            if a is None:
                p.unlink()
                continue
            write(p,a,mode)
            if p.read_bytes()!=a:raise RuntimeError('写入校验失败  '+rel)
        for row in prefs:
            set_pref(row['domain'],row['key'],row['after'],isinstance(row['after'],bool))
        for row in screens:set_desktop(row['screen'],row['after'])
        if not args.sandbox:refresh_dock(prefs)
        report['state']='installed'
        save_report(folder,report)
    except (Exception,KeyboardInterrupt):
        print('安装中断，正在恢复此次已写入的配置。',file=sys.stderr)
        restore(home,folder,args.sandbox)
        raise

def main():
    ap=argparse.ArgumentParser(description='云阶桌面 · Rosé Pine Moon')
    action=ap.add_mutually_exclusive_group()
    action.add_argument('--plan',action='store_true',help='仅检查和显示差异')
    action.add_argument('--apply',action='store_true',help='安装依赖、备份并部署')
    action.add_argument('--verify',action='store_true',help='只读核对，存在差异时退出码为 1')
    action.add_argument('--restore',nargs='?',const='latest',metavar='备份编号',help='恢复指定或最近一次桌面备份')
    action.add_argument('--set-wallpaper',nargs=2,metavar=('屏幕标识','图片绝对路径'),help='只更换指定屏幕的壁纸并备份原路径')
    action.add_argument('--register-only',action='store_true',help='只注册 Codex Skill')
    ap.add_argument('--terminal-only',action='store_true',help='只配置 Kitty、Zsh、Starship 和 Yazi')
    ap.add_argument('--bar-theme',choices=('classic','pixel'),help='Wayline 经典或 Moon Arcade 像素顶栏，新装默认经典，升级保留当前选择')
    ap.add_argument('--bar-only',action='store_true',help='仅切换或核对已安装的云阶顶栏，保留 Hi 状态')
    chat=ap.add_mutually_exclusive_group()
    chat.add_argument('--with-hi',action='store_true',default=None,help='启用 Hi 未读角标和工作区 3 首窗规则（新装默认关闭）')
    chat.add_argument('--no-hi',dest='with_hi',action='store_false',help='移除 Hi 角标和首窗规则，保留微信')
    themes=ap.add_mutually_exclusive_group()
    themes.add_argument('--no-app-themes',action='store_true',help='跳过应用配色')
    themes.add_argument('--codex-dark',action='store_true',help='额外启用 Codex 深色主题，默认保留原有外观')
    ap.add_argument('--no-wallpaper',action='store_true',help='兼容旧版，默认已保留现有壁纸')
    ap.add_argument('--no-system',action='store_true',help='不改 Dock、原生菜单栏和触控板')
    ap.add_argument('--no-deps',action='store_true',help='仅部署文件，不安装软件')
    ap.add_argument('--no-launch',action='store_true',help='不启动 OmniWM')
    ap.add_argument('--sandbox',metavar='空测试目录',help='仅在隔离目录模拟文件部署，不触碰系统和应用')
    args=ap.parse_args()
    if (args.bar_theme or args.bar_only) and (args.terminal_only or args.register_only or args.restore or args.set_wallpaper):
        ap.error('顶栏选项仅用于桌面预览、安装或验证')
    if args.bar_only and args.codex_dark:
        ap.error('--bar-only 不调整应用配色')
    if args.with_hi is not None and (args.bar_only or args.terminal_only or args.register_only or args.restore or args.set_wallpaper):
        ap.error('--with-hi 和 --no-hi 仅用于完整桌面预览、安装或验证')
    if os.geteuid()==0:raise RuntimeError('请不要使用 root 账户运行')
    # Only private files and backup directories need a restrictive mode.
    os.umask(0o022)
    if args.sandbox:
        home=Path(args.sandbox).expanduser().resolve()
        if home==Path.home().resolve() or home==Path('/') or home in PACK.parents or home==PACK:
            raise RuntimeError('必须提供独立的测试目录')
        print('隔离测试，仅处理测试目录下的文件。')
    else: home=Path.home().resolve()
    if args.restore:return restore(home,choose_backup(home,args.restore,args.sandbox),args.sandbox)
    inventory=validate_pack()
    if args.set_wallpaper:
        if args.no_wallpaper or args.sandbox or args.terminal_only or args.no_system:
            ap.error('当前选项不允许修改壁纸')
        screen,filename=args.set_wallpaper
        image=Path(filename).expanduser()
        if not image.is_absolute() or not image.is_file():
            raise ValueError('请指定已有图片的绝对路径')
        before=desktops().get(screen)
        if not before or not Path(before).is_file():
            raise ValueError('无法确认目标屏幕或原壁纸，未更改')
        after=str(image.resolve())
        rows=[] if before==after else [dict(screen=screen,before=before,after=after)]
        apply_changes(home,[],[],rows,args)
        return 0
    applying=args.apply or args.register_only
    deps=not (args.bar_only or args.no_deps or args.sandbox or args.register_only)
    desktop=not(args.bar_only or args.terminal_only or args.register_only or args.sandbox)
    if desktop and not machine_ok():
        raise RuntimeError('完整桌面需要 Apple Silicon 和 macOS 26 或以上。可改用 --apply --terminal-only。')
    if desktop and sp.run(['/usr/bin/pgrep','-x','sketchybar'],stdout=sp.DEVNULL).returncode==0:
        print('注意，SketchyBar 正在运行，会和 Wayline 重叠。请确认后再停止旧状态栏。')
    brew=find_brew() if not (args.sandbox or args.bar_only) else None
    prefix=Path(read([brew,'--prefix'])) if brew else Path('/opt/homebrew')
    if not re.fullmatch(r'/[A-Za-z0-9_./-]+',str(prefix)):raise RuntimeError('请检查 Homebrew 安装路径')
    if not args.sandbox and not args.register_only:
        for key,expected in [('ZDOTDIR',home),('XDG_CONFIG_HOME',home/'.config'),
                             ('KITTY_CONFIG_DIRECTORY',home/'.config/kitty'),
                             ('YAZI_CONFIG_HOME',home/'.config/yazi'),('STARSHIP_CONFIG',home/'.config/starship.toml')]:
            if args.bar_only and key!="XDG_CONFIG_HOME":continue
            if os.environ.get(key) and Path(os.environ[key]).expanduser().resolve()!=expected.resolve():
                print('检测到自定义路径  '+key+'，应先将对应模块与原配置合并。')
                if applying:raise RuntimeError('为保护自定义配置，未写入任何文件。')
    files=prepare(home,prefix,args,inventory)
    changes=diff(home,files)
    if args.register_only and files:
        # Only retire the exact old packaged image, never a user's desktop copy.
        marker=next(k for k in files if k.endswith('/scripts/checksums.json'))
        rel=str(Path(marker).parents[1]/'assets/cloud-steps.png')
        old=safe(home,rel)
        if old.is_file():
            data=old.read_bytes()
            if sign(data)!=LEGACY_SHA:
                raise RuntimeError('旧版 Skill 内的壁纸已被修改，请先将自定义图片移到包外保留。')
            changes.append((rel,data,None,stat.S_IMODE(old.stat().st_mode)))
    prefs,screens=system_diff(home,args)
    need_omz=deps and OMZFLAG in files and not (home/'.oh-my-zsh/oh-my-zsh.sh').is_file()
    if need_omz and (home/'.oh-my-zsh').exists():raise RuntimeError('现有 .oh-my-zsh 不完整，请先核对')
    missing=packages(args.terminal_only,False) if deps else []
    print('待安装软件  '+('、'.join(missing+(['Oh My Zsh'] if need_omz else [])) or '无'))
    print('待更新  %d 个文件，%d 项系统偏好，%d 块屏幕的壁纸'%(len(changes),len(prefs),len(screens)))
    if not applying:
        for rel in sorted({x[0] if args.bar_only or not x[0].startswith(SHELL_DIR) else '.config/omniwm/shell/…' for x in changes}): print('  '+rel)
        for x in prefs:print('  '+x['domain']+' '+x['key']+' → '+str(x['after']))
        if desktop:print('仍需核对 OmniWM 权限、首次启动和'+('微信、Hi' if args.with_hi else '微信')+'图标标记。')
        return int(args.verify and bool(changes or prefs or screens or missing or need_omz))
    if deps:
        if missing:packages(args.terminal_only,True)
        if need_omz:
            run(['/usr/bin/git','clone','--depth','1','https://github.com/ohmyzsh/ohmyzsh.git',home/'.oh-my-zsh'])
        if missing and packages(args.terminal_only,False):
            raise RuntimeError('部分依赖仍缺失，尚未改写桌面配置。')
    # Load the shell and main settings last, after their referenced files.
    changes.sort(key=lambda x:x[0] in ['.zshrc','.config/kitty/kitty.conf','.config/omniwm/settings.luau','.config/omniwm/shell/shell.luau'])
    apply_changes(home,changes,prefs,screens,args)
    if args.register_only:
        print('Skill 已就位，可在新会话中使用 $mac-moon。')
        return 0
    if args.bar_only:
        print('顶栏配置已就位。若未自动刷新，请重新打开 OmniWM。可用 --restore 恢复。')
        return 0
    if desktop:
        if not args.no_launch and not args.no_deps:
            if sp.run(['/usr/bin/open','-a','OmniWM']).returncode:
                print('文件已部署，但 OmniWM 未能自动打开，请在应用程序中检查。')
                return 4
        print('首次使用请核对辅助功能、输入监控和可选录屏。欢迎页选 Skip Setup。')
        print('请在系统设置核对触控板和通知。手势未刷新时注销后重新登录。')
    print('文件部署完成。新开 Kitty 窗口后输入 y。可用 --verify 复核，--restore 恢复。')
    return 0

if __name__=='__main__':
    try:sys.exit(main())
    except (Exception,KeyboardInterrupt) as e:
        print('未完成  '+(str(e) or '用户中断'),file=sys.stderr)
        sys.exit(2)
