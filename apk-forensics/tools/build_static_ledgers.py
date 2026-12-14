#!/usr/bin/env python3
from pathlib import Path
import re, csv, hashlib, subprocess
ROOT=Path('/home/ubuntu/mt4_decompiled')
OUT=Path('/home/ubuntu/repos/Wwwwwwwww/apk-forensics/evidence/ledgers')
OUT.mkdir(parents=True,exist_ok=True)
def write_tsv(name,header,rows):
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n'); w.writerow(header); w.writerows(rows)
def lines(p):
    try: return p.read_text(errors='replace').splitlines()
    except: return []
def hits(paths,pattern):
    rx=re.compile(pattern,re.I); out=[]
    for p in paths:
        for n,line in enumerate(lines(p),1):
            if rx.search(line): out.append((str(p.relative_to(ROOT)),n,line.strip()))
    return out
source_paths=list((ROOT/'source/sources').rglob('*.java'))
smali_paths=list((ROOT/'smali').rglob('*.smali'))
xml_paths=list((ROOT/'source/resources').rglob('*.xml'))
all_text=source_paths+smali_paths+xml_paths
# Navigation
nav=[]; element=re.compile(r'<(fragment|dialog|include|action|deepLink|argument|navigation)\b'); ident=re.compile(r'(?:android:id|android:name|app:destination|app:graph|app:uri|app:argType|app:startDestination)="([^"]+)"')
for p in sorted((ROOT/'source/resources/res').glob('navigation*/*.xml')):
    for n,line in enumerate(lines(p),1):
        m=element.search(line)
        if m:
            x=ident.search(line); nav.append((str(p.relative_to(ROOT)),n,m.group(1),x.group(1) if x else '',line.strip()))
write_tsv('navigation-destinations.tsv',['file','line','element','identifier','source'],nav)
# Resources
resrows=[]; res=ROOT/'source/resources/res'; prefixes=('layout','menu','navigation','drawable','mipmap','values','xml')
for p in sorted(res.rglob('*')):
    if not p.is_file(): continue
    rel=p.relative_to(res); first=rel.parts[0] if rel.parts else ''
    if first.startswith(prefixes): resrows.append((str(rel),first,p.suffix.lstrip('.'),hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_size))
write_tsv('resource-file-ledger.tsv',['path','qualifier_or_type','extension','sha256','bytes'],resrows)
# Storage/settings
storage_pat=r'SharedPreferences|preferences\.dat|accounts\.dat|data\.dat|bases/|trades/|analytics\.dat|getCacheDir|getFilesDir|getExternalFilesDir|FileProvider|ObjectOutputStream|ObjectInputStream|Base64|clearCache|deleteOnExit|allowBackup|Trade\.SuccessCounter|files/mt4|Download/MQL5'
storage=hits(all_text,storage_pat); write_tsv('settings-storage-ledger.tsv',['file','line','source'],storage)
# URLs
urls=[]; urlrx=re.compile(r'https?://[^"\s<>]+')
for p in all_text+list((ROOT/'native_analysis').rglob('*')):
    if not p.is_file(): continue
    for n,line in enumerate(lines(p),1):
        for u in urlrx.findall(line):
            u=u.rstrip('),;]'); urls.append((str(p.relative_to(ROOT)),n,re.sub(r'^https?://','',u).split('/')[0],u,line.strip()))
seen=set(); network=[]
for r in urls:
    k=(r[0],r[1],r[3])
    if k not in seen: seen.add(k); network.append(r)
write_tsv('network-url-ledger.tsv',['file','line','domain','url','source'],network)
# JNI
jni=[]
for p in sorted(smali_paths):
    for n,line in enumerate(lines(p),1):
        if re.search(r'\.method .*\bnative\b',line): jni.append((str(p.relative_to(ROOT)),n,'smali-native-method',line.strip()))
for p in sorted(source_paths):
    for n,line in enumerate(lines(p),1):
        if re.search(r'\bnative\b',line): jni.append((str(p.relative_to(ROOT)),n,'java-native-declaration',line.strip()))
write_tsv('jni-declaration-ledger.tsv',['file','line','kind','source'],jni)
# ELF
native=[]
for p in sorted((ROOT/'apk_unpacked/lib').rglob('*.so')):
    dyn=subprocess.run(['readelf','-d',str(p)],capture_output=True,text=True).stdout
    native.append((str(p.relative_to(ROOT)),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),subprocess.run(['file','-b',str(p)],capture_output=True,text=True).stdout.strip(),';'.join(re.findall(r'Shared library: \[([^]]+)\]',dyn)),';'.join(re.findall(r'FLAGS_1.*?: (.*)',dyn))))
write_tsv('native-elf-ledger.tsv',['file','bytes','sha256','file_type','dt_needed','dynamic_flags'],native)
# Domain classes
classes=[]; classrx=re.compile(r'Activity|Fragment|Dialog|Chart|Trade|Order|History|News|Mail|Chat|Account|Settings|Symbol|Journal|Terminal|Network|Quote|Channel',re.I)
for p in sorted((ROOT/'source/sources/net/metaquotes/metatrader4').rglob('*.java')):
    if classrx.search(p.stem): classes.append((str(p.relative_to(ROOT)),p.stem,'java-like'))
for p in sorted((ROOT/'source/sources/net/metaquotes/channels').rglob('*.java')): classes.append((str(p.relative_to(ROOT)),p.stem,'channels'))
write_tsv('screen-domain-class-ledger.tsv',['file','class','namespace'],classes)
summary=[('navigation rows',len(nav)),('navigation destinations',sum(1 for r in nav if r[2] in ('fragment','dialog','navigation'))),('resource files',len(resrows)),('settings/storage hits',len(storage)),('network URL occurrences',len(network)),('JNI declaration rows',len(jni)),('native ELF files',len(native)),('screen/domain classes',len(classes))]
with (OUT/'ledger-summary.txt').open('w',encoding='utf-8') as f:
    f.write('# Static ledger summary\n')
    for k,v in summary: f.write(f'{k}\t{v}\n')
