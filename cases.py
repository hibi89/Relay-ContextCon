cases=[
('P17','Blank PDF export','Charts vanish in the downloaded report','Switch PDF rendering to Vector, then export one page to verify the chart.'),
('T42','Calendar offset','Meetings appear one hour late','Set the workspace time zone to the event region and refresh the calendar.'),
('C08','CSV accents','Customer names have broken characters','Choose UTF-8 in the import preview and check one accented name before importing.'),
('M33','Muted notifications','Desktop alerts never appear','End quiet hours on the desktop and send a test notification.'),
('S61','Stale totals','The dashboard still shows yesterday’s count','Refresh the dashboard snapshot and compare its timestamp with the source.'),
('F91','Missing typeface','The shared slide uses a fallback font','Embed the licensed font in the presentation and reopen a preview.')]
variants=['','Can you help? ','New workspace. ','After sign-in, ','Second report: ','After upgrading, ']
def tickets():
    for j,prefix in enumerate(variants):
        for i,(code,title,detail,fix) in enumerate(cases):
            yield dict(id=101+j*6+i,code=code,title=title,body=prefix+detail+'.',version='4.0' if j==5 else '3.2',agent=['Iris','Noah','June'][j%3])
def handbook():
    return '\n'.join(f'Atlas 3.2 | {code} | {title} | {fix}' for code,title,_,fix in cases)
