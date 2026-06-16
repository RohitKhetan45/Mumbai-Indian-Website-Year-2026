import re
import json
import urllib.request

url = 'https://www.iplt20.com/teams/mumbai-indians/squad'
html = urllib.request.urlopen(url).read().decode('utf-8', 'ignore')

players = []
for m in re.finditer(r'data-player_name="([^"]+)"\s+href="([^"]+/players/[^"]+/(\d+))', html):
    name = m.group(1).strip()
    pid = m.group(3).strip()
    players.append((name, pid))

if not players:
    for m in re.finditer(r'href="https://www.iplt20.com/players/[^/]+/(\d+)"', html):
        players.append((None, m.group(1).strip()))

seen = set()
uniq = []
for name, pid in players:
    if pid not in seen:
        seen.add(pid)
        uniq.append((name, pid))
players = uniq

print('Found', len(players), 'players')
for name, pid in players:
    feed = f'https://ipl-stats-sports-mechanic.s3.ap-south-1.amazonaws.com/ipl/feeds/stats/player/{pid}-playerstats.js?onPlayerStats=_jqjsp'
    try:
        text = urllib.request.urlopen(feed).read().decode('utf-8', 'ignore')
        match = re.search(r'onPlayerStats\((.*)\);?$', text, re.S)
        if not match:
            print('NO JSON', pid, name)
            continue
        data = json.loads(match.group(1))
    except Exception as e:
        print('ERROR', pid, name, e)
        continue
    bat = [item for item in data.get('Batting', []) if item.get('Year') == '2026']
    bowl = [item for item in data.get('Bowling', []) if item.get('Year') == '2026']
    if name is None:
        name = bat[0].get('PlayerName') if bat else (bowl[0].get('PlayerName') if bowl else 'UNKNOWN')
    print('---')
    print(name, pid)
    if bat:
        print('Batting:', bat[0])
    else:
        print('Batting: none')
    if bowl:
        print('Bowling:', bowl[0])
    else:
        print('Bowling: none')
