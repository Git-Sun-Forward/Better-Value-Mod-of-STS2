import os
import re
import json

d = r'e:\ai mod\bettervaluemod\better-value-mod\CardsExtracted\Cards'
files = sorted([f for f in os.listdir(d) if f.endswith('.cs')])

def parse_decimal(s):
    s = s.strip()
    if s.endswith('m') or s.endswith('M'):
        s = s[:-1]
    if s.endswith('d') or s.endswith('D'):
        s = s[:-1]
    try:
        return int(s)
    except:
        try:
            return float(s)
        except:
            return None

def extract_card(filepath):
    with open(filepath, 'r', encoding='utf-8') as fh:
        content = fh.read()
    fname = os.path.basename(filepath)
    card_name = fname.replace('.cs', '')
    result = {
        'name': card_name,
        'base': {'damage': 0, 'vulnerable': 0, 'block': 0, 'weak': 0, 'draw': 0, 'cost': 0},
        'upgraded': {'damage': 0, 'vulnerable': 0, 'block': 0, 'weak': 0, 'draw': 0, 'cost': 0}
    }
    m = re.search(r': base\((-?\d+)', content)
    if m:
        result['base']['cost'] = int(m.group(1))
    result['upgraded']['cost'] = result['base']['cost']

    repeat_base = 1
    m = re.search(r'new RepeatVar\((\d+)\)', content)
    if m:
        repeat_base = int(m.group(1))

    m = re.search(r'new DamageVar\(([\d.]+m?)', content)
    if m:
        result['base']['damage'] = parse_decimal(m.group(1)) or 0
    result['base']['damage'] *= repeat_base
    result['upgraded']['damage'] = result['base']['damage']

    m = re.search(r'new OstyDamageVar\(([\d.]+m?)', content)
    if m:
        osty_dmg = parse_decimal(m.group(1)) or 0
        result['base']['damage'] += osty_dmg * repeat_base
        result['upgraded']['damage'] = result['base']['damage']

    m = re.search(r'new ExtraDamageVar\(([\d.]+m?)', content)
    if m:
        extra_dmg = parse_decimal(m.group(1)) or 0
        result['base']['damage'] += extra_dmg * repeat_base
        result['upgraded']['damage'] = result['base']['damage']

    m = re.search(r'new BlockVar\(([\d.]+m?)', content)
    if m:
        result['base']['block'] = parse_decimal(m.group(1)) or 0
    result['upgraded']['block'] = result['base']['block']

    m = re.search(r'new CardsVar\((\d+)\)', content)
    if m:
        result['base']['draw'] = int(m.group(1))
    result['upgraded']['draw'] = result['base']['draw']

    m = re.search(r'new PowerVar<VulnerablePower>\(([\d.]+m?)\)', content)
    if m:
        result['base']['vulnerable'] = parse_decimal(m.group(1)) or 0
        result['upgraded']['vulnerable'] = result['base']['vulnerable']

    m = re.search(r'new PowerVar<WeakPower>\(([\d.]+m?)\)', content)
    if m:
        result['base']['weak'] = parse_decimal(m.group(1)) or 0
        result['upgraded']['weak'] = result['base']['weak']

    if result['base']['vulnerable'] == 0 and 'Apply<VulnerablePower>' in content:
        m = re.search(r'new DynamicVar\("Power",\s*([\d.]+m?)\)', content)
        if m:
            result['base']['vulnerable'] = parse_decimal(m.group(1)) or 0
            result['upgraded']['vulnerable'] = result['base']['vulnerable']

    if result['base']['weak'] == 0 and 'Apply<WeakPower>' in content:
        m = re.search(r'new DynamicVar\("Power",\s*([\d.]+m?)\)', content)
        if m:
            result['base']['weak'] = parse_decimal(m.group(1)) or 0
            result['upgraded']['weak'] = result['base']['weak']

    if repeat_base > 1 and result['base']['vulnerable'] > 0:
        if re.search(r'for.*Repeat\.IntValue.*\n.*Apply<VulnerablePower>', content, re.DOTALL):
            result['base']['vulnerable'] *= repeat_base
    if repeat_base > 1 and result['base']['weak'] > 0:
        if re.search(r'for.*Repeat\.IntValue.*\n.*Apply<WeakPower>', content, re.DOTALL):
            result['base']['weak'] *= repeat_base
    result['upgraded']['vulnerable'] = result['base']['vulnerable']
    result['upgraded']['weak'] = result['base']['weak']

    repeat_upgraded = repeat_base
    if 'OnUpgrade' in content:
        m = re.search(r'DynamicVars\.Damage\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['damage'] += inc * repeat_upgraded
        m = re.search(r'DynamicVars\.OstyDamage\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['damage'] += inc * repeat_upgraded
        m = re.search(r'DynamicVars\.ExtraDamage\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['damage'] += inc * repeat_upgraded
        m = re.search(r'DynamicVars\.Block\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['block'] += inc
        m = re.search(r'DynamicVars\.Cards\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['draw'] += inc
        m = re.search(r'DynamicVars\.Vulnerable\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['vulnerable'] += inc
        m = re.search(r'DynamicVars\.Weak\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            result['upgraded']['weak'] += inc
        m = re.search(r'DynamicVars\["Power"\]\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            if result['base']['vulnerable'] > 0:
                result['upgraded']['vulnerable'] += inc
            if result['base']['weak'] > 0:
                result['upgraded']['weak'] += inc
        m = re.search(r'DynamicVars\.Repeat\.UpgradeValueBy\(([\d.]+m?)\)', content)
        if m:
            inc = parse_decimal(m.group(1)) or 0
            repeat_upgraded = repeat_base + inc
            base_dmg_per_hit = result['base']['damage'] // repeat_base if repeat_base > 0 else 0
            dmg_upgrade_match = re.search(r'DynamicVars\.Damage\.UpgradeValueBy\(([\d.]+m?)\)', content)
            dmg_upgrade = parse_decimal(dmg_upgrade_match.group(1)) if dmg_upgrade_match else 0
            result['upgraded']['damage'] = (base_dmg_per_hit + dmg_upgrade) * repeat_upgraded
        m = re.search(r'EnergyCost\.UpgradeBy\((-?\d+)\)', content)
        if m:
            cost_delta = int(m.group(1))
            result['upgraded']['cost'] = max(0, result['base']['cost'] + cost_delta)
    return result

all_cards = []
for f in files:
    filepath = os.path.join(d, f)
    try:
        card_data = extract_card(filepath)
        all_cards.append(card_data)
    except Exception as e:
        print(f'Error processing {f}: {e}')

output_path = r'e:\ai mod\bettervaluemod\better-value-mod\cards_data.json'
with open(output_path, 'w', encoding='utf-8') as fh:
    json.dump(all_cards, fh, ensure_ascii=False, indent=2)

print(f'Processed {len(all_cards)} cards')
print(f'Written to {output_path}')
has_damage = sum(1 for c in all_cards if c['base']['damage'] > 0)
has_block = sum(1 for c in all_cards if c['base']['block'] > 0)
has_vuln = sum(1 for c in all_cards if c['base']['vulnerable'] > 0)
has_weak = sum(1 for c in all_cards if c['base']['weak'] > 0)
has_draw = sum(1 for c in all_cards if c['base']['draw'] > 0)
print(f'Cards with damage: {has_damage}')
print(f'Cards with block: {has_block}')
print(f'Cards with vulnerable: {has_vuln}')
print(f'Cards with weak: {has_weak}')
print(f'Cards with draw: {has_draw}')
print()
for name in ['Bash', 'DefendIronclad', 'Acrobatics', 'LegSweep', 'Exterminate', 'Expose']:
    card = next((c for c in all_cards if c['name'] == name), None)
    if card:
        print(f'  {json.dumps(card, ensure_ascii=False)}')