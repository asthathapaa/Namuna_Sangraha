import subprocess, re, sys

# get head version
head = subprocess.check_output(['git','show','HEAD:index.html'], text=False).decode('utf-8')
cur = open('index.html','rb').read().decode('utf-8')

# Build a map of fixes by using head as source of truth for specific known-broken lines
# We'll replace the whole corrupted line with the head line when the line is uniquely identifiable by surrounding context.
def get_line_containing(s, needle):
    for line in s.split('\n'):
        if needle in line:
            return line
    return None

fixes = [
    ('<!-- QA + AWS', 'side by side'),
    ('View on Credly', '↗'),
    ('Live Site', '↗'),
    ('Pokhara University', '2022'),
    ('2026 Astha Thapa', 'text-center'),
]

# For each broken line in cur, find matching head line
cur_lines = cur.split('\n')
head_lines = head.split('\n')

# Replace by matching on key fragments
for i, line in enumerate(cur_lines):
    if 'glider-prev' in line and '<button' in line:
        cur_lines[i] = '        <button class="glider-prev">«</button>'
    elif 'glider-next' in line and '<button' in line:
        cur_lines[i] = '        <button class="glider-next">»</button>'
    elif 'View on Credly' in line and '↗' not in line:
        # get from head
        hl = get_line_containing(head, 'View on Credly')
        # there are two; determine which by nearby context
        # just replace the garbled tail
        cur_lines[i] = re.sub(r'View on Credly\s*.*?(</a>)', r'View on Credly ↗\1', line)
    elif 'Live Site' in line and '↗' not in line:
        cur_lines[i] = re.sub(r'Live Site\s*.*?(</a>)', r'Live Site ↗\1', line)
    elif 'Pokhara University' in line and '·' not in line:
        hl = get_line_containing(head, 'Pokhara University')
        if hl: cur_lines[i] = hl
    elif '2026 Astha Thapa' in line and '©' not in line:
        hl = get_line_containing(head, '2026 Astha Thapa')
        if hl: cur_lines[i] = hl

# Also fix comment banners and the standalone arrow anchors
# standalone arrow: a line that is just whitespace + garbled chars (the arrow link text)
new_lines = []
for i, line in enumerate(cur_lines):
    s = line.strip()
    # corrupted standalone arrow like �+-
    if re.fullmatch(r'[^\w\s<>"]{1,6}\+-?', s) or re.fullmatch(r'\ufffd\+-?', s) or (s and not any(c.isalnum() for c in s) and '+-' in s):
        # check context - is this inside an <a> that should have ↗ ?
        # look around
        prev = ''.join(cur_lines[max(0,i-2):i])
        if 'hover:opacity-50' in prev or 'arrow' in prev.lower() or True:
            # keep indentation
            indent = line[:len(line) - len(line.lstrip())]
            new_lines.append(indent + '↗')
            continue
    new_lines.append(line)
cur_lines = new_lines

# Fix the comment banners using head
# head has: /* ── SWIPER ── */ etc.
banner_map = {
    'SWIPER': get_line_containing(head, 'SWIPER') ,
    'QA / AWS equal height columns': get_line_containing(head, 'QA / AWS equal height columns'),
    'GLIDER gap': get_line_containing(head, 'GLIDER gap'),
    'ACHIEVEMENT cards': get_line_containing(head, 'ACHIEVEMENT cards'),
}
for i, line in enumerate(cur_lines):
    for key, hl in banner_map.items():
        if key in line and '─' not in line and '/*' in line:
            if hl: cur_lines[i] = hl
    if 'QA + AWS' in line and 'side by side' in line and '—' not in line:
        hl = get_line_containing(head, 'side by side')
        if hl: cur_lines[i] = hl

open('index.html','w',encoding='utf-8',newline='\n').write('\n'.join(cur_lines))
print('ok')
