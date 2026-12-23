"""Draw the profile locally, or refresh the four public projects with --live."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from math import cos, sin, pi
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET
import json
import os
import sys
import time
import urllib.error
import urllib.request

PROJECTS = [
    ('moon', 'MoonLabeler', 'MoonLabeler', '月面配准与地貌标注', '月面标注'),
    ('stack', 'AstroDrizzle-Studio', 'AstroDrizzle Studio', 'Drizzle 叠加与场旋校正', 'Drizzle 叠加'),
    ('eclipse', 'Lunar-Eclipse-Align-Tool', 'Lunar Eclipse Align Tool', '月食序列圆面对齐', '月食对齐'),
    ('sun', 'XiheFITSProcessor', 'Xihe FITS Processor', '羲和号 FITS 拆分与转换', '羲和 FITS'),
]
# These links are displayed in the same grid, outside the four-repository data query.
EXTRA_CARDS = [
    ('scripts', 'Fluorine7-PixInsight-Scripts', 'PixInsight 脚本', '批量重命名、叠加与关键字编辑', 'PixInsight 脚本'),
    ('wbcal', 'wbcal', 'wbcal', '从 RAW 计算白平衡系数', 'wbcal 白平衡'),
    ('coords', 'j2000-jnow-converter', 'J2000 ↔ JNow', '赤经与赤纬的历元转换', 'J2000 ↔ JNow'),
    ('diffraction', 'AstroDiffraction-PixInsight-Releases#readme', 'AstroDiffraction', 'PixInsight 衍射星芒 · 闭源，仅提供安装包', '星芒插件'),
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
    <path d="M-14 -9h4m3 0h4m12 0h4" stroke="#ffca8c" stroke-width="2"/>
    </g><rect width="848" height="150" fill="url(#shade)"/>
    <text x="35" y="73" font-size="30" letter-spacing=".6" font-weight="500" fill="#f3f6fc">Fluorine7</text>
    <g class="tag"><text x="36" y="101" font-size="12.5" letter-spacing="1.5" fill="#c1cede">个人主页</text>
    <path d="M100 100l8 -8m-7 0h7v7" fill="none" stroke="#c1cede" stroke-width="1.2"/></g></g>''')
    save('observatory',848,150,''.join(art),'@media(max-width:480px){.tag{transform:translate(-31px,-75px) scale(1.88)}}')


def art_for(key):
    rng = Random(42)
    if key=='scripts':
        return '''<defs><linearGradient id="page" x2=".7" y2="1">
        <stop stop-color="#b2c5f6"/><stop offset="1" stop-color="#7565c1"/></linearGradient></defs>
        <rect x="-19" y="-21" width="37" height="45" rx="4" fill="#7466bd" opacity=".52" transform="rotate(-14)"/>
        <path d="M-14 -24H7L19 -12V20Q19 24 15 24H-14Q-18 24 -18 20V-20Q-18 -24 -14 -24" fill="url(#page)" stroke="#99a1dc" stroke-width=".8"/>
        <path d="M7 -24V-15Q7 -12 10 -12H19Z" fill="#dde6ff"/>
        <path d="M-6 -3l-6 5 6 5M7 -3l6 5 -6 5M3 -6l-5 16" stroke="white" stroke-linejoin="round" stroke-linecap="round" stroke-width="2" fill="none"/>
        <path d="M-11 16H6M9 16H12" stroke="#d8e2ff" stroke-width="1.7" stroke-linecap="round"/>
        <path d="M-27 -17Q-21 -17 -21 -24Q-21 -17 -15 -17Q-21 -17 -21 -10Q-21 -17 -27 -17" fill="#b7abf8"/>'''
    if key=='wbcal':
        return '''<defs>
        <radialGradient id="r" cx=".3" cy=".15" r=".82"><stop stop-color="#ffb09d"/><stop offset="1" stop-color="#ed6477"/></radialGradient>
        <radialGradient id="g" cx=".35" cy=".25" r=".8"><stop stop-color="#88efc9"/><stop offset="1" stop-color="#36b795"/></radialGradient>
        <radialGradient id="b" cx=".3" cy=".2" r=".8"><stop stop-color="#a7daff"/><stop offset="1" stop-color="#5688dc"/></radialGradient>
        <clipPath id="red"><circle cy="-11" r="16"/></clipPath>
        <clipPath id="green"><circle cx="-11" cy="8" r="16"/></clipPath></defs>
        <circle cy="-11" r="16" fill="url(#r)"/><circle cx="-11" cy="8" r="16" fill="url(#g)"/>
        <circle cx="11" cy="8" r="16" fill="url(#b)"/>
        <circle clip-path="url(#green)" cx="11" cy="8" r="16" fill="#8be2ef"/>
        <g clip-path="url(#red)"><circle cx="-11" cy="8" r="16" fill="#ffdf9d"/>
        <circle cx="11" cy="8" r="16" fill="#e2b5f0"/>
        <circle clip-path="url(#green)" cx="11" cy="8" r="16" fill="white"/></g>'''
    if key=='coords':
        return '''<defs><radialGradient id="sphere" cx=".25" cy=".2" r=".82">
        <stop stop-color="#8acbd4"/><stop offset="1" stop-color="#365789"/></radialGradient></defs>
        <g transform="rotate(21)" fill="none"><circle r="23" fill="url(#sphere)" stroke="#7dabbf" stroke-width=".9"/>
        <path d="M0 -30V30" stroke="#9bd5e0" stroke-width="1.1"/>
        <g stroke="#e1f6ff" opacity=".8" stroke-width=".8">
        <ellipse rx="12" ry="23"/><ellipse rx="23" ry="6"/>
        <path d="M-19 -13Q0 -4 19 -13M-19 13Q0 22 19 13"/></g>
        <path d="M-22 4Q-33 10 -27 13Q-17 19 14 -5Q36 -23 20 -17" stroke="#f3bc7e" stroke-width="1.5"/>
        <circle cx="14" cy="-5" r="2.8" fill="#ffda8b" stroke="#fff6d0" stroke-width=".8"/>
        <circle cy="-29" r="1.7" fill="#74bfcf"/></g>'''
    if key=='diffraction':
        return '''<defs><radialGradient id="glow">
        <stop stop-color="#fff"/><stop offset=".13" stop-color="#fff2c0"/>
        <stop offset=".25" stop-color="#f8c785" stop-opacity=".94"/><stop offset=".5" stop-color="#df946a" stop-opacity=".38"/>
        <stop offset="1" stop-color="#d69190" stop-opacity="0"/></radialGradient></defs>
        <circle r="30" fill="url(#glow)"/>
        <g transform="rotate(27)"><path d="M-33 0L-4 -2L-2 -4L0 -33L2 -4L4 -2L33 0L4 2L2 4L0 33L-2 4L-4 2Z" fill="#ffce88" stroke="#ecad6a" stroke-width=".45"/>
        <path d="M-24 0Q0 0 0 -24Q0 0 24 0Q0 0 0 24Q0 0 -24 0" fill="#fffcdf"/>
        <circle r="4.7" fill="#fffef5"/></g>
        <path d="M-26 -13q6 0 6 -6q0 6 6 6q-6 0 -6 6q0 -6 -6 -6M16 18q5 0 5 -5q0 5 5 5q-5 0 -5 5q0 -5 -5 -5" fill="#92afd9"/>
        <circle cx="23" cy="-13" r="1.35" fill="#f7bf8a"/><circle cx="-17" cy="21" r="1.3" fill="#c2a1d7"/>'''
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
    for i,(key,repo,title,desc,short) in enumerate(PROJECTS + EXTRA_CARDS):
        # A gutter inside each image avoids relying on whitespace in GitHub Markdown.
        x=9 if i%2 else 0
        compact=f'<text class="name compact" x="23" y="63" font-size="29" font-weight="500">{short}</text>'
        if key=='diffraction':
            compact=f'''<g class="compact"><text class="name" x="23" y="44" font-size="29" font-weight="500">{short}</text>
            <text class="desc" x="23" y="81" font-size="25">闭源 · 仅安装包</text></g>'''
        save(key,424,104,f'''<g transform="translate({x} 0)">
        <rect class="card" x=".5" y=".5" width="414" height="103" rx="9"/>
        <g class="wide">
        <text class="name" x="23" y="45" font-size="15" font-weight="550">{title}</text>
        <text class="desc" x="23" y="71" font-size="12.5">{desc}</text></g>
        {compact}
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


def retry_delay(error, attempt):
    """Follow GitHub's rate-limit headers. Leave permission errors alone."""
    headers = error.headers
    retry_after = headers.get('Retry-After', '')
    exhausted = headers.get('X-RateLimit-Remaining') == '0'
    if error.code in (403, 429):
        if (error.code == 403 and not exhausted and not retry_after
                and 'rate limit' not in str(error.reason).lower()
                and b'rate limit' not in error.read(2048).lower()):
            return None
        delay = int(retry_after) if retry_after.isdigit() else 60 * 2**attempt
        reset = headers.get('X-RateLimit-Reset', '')
        if exhausted and reset.isdigit():
            delay = max(delay, int(reset) - int(time.time()) + 2)
        return max(1, delay)
    if error.code in (500, 502, 503, 504):
        return max(5 * 2**attempt, int(retry_after) if retry_after.isdigit() else 0)
    return None


def api(path):
    token = os.environ.get('PROFILE_API_TOKEN')
    if os.environ.get('GITHUB_ACTIONS') == 'true' and not token:
        raise RuntimeError('Missing PROFILE_API_TOKEN in the render step')
    request = urllib.request.Request('https://api.github.com/repos/Fluorine7/' + path,
                                     headers={'Accept': 'application/vnd.github+json',
                                              'User-Agent': 'Fluorine7-profile'})
    if token:
        request.add_unredirected_header('Authorization', 'Bearer ' + token)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            with error:
                delay = retry_delay(error, attempt)
                if delay is None or delay > 3660 or attempt == 2:
                    raise
                reason = f'HTTP {error.code}'
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            if attempt == 2:
                raise
            delay = 5 * 2**attempt
            reason = type(error).__name__
        print(f'GitHub API {reason} for {path.split("/")[0]}, retrying in {delay}s', flush=True)
        time.sleep(delay)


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
