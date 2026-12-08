import subprocess, re
head = subprocess.check_output(['git','show','HEAD:index.html'], text=False).decode('utf-8')
cur = open('index.html','rb').read().decode('utf-8', errors='replace')
cur_lines = cur.split('\n')
head_lines = head.split('\n')
def get_line_containing(s, needle, which=0):
    found=[]
    for line in s.split('\n'):
        if needle in line:
            found.append(line)
    return found[which] if len(found)>which else None

# fix specific corrupted lines
for i,line in enumerate(cur_lines):
    if 'glider-prev' in line and '<button' in line:
        cur_lines[i] = '        <button class="glider-prev">\u00AB</button>' # «
    elif 'glider-next' in line and '<button' in line:
        cur_lines[i] = '        <button class="glider-next">\u00BB</button>' # »
    elif 'View on Credly' in line and '↗' not in line:
        cur_lines[i] = re.sub(r'View on Credly\s*.*?(</a>)', 'View on Credly \u2197\\1', line)
    elif 'Live Site' in line and '↗' not in line:
        cur_lines[i] = re.sub(r'Live Site\s*.*?(</a>)', 'Live Site \u2197\\1', line)
    elif 'Pokhara University' in line:
        cur_lines[i] = '                <p class="text-sm text-gray-500 mb-4">Pokhara University &middot; 2022 - Present</p>'
    elif '2026 Astha Thapa' in line and '©' not in line:
        cur_lines[i] = '    <p class="text-center">&copy; 2026 Astha Thapa</p>'

# standalone arrow garbled
for i,line in enumerate(cur_lines):
    s=line.strip()
    # lines that are just garbled chars (no alnum) inside card links
    if s and not any(c.isalnum() for c in s) and '<' not in s and len(s) < 10:
        # likely a broken arrow
        indent = line[:len(line)-len(line.lstrip())]
        # check if it's near an anchor
        context = '\n'.join(cur_lines[max(0,i-3):i+1])
        if 'href=' in context or 'hover:opacity-50' in context:
            cur_lines[i] = indent + '&nearr;'

open('index.html','w',encoding='utf-8',newline='\n').write('\n'.join(cur_lines))
print('ok')
