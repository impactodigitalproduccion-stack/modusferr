with open('portal.html', 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')

def extract_logic(name, count=150):
    idx = content.find(name)
    if idx == -1:
        return f"{name} not found"
    line_num = content[:idx].count('\n') + 1
    sub_lines = lines[line_num-1 : line_num + count]
    return f"=== {name} (Line {line_num}) ===\n" + '\n'.join(sub_lines)

output = []
output.append(extract_logic("function init("))
output.append(extract_logic("function cargarDatos()"))

with open('inspect_portal_init_logic.txt', 'w', encoding='utf-8') as f_out:
    f_out.write('\n\n'.join(output))

print("Done. Wrote to inspect_portal_init_logic.txt")
