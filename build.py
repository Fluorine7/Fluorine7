"""Draw the profile locally, or refresh the four public projects with --live."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from math import cos, sin, pi
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET
import json
import sys
import urllib.request

PROJECTS = [
    ('moon', 'MoonLabeler', 'MoonLabeler', '月面配准与地貌标注', '月面标注'),
    ('stack', 'AstroDrizzle-Studio', 'AstroDrizzle Studio', 'Drizzle 叠加与场旋校正', 'Drizzle 叠加'),
    ('eclipse', 'Lunar-Eclipse-Align-Tool', 'Lunar Eclipse Align Tool', '月食序列圆面对齐', '月食对齐'),
    ('sun', 'XiheFITSProcessor', 'Xihe FITS Processor', '羲和号 FITS 拆分与转换', '羲和 FITS'),
]
FONT = 'system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, PingFang SC, Microsoft YaHei, sans-serif'


def save(name, w, h, body, style=''):
    doc = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>text{{font-family:{FONT}}}{style}
@media(prefers-reduced-motion:reduce){{.moving{{display:none}}}}</style>
{body}
</svg>'''
    ET.fromstring(doc)
    Path(name + '.svg').write_text(doc, encoding='utf-8')


def dot(x, y, radius, color, opacity=1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="{color}" opacity="{opacity:.2f}"/>'


def landscape():
    rng = Random(71)
    art = ['''<defs>
    <linearGradient id="sky" x2="0" y2="1">
      <stop stop-color="#060f22"/><stop offset=".52" stop-color="#182d4b"/>
      <stop offset=".82" stop-color="#5a6082"/><stop offset="1" stop-color="#f8b896"/>
    </linearGradient>
    <radialGradient id="dawn"><stop stop-color="#ffbd85"/><stop offset=".38" stop-color="#f99e77" stop-opacity=".57"/><stop offset="1" stop-color="#f48975" stop-opacity="0"/></radialGradient>
    <linearGradient id="shade"><stop stop-color="#081528" stop-opacity=".93"/><stop offset=".55" stop-color="#081528" stop-opacity="0"/></linearGradient>
    <linearGradient id="tail"><stop stop-color="#eaf8ff" stop-opacity="0"/><stop offset="1" stop-color="#eaf8ff"/></linearGradient>
    <clipPath id="frame"><rect width="848" height="150" rx="9"/></clipPath>
    </defs>
    <g clip-path="url(#frame)"><rect width="848" height="150" fill="url(#sky)"/>
    <ellipse cx="576" cy="148" rx="306" ry="84" fill="url(#dawn)"/>''']
    for i in range(285):
        x, y = rng.uniform(0,848), rng.uniform(0,125)
        art.append(dot(x,y,rng.uniform(.25,.88),'#e3edff',rng.uniform(.2,.82)))
    # Draw star trails about a shared pole.
    art.append('<g fill="none" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" from="0 610 58" to="360 610 58" dur="360s" repeatCount="indefinite"/>')
    for i in range(104):
        r = rng.uniform(8,297)
        a = rng.uniform(0,2*pi)
        b = a + rng.uniform(.14,.51)
        x,y = 610+r*cos(a),58+r*sin(a)
        u,v = 610+r*cos(b),58+r*sin(b)
        col = rng.choice(['#d3ecff','#96c7ff','#fff0d9','#b9d6ff'])
        art.append(f'<path d="M{x:.1f} {y:.1f}A{r:.1f} {r:.1f} 0 0 1 {u:.1f} {v:.1f}" stroke="{col}" stroke-width="{rng.uniform(.35,.81):.2f}" opacity="{rng.uniform(.16,.57):.2f}"/>')
    art.append('''</g><circle cx="610" cy="58" r="1.2" fill="#fff"/>
    <g class="moving"><animateMotion dur="24s" repeatCount="indefinite" rotate="auto" path="M278 123 Q535 18 950 -10"/>
    <path d="M-82 0H0" stroke="url(#tail)" stroke-width=".85"/><circle r="4.5" fill="#fff" opacity=".14"/><circle r="1.6" fill="white"/></g>''')
    # Fractal subdivision gives each ridge a different skyline.
    def ridge(x,y,u,v,amp):
        if u-x<2:
            return f'L{u:.1f} {v:.1f}'
        mid = (x+u)/2
        height = (y+v)/2+rng.uniform(-amp,amp)
        return ridge(x,y,mid,height,amp*.60)+ridge(mid,height,u,v,amp*.60)

    def layer(color, heights, amp):
        d = f'M0 {heights[0]}'
        step = 848/(len(heights)-1)
        for i,y in enumerate(heights[1:]):
            d += ridge(i*step,heights[i],(i+1)*step,y,amp)
        art.append(f'<path fill="{color}" d="{d}V151H0Z"/>')

    layer('#404262',[87,95,82,101,112,95,108,83,111,118,104,125,119,107,81,94,77],6)
    layer('#232d49',[101,94,112,128,117,112,124,108,121,131,127,131,123,119,103,97,111],4)
    layer('#0b162b',[108,122,121,135,128,136,131,127,139,142,138,131,115,111,112,117,124],3)
    art.append('''<g transform="translate(714 114)" fill="#0a1427">
    <path d="M-29 2v-6h9v-14h40v15h10v7zM-19 -19A19 19 0 0 1 19 -19Z"/>
    <path d="M-21 -18H21M-20 -16H20" stroke="#091225" stroke-width="2"/>
    <path d="M-16 -24Q-14 -35 -4 -38L2 -38Q-7 -32 -8 -23Z" fill="#49577b"/>
    <path d="M-19 -19A19 19 0 0 1 -6 -37" fill="none" stroke="#c9d6f2" stroke-width=".9"/>
    <path d="M-11 -27l-12 -11" stroke="#091225" stroke-width="4"/><path d="M-26 -35l6 -6" stroke="#091225" stroke-width="2"/>
    <path d="M-14 -9h4m3 0h4m12 0h4" stroke="#ffca8c" stroke-width="2"/>
    </g><rect width="848" height="150" fill="url(#shade)"/>
    <text x="35" y="73" font-size="30" letter-spacing=".6" font-weight="500" fill="#f3f6fc">Fluorine7</text>
    <g class="tag"><text x="36" y="101" font-size="12.5" letter-spacing="1.5" fill="#c1cede">天文摄影作品集</text>
    <path d="M144 100l8 -8m-7 0h7v7" fill="none" stroke="#c1cede" stroke-width="1.2"/></g></g>''')
    save('sky',848,150,''.join(art),'@media(max-width:480px){.tag{transform:translate(-31px,-75px) scale(1.88)}}')


def art_for(key):
    rng = Random(42)
    if key=='stack':
        shapes=[]
        for i,col in enumerate(('#5378c3','#64bcb9','#b5dfeb')):
            shapes.append(f'<g transform="translate(0 {12-i*12}) scale(1 .56) rotate(45)"><rect x="-21" y="-21" width="42" height="42" rx="2" fill="{col}" fill-opacity=".76" stroke="#5485a0" stroke-width="1.1"/>')
            for _ in range(14):
                shapes.append(dot(rng.uniform(-18,18),rng.uniform(-18,18),rng.uniform(.5,1.45),'white',.9))
            shapes.append('</g>')
        shapes.append('<path d="M-7 -13Q1 -14 2 -23Q3 -14 11 -13Q3 -12 2 -3Q1 -12 -7 -13" fill="#fff"/>')
        return ''.join(shapes)
    palette = {
        'moon':('#e4ebf2','#adbed1','#566b89','#344964'),
        'eclipse':('#ffc48e','#c25937','#491c30','#401322'),
        'sun':('#ffe597','#ffb340','#ed6429','#db5916')
    }
    a,b,c,ink=palette[key]
    cx,cy = ('12%','20%') if key=='eclipse' else ('33%','31%')
    art=[f'''<defs><radialGradient id="orb" cx="{cx}" cy="{cy}" r="79%"><stop stop-color="{a}"/><stop offset=".67" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>
    <clipPath id="limb"><circle r="24"/></clipPath></defs>''']
    if key=='sun':
        for i in range(22):
            art.append(f'<path d="M-5 -23 C-10 {-rng.randint(25,34)} 3 {-rng.randint(24,35)} 4 -23" transform="rotate({rng.randrange(360)})" stroke="#ff9a39" opacity=".57" stroke-width=".8" fill="none"/>')
    art.append('<circle r="24" fill="url(#orb)"/><g clip-path="url(#limb)">')
    if key!='sun':
        art.append(f'<path fill="{ink}" opacity=".24" d="M-23 -9q3 -9 10 -7t7 10q0 5 -4 6l-1 9 -6 -4 -6 -9z M-6 -5q4 -6 7 -3l6 5 6 -3 4 5 -6 4 -1 6 -4 -1 -2 -5 -5 -1z M1 -12q4 -8 9 -2l-1 5 -8 1z"/>')
        for i in range(55):
            x,y=rng.uniform(-24,24),rng.uniform(-24,24)
            r=rng.uniform(.45,1.85)
            art.extend([dot(x,y+.5,r,'#fff',.24),dot(x,y,r,ink,.24)])
    else:
        for i in range(144):
            art.append(dot(rng.uniform(-24,24),rng.uniform(-24,24),rng.uniform(.3,1.2),rng.choice([ink,'#fff6ce']),.34))
        art.append('<path d="M-15 -6q2 1 5 0l4 3M7 11l3 -3 4 1" fill="none" stroke="#c94e20" stroke-width="1.8" stroke-dasharray="2 1.4"/>')
    art.append('</g>')
    if key=='moon':
        art.append('<path d="M-9 -8l14 -14h22M8 7l8 11h14" fill="none" stroke="#52769f" stroke-width=".9"/><circle cx="-9" cy="-8" r="2.3" fill="#fff"/><circle cx="8" cy="7" r="2" fill="#fff"/>')
    if key=='eclipse':
        art.append('<path d="M-32 13L32 -13" stroke="#f5ab87" stroke-width="1" stroke-dasharray="2 3"/><circle r="29" fill="none" stroke="#d69680" stroke-width=".7" stroke-dasharray="3 4"/>')
    return ''.join(art)


def cards():
    for i,(key,repo,title,desc,short) in enumerate(PROJECTS):
        # A gutter inside each image avoids relying on whitespace in GitHub Markdown.
        x=9 if i%2 else 0
        save(key,424,104,f'''<g transform="translate({x} 0)">
        <rect class="card" x=".5" y=".5" width="414" height="103" rx="9"/>
        <g class="wide">
        <text class="name" x="23" y="45" font-size="15" font-weight="550">{title}</text>
        <text class="desc" x="23" y="71" font-size="12.5">{desc}</text></g>
        <text class="name compact" x="23" y="63" font-size="29" font-weight="500">{short}</text>
        <g transform="translate(356 52)">{art_for(key)}</g></g>''','''
        .card{fill:#fbfcfe;stroke:#dce3ec}.name{fill:#202c40}.desc{fill:#566678}
        .compact{display:none}
        @media(prefers-color-scheme:dark){.card{fill:#111923;stroke:#2d3949}.name{fill:#e4edf6}.desc{fill:#a3b5c9}}
        @media(max-width:335px){.wide{transform:translate(-6px,-15px) scale(1.3)}}
        @media(max-width:245px){.wide{display:none}.compact{display:inline}}
        ''')


def activity(counts,commits):
    days=sum(n>0 for n in counts[-30:])
    body=['''<rect width="848" height="156" rx="9" class="panel"/>
    <defs><linearGradient id="trail"><stop stop-color="#77ace4" stop-opacity="0"/><stop offset="1" stop-color="#77ace4"/></linearGradient></defs>''']
    body.append(f'''<g class="label"><text x="24" y="33" font-size="13" font-weight="500">过去一年　{commits} 次提交</text></g>
    <g class="recent"><text x="710" y="33" font-size="12.5" text-anchor="end">近 30 天活跃 {days} 天</text>
    <path d="M727 29H824" stroke-width="4" stroke-linecap="round" class="track"/>''')
    if days:
        body.append(f'<path d="M727 29h{97*days/30:.2f}" stroke-width="4" stroke-linecap="round" stroke="#5988c2"/>')
    body.append('</g>')
    for i,n in enumerate(counts):
        x,y=26+i//7*15.3,57+i%7*12.2
        if not n:
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.2" class="inactive"/>')
        elif n>=6:
            r=min(6,3.1+n*.24)
            body.append(f'<path transform="translate({x:.1f} {y:.1f}) scale({r:.1f})" d="M0 -1Q.1 -.1 1 0Q.1 .1 0 1Q-.1 .1 -1 0Q-.1 -.1 0 -1" class="peak"/>')
        else:
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.9+.34*n:.1f}" class="active"/>')
    body.append('''<g class="moving"><animateMotion dur="28s" repeatCount="indefinite" rotate="auto" path="M-20 138 Q305 48 949 55"/>
    <path d="M-63 0H-3" stroke="url(#trail)" stroke-width="1.1"/>
    <path d="M-2 -9H2V9H-2Z" fill="#648fc1"/><path d="M-3 -2H3V2H-3Z" fill="#e0a662"/></g>''')
    save('activity',848,156,''.join(body),'''
    .panel{fill:#f6f8fb}.label{fill:#28354a}.recent{fill:#4d6079}.track{stroke:#d7e0ec}
    .inactive{fill:#c9d4e2}.active{fill:#5082bf}.peak{fill:#bf6828}
    @media(prefers-color-scheme:dark){.panel{fill:#111c2d}.label{fill:#d7e6f9}.recent{fill:#b2cbe7}
    .track{stroke:#354a66}.inactive{fill:#3c516f}.active{fill:#8ecbff}.peak{fill:#ffce8e}}
    @media(max-width:570px){.label{transform:translate(-21px,-26px) scale(1.95)}.recent{transform:translate(-782px,-26px) scale(1.95)}}
    ''')


def api(path):
    with urllib.request.urlopen('https://api.github.com/repos/Fluorine7/'+path,timeout=30) as f:
        return json.load(f)


def collect(today):
    start=today-timedelta(days=364)
    total=Counter()
    rows=[]
    for key,repo,title,desc,short in PROJECTS:
        meta=api(repo)
        if meta['visibility']!='public' or meta['full_name']!='Fluorine7/'+repo:
            raise ValueError('Only the listed public projects are supported')
        releases=api(repo+'/releases?per_page=100')
        stable=next((r for r in releases if not r['prerelease'] and not r['draft']),None)
        if stable:
            downloads=sum(a['download_count'] for a in stable['assets'])
            rows.append((meta['stargazers_count'],stable['tag_name'],downloads,stable['published_at'][:10]))
        else:
            rows.append((meta['stargazers_count'],'—','—','—'))
        for page in range(1,101):
            entries=api(repo+f'/commits?author=Fluorine7&since={start}T00:00:00Z&per_page=100&page={page}')
            total.update(row['commit']['committer']['date'][:10] for row in entries)
            if len(entries)<100:
                break
    counts=[total[str(start+timedelta(days=i))] for i in range(365)]
    return counts,sum(counts),rows


def update(today,counts,commits,rows):
    activity(counts,commits)
    path=Path('README.md')
    intro=path.read_text(encoding='utf-8').split('<!-- stats -->')[0]
    table=[]
    for project, (stars,tag,downloads,date) in zip(PROJECTS,rows):
        _,repo,title,_,_=project
        clean=escape(tag).replace('|','&#124;').replace('[','&#91;').replace(']','&#93;').replace(chr(10),' ')
        table.append(f'| [{title}](https://github.com/Fluorine7/{repo}/releases) | {clean} | {date} | {downloads} | {stars} |')
    path.write_text(intro+'''<!-- stats -->
<details>
<summary>版本与下载统计</summary>

| 开源工具 | 版本 | 发布日期 | 该版本下载次数 | Stars |
| --- | --- | --- | ---: | ---: |
'''+chr(10).join(table)+f'''

下载次数为所列正式版所有附件的下载量之和。星图统计截至 {today} 的 365 天内，Fluorine7 在这四个项目默认分支上的提交（UTC）。每个点代表一天，每列代表一周，星形表示当天至少有 6 次提交。

</details>
''',encoding='utf-8')


if __name__=='__main__':
    landscape()
    cards()
    if '--live' in sys.argv:
        today=datetime.now(timezone.utc).date()
        update(today,*collect(today))
