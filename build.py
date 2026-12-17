from datetime import datetime, timezone, timedelta
import random, json, sys, urllib.request, html
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET

live = '--live' in sys.argv
today = datetime.now(timezone.utc).date()
start = today - timedelta(days=364)
total = Counter()
random.seed(7)

def api(path):
    with urllib.request.urlopen('https://api.github.com/repos/Fluorine7/'+path,timeout=30) as f:
        return json.load(f)

def svg(name,w,h,body):
    data=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>text{{font-family:Arial,sans-serif;fill:#eef7ff}}.small{{font-family:monospace;fill:#9cdde7;font-size:16px}}@media(prefers-reduced-motion:reduce){{.move{{display:none}}}}</style>
<radialGradient id="bg" cx="77%" cy="40%" r="76%"><stop stop-color="#193c59"/><stop offset="1" stop-color="#080f21"/></radialGradient>
<rect width="100%" height="100%" rx="16" fill="url(#bg)"/>{body}</svg>'''
    ET.fromstring(data)
    Path(name+'.svg').write_text(data)

def orbit(path):
    return f'''<path d="{path}" stroke="#72decf" opacity=".4" fill="none" stroke-dasharray="5 6"/>
<g class="move"><animateMotion dur="18s" repeatCount="indefinite" rotate="auto" path="{path}"/>
<path stroke="#b2ffff" d="M-45 0H0"/><path fill="#87caff" stroke="#ecffff" d="M-3 -16h6v32h-6z"/><rect x="-6" y="-5" width="12" height="10" fill="#ffcc85"/></g>'''

sky=''.join(f'<circle cx="{random.randrange(960)}" cy="{random.randrange(240)}" r="{random.choice([.45,.7,1,1.5])}" fill="#dbfaff" opacity=".6"/>' for _ in range(225))
sky+='<g transform="translate(736 116)" fill="none"><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="200s" repeatCount="indefinite"/>'
for i in range(100):
    r=random.randrange(17,267)
    sky+=f'<circle r="{r}" transform="rotate({random.randrange(360)})" stroke="{random.choice(["#85d8ff","#ffe0b9","#81f4ea"])}" stroke-opacity=".48" stroke-dasharray="{r*.63:.1f} 2000"/>'
svg('sky',960,240,sky+'''</g><path stroke="#ffcd92" d="M-22 0H22M0 -22V22"/><circle r="10" stroke="#ffcd92"/></g>
<text x="45" y="59" class="small" letter-spacing="4">ASTROPHOTOGRAPHY</text>
<text x="41" y="143" font-size="78" font-weight="bold">Fluorine7</text>
<text x="46" y="188" font-size="21">天文摄影　 /　图像处理　 /　软件开发</text>'''+orbit('M365 250 Q530 78 999 48'))

projects=[
('moon','MoonLabeler','月面地貌标注','#b4deff','<circle r="24"/><circle cx="-7" cy="-6" r="7"/><circle cx="9" cy="10" r="4"/>'),
('stack','AstroDrizzle-Studio','Drizzle 叠加','#7dedd4','<path d="M-27 0L0 -14L27 0L0 14ZM-27 9L0 23L27 9M-27 -9L0 -23L27 -9"/>'),
('eclipse','Lunar-Eclipse-Align-Tool','月食圆面对齐','#ff9978','<circle r="23"/><path d="M0 -23Q-30 0 0 23M-32 0H32M0 -32V32"/>'),
('sun','XiheFITSProcessor','羲和 FITS 处理','#ffd38b','<circle r="18"/>'+''.join(f'<path transform="rotate({i*30})" d="M0 22v7"/>' for i in range(12)))]
for key,repo,desc,color,icon in projects:
    info='GitHub  ↗'
    if live:
        meta=api(repo)
        assert meta['visibility']=='public' and meta['full_name']=='Fluorine7/'+repo
        releases=api(repo+'/releases?per_page=100')
        stable=next((r for r in releases if not r['prerelease']),None)
        info='★ '+str(meta['stargazers_count'])
        if stable:
            info+='   '+html.escape(stable['tag_name'][:12])+'   ↓ '+str(sum(a['download_count'] for a in stable['assets']))+'   '+stable['published_at'][:10]
        else:
            info+='   updated '+meta['pushed_at'][:10]
        for page in range(1,101):
            rows=api(repo+f'/commits?author=Fluorine7&since={start}T00:00:00Z&per_page=100&page={page}')
            total.update(row['commit']['committer']['date'][:10] for row in rows)
            if len(rows)<100: break
    svg(key,460,134,f'''<g transform="translate(49 54)" stroke="{color}" stroke-width="2" fill="none">{icon}</g>
<text x="95" y="43" font-size="24" font-weight="bold">{repo.replace('-',' ')}</text>
<text x="96" y="76" font-size="19">{desc}</text>
<path stroke="{color}" d="M30 95H429" opacity=".35"/><text x="30" y="119" style="font-size:14px" class="small">{info}</text>''')
if live:
    counts=[total[str(start+timedelta(days=i))] for i in range(365)]
    days=sum(bool(n) for n in counts[-30:])
    body=f'<text x="30" y="36" class="small">{start} — {today}   /   {sum(counts)} COMMITS</text>'
    for i,n in enumerate(counts):
        x,y=37+i//7*17,65+i%7*17
        color='#415772' if not n else '#8ae6ff' if n<4 else '#ffda97'
        body+=f'<circle cx="{x}" cy="{y}" r="{min(7,1.3+n**.5*1.65):.1f}" fill="{color}"/>'
    body+=f'<text x="30" y="212" class="small">ACTIVE DAYS   {days} / 30</text><path stroke="#324e67" stroke-width="6" d="M280 207h640"/><path stroke="#7debdc" stroke-width="6" d="M280 207h{640*days/30}"/>'
    svg('activity',960,236,body+orbit('M-20 171 Q460 5 980 128'))
    p=Path('README.md')
    p.write_text(p.read_text().split('<!-- calendar -->')[0]+'''<!-- calendar -->
### 提交星图

![四个开源项目过去一年的提交与近 30 天活跃天数](activity.svg)

每颗星代表一天，从左到右按周排列。星点越大，当天提交越多。仅统计上方四个卡片项目默认分支中 Fluorine7 的提交，日期按 UTC 计算。

卡片中的 ↓ 表示所列正式版的附件下载次数。
''')
