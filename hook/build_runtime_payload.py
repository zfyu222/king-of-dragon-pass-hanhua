"""Build only the deployed native-hook dictionary and whitelisted HTML pages.

Requires the approved export; checks HTML against the extraction before replacing.
Never edits the game, old releases, scenes.dat, UI, or group archives.
"""
import argparse
import csv
import hashlib
import html
import json
import re
import itertools
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r'(<(title|h[1-6]|p|li|td|th)\b[^>]*>)([\s\S]*?)(</\2>)', re.I)
IMG_RE = re.compile(r'<img\b[^>]*>', re.I)
LINK_RE = re.compile(r'(<a\b[^>]*>)([\s\S]*?)(</a>)', re.I)
HREF_RE = re.compile(r'\bhref\s*=\s*"([^"]*)"', re.I)

# Exact Chinese anchor text for inline <a href="..."> spans where original English
# link text appears inside a translated paragraph. Verified against all 226 HTMLs.
INLINE_LINK_ANCHORS = {
    "Reorganize button’s functions": ["重组按钮的功能"],
    "battle tactics notes": ["战斗战术说明"],
    "moondesignpublications.com": ["moondesignpublications.com"],
    "a mailing list": ["邮件列表"],
    "a Facebook page": ["Facebook页面"],
    "www.pensee.com/dunham/glorantha.html": ["www.pensee.com/dunham/glorantha.html"],
    "Manual": ["手册"],
    "myths’ relation to heroquesting": ["神话与英雄探索的关系"],
    "clan leaders' skills": ["氏族领袖的技能"],
    "tribe": ["部族中的氏族"],
    "forming a tribe": ["组建部族"],
    "winning the game": ["赢得游戏"],
    "Clan screen": ["氏族界面"],
    "Questionnaire": ["问卷"],
    "main god": ["主神"],
    "potential to be king": ["成为国王的潜力"],
    "www.a-sharp.com/kodp/": ["www.a-sharp.com/kodp/"],
    "support@herocraft.com": ["support@herocraft.com"],
    "Emissary": ["使者"],
    "Great Darkness": ["大黑暗"],
    "Death": ["死亡"],
    "life was good": ["日子本来很好"],
    "Chaos": ["混沌"],
    "another story": ["另一个故事"],
    "rune": ["符文"],
    "Lightbringers Quest": ["光明使者探索"],
    "Storm Age": ["风暴时代"],
    "destroyed everything": ["摧毁了一切"],
    "Sword": ["名为“死亡”的剑"],
    "Pharaoh": ["法老"],
    "Dragonkill": ["屠龙事件"],
    "Empire of Wyrm's Friends": ["龙友帝国"],
    "Empire of Wyrm’s Friends": ["龙友帝国"],
    "sword called Death": ["名为“死亡”的剑"],
    "most dangerous journey ever": ["有生以来最危险的旅程"],
}

# Structured icon-list and inline-icon HTML blocks where original markup interleaves
# <img> tags and <br> line breaks inside a single translated paragraph.
STRUCTURED_ICON_BLOCKS = {
    ('KoDp/Text/Runes.html', 'p=7'): (
        '格洛兰萨由5种元素构成。<br>\n'
        '<img src="Air.png" width="16" height="15"> 气<br>\n'
        '<img src="Darkness.png" width="16" height="15"> 黑暗<br>\n'
        '<img src="Earth.png" width="16" height="15"> 土<br>\n'
        '<img src="Fire.png" width="16" height="15"> 火<br>\n'
        '<img src="Water.png" width="16" height="15"> 水'
    ),
    ('KoDp/Text/Runes.html', 'p=10'): (
        '一位神通常被描述为属于某种力量或元素；形态决定这股力量如何显现。<br>\n'
        '<img src="Beast.png" width="16" height="15"> 兽<br>\n'
        '<img src="Chaos.png" width="16" height="15"> 混沌<br>\n'
        '<img src="Dragonewt.png" width="16" height="15"> 龙人<br>\n'
        '<img src="Man.png" width="16" height="15"> 人<br>\n'
        '<img src="Plant.png" width="16" height="15"> 植物<br>\n'
        '<img src="Spirit.png" width="16" height="15"> 灵<br>'
    ),
    ('KoDp/Text/Runes.html', 'p=13'): (
        '<img src="Issaries.png" width="16" height="15"> 沟通<br>\n'
        '<img src="Law.png" width="16" height="15"> 法'
    ),
    ('KoDp/Text/Runes.html', 'p=15'): (
        '条件显示一位神体现了元素、形态或力量的哪个方面。<br>\n'
        '<img src="Infinity.png" width="16" height="15"> 无限<br>\n'
        '<img src="Magic.png" width="16" height="15"> 魔法<br>\n'
        '<img src="Mastery.png" width="16" height="15"> 掌控<br>\n'
        '<img src="Moon.png" width="16" height="15"> 月亮'
    ),
    ('KoDp/Text/Runes.html', 'p=20'): (
        '<img src="Death.png" width="16" height="15"> 死亡<br>\n'
        '<img src="Disorder.png" width="16" height="15"> 失序<br>\n'
        '<img src="Fate.png" width="16" height="15"> 命运<br>\n'
        '<img src="Illusion.png" width="16" height="15"> 幻象<br>\n'
        '<img src="Motion.png" width="16" height="15"> 运动'
    ),
    ('KoDp/Text/Runes.html', 'p=21'): (
        '<img src="Fertility.png" width="16" height="15"> 丰饶<br>\n'
        '<img src="Harmony.png" width="16" height="15"> 和谐<br>\n'
        '<img src="Luck.png" width="16" height="15"> 幸运<br>\n'
        '<img src="Truth.png" width="16" height="15"> 真理<br>\n'
        '<img src="Stasis.png" width="16" height="15"> 静止'
    ),
    ('KoDp/Manual/Magic.html', 'p=4'): (
        '神祇列表用这些图标表示当前神殿规模：<br>\n'
        '空白——未建神殿<br>\n'
        '<img src="ShrineIcon.png" width="10" height="12"> ——神龛<br>\n'
        '<img src="TempleIcon.png" width="19" height="13"> ——神殿<br>\n'
        '<img src="GreatTempleIcon.png" width="19" height="13"> ——大神殿<br>\n'
        '<img src="SacrificeIcon.png" width="13" height="12"> ——火焰表示你在过去一年内献祭过。\n'
    ),
    ('KoDp/Manual/Magic~ipad.html', 'p=4'): (
        '神祇列表用这些图标表示当前神殿规模：<br>\n'
        '空白——未建神殿<br>\n'
        '<img src="ShrineIcon.png" width="10" height="12"> ——神龛<br>\n'
        '<img src="TempleIcon.png" width="19" height="13"> ——神殿<br>\n'
        '<img src="GreatTempleIcon.png" width="19" height="13"> ——大神殿<br>\n'
        '<img src="SacrificeIcon.png" width="13" height="12"> ——火焰表示你在过去一年内献祭过。\n'
    ),
}

INLINE_IMAGE_INSERTS = {
    'Advisor.png': '人脸',
    'MenuButton.png': '“菜单”按钮',
    'Btn_SceneInfo.png': '在游戏发起的冒险中，',
    'ToggleMap.png': '点击小图标',
    'ChiefTorc.png': '领导力颈环',
    'KingRune.png': '统御符文王冠',
}


def render_html_inner(relative, locator, original_inner, translated_text):
    key = (relative.as_posix(), locator)
    if key in STRUCTURED_ICON_BLOCKS:
        return STRUCTURED_ICON_BLOCKS[key]

    escaped = html.escape(translated_text, quote=True)
    stripped = original_inner.strip()

    # Case 1: entire inner block is a single <a ...>...</a> (e.g. Manual/toc.html, Info.html).
    whole_link = re.fullmatch(r'(<a\b[^>]*>)([\s\S]*?)(</a>)', stripped, re.I)
    if whole_link and stripped.lower().count('<a') == 1:
        link_open, link_inner, link_close = whole_link.groups()
        lead_img = re.match(r'^(\s*<img\b[^>]*>(?:\s*<br\s*/?>)*\s*)', link_inner, re.I)
        trail_img = re.search(r'(\s*<img\b[^>]*>\s*)$', link_inner, re.I)
        prefix = lead_img.group(1) if lead_img else ''
        suffix = trail_img.group(1) if trail_img and (not lead_img or trail_img.start() >= lead_img.end()) else ''
        return f'{link_open}{prefix}{escaped}{suffix}{link_close}'

    # Preserve leading/trailing <img> tags (and optional <br> right after a leading image)
    # plus any unclosed trailing spacer <p class="p2">... carried inside original_inner.
    lead_match = re.match(r'^(\s*<img\b[^>]*>(?:\s*<br\s*/?>)?\s*)', original_inner, re.I)
    lead_markup = lead_match.group(1) if lead_match else ''
    rem = original_inner[lead_match.end():] if lead_match else original_inner

    spacer_match = re.search(r'(\n<p\b[^>]*>(?:\s|<br\s*/?>)*)$', rem, re.I)
    trailing_spacer = spacer_match.group(1) if spacer_match else ''
    if spacer_match:
        rem = rem[:spacer_match.start()]

    trail_match = re.search(r'(<img\b[^>]*>\s*)$', rem, re.I)
    trail_markup = trail_match.group(1) if trail_match else ''
    if trail_match:
        rem = rem[:trail_match.start()]

    body = escaped
    # Preserve any remaining inline <img> tags inside the paragraph text.
    for img_tag in IMG_RE.findall(rem):
        src_match = re.search(r'\bsrc\s*=\s*"([^"]+)"', img_tag, re.I)
        if not src_match or src_match.group(1) not in INLINE_IMAGE_INSERTS:
            raise ValueError(f'Unhandled inline <img> in {key}: {img_tag}')
        anchor = html.escape(INLINE_IMAGE_INSERTS[src_match.group(1)], quote=True)
        pos = body.find(anchor)
        if pos == -1:
            raise ValueError(f'Missing inline <img> anchor {anchor!r} in {key}')
        insert_at = pos + len(anchor)
        body = body[:insert_at] + img_tag + body[insert_at:]

    # Preserve all inline <a href="...">...</a> links in original order.
    search_from = 0
    for link_open, link_inner, link_close in LINK_RE.findall(rem):
        norm_english = normalize(link_inner)
        candidates = INLINE_LINK_ANCHORS.get(norm_english)
        if not candidates:
            raise ValueError(f'Unhandled inline <a> in {key}: {norm_english!r}')
        matched = None
        for cand in candidates:
            cand_esc = html.escape(cand, quote=True)
            idx = body.find(cand_esc, search_from)
            if idx == -1:
                idx = body.find(cand_esc)
            if idx != -1:
                matched = (idx, cand_esc)
                break
        if matched is None:
            raise ValueError(f'Missing inline <a> anchor {candidates!r} for {norm_english!r} in {key}')
        idx, cand_esc = matched
        replacement = f'{link_open}{cand_esc}{link_close}'
        body = body[:idx] + replacement + body[idx + len(cand_esc):]
        search_from = idx + len(replacement)

    return f'{lead_markup}{body}{trail_markup}{trailing_spacer}'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    if any(len(r) != 1 for r in rows):
        raise ValueError('CSV must be single-column')
    return [r[0] for r in rows]


def unescape(text):
    return re.sub(r'\\(x[0-9a-fA-F]{2}|[\\nrt])',
                  lambda m: chr(int(m[1][1:], 16)) if m[1].startswith('x') else
                  {'\\': '\\', 'n': '\n', 'r': '\r', 't': '\t'}[m[1]], text)


def normalize(text):
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.I)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    return re.sub(r'\s{2,}', ' ', ' '.join(x.strip() for x in text.splitlines() if x.strip())).strip()


def expanded_pairs(source, target):
    def branches(raw):
        found=[];cursor=0
        while cursor<len(raw):
            if raw[cursor]==1:
                if cursor+3>len(raw):return []
                cursor+=3;continue
            if raw[cursor]!=2:cursor+=1;continue
            start=cursor
            if cursor+1>=len(raw):return []
            count=raw[cursor+1];cursor+=2;part=cursor;options=[]
            while cursor<len(raw):
                if raw[cursor]==1:
                    if cursor+3>len(raw):return []
                    cursor+=3;continue
                if raw[cursor] in (2,47):
                    options.append(raw[part:cursor]);part=cursor+1
                    if raw[cursor]==2:break
                cursor+=1
            if cursor>=len(raw) or count!=len(options):return []
            found.append((start,cursor+1,options));cursor+=1
        return found
    a,b=branches(source),branches(target)
    if not a or len(a) != len(b): return []
    source_counts = [len(block[2]) for block in a]
    target_counts = [len(block[2]) for block in b]
    target_order = list(range(len(b)))
    if source_counts != target_counts:
        # A reordered block can be paired only when its branch count identifies it uniquely.
        if len(set(source_counts)) != len(a) or sorted(source_counts) != sorted(target_counts):
            return []
        target_order = [source_counts.index(count) for count in target_counts]
    total = 1
    for count in source_counts: total *= count
    if total > 64: return []
    result = []
    for selections in itertools.product(*(range(count) for count in source_counts)):
        values = []
        target_selections = [selections[index] for index in target_order]
        for text, matches, indices in ((source, a, selections), (target, b, target_selections)):
            value, start = b'', 0
            for (begin, end, options), index in zip(matches, indices):
                value += text[start:begin] + options[index]
                start = end
            values.append(value + text[start:])
        result.append(tuple(values))
    return result


def unescape_bytes(text):
    return re.sub(rb'\\(x[0-9a-fA-F]{2}|[\\nrt])',
                  lambda m: bytes([int(m[1][1:],16)]) if m[1].startswith(b'x') else
                  {b'\\':b'\\',b'n':b'\n',b'r':b'\r',b't':b'\t'}[m[1]],text.encode('utf-8'))


def escape_bytes(raw):
    # Keep opaque command operands as bytes; Latin-1->UTF-8 conversion corrupts
    # C3/BA/C6 and NUL operands in random-branch-derived runtime templates.
    result=[];start=pos=0
    while pos<len(raw):
        if raw[pos]==1:
            if pos+2>=len(raw):raise ValueError('Truncated Opal command')
            result.append(escape(raw[start:pos].decode('utf-8')))
            result.append(''.join('\\x%02X'%b for b in raw[pos:pos+3]))
            pos+=3;start=pos
        else:pos+=1
    result.append(escape(raw[start:].decode('utf-8')))
    return ''.join(result)


def escape(text):
    text = text.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', lambda m: '\\x%02X' % ord(m[0]), text)


def load_supplement(supplement):
    supplement=Path(supplement).resolve()
    report_path=supplement/'TranslateFiles/reports/final_validation.json'
    extra=json.loads(report_path.read_text(encoding='utf-8'))
    extra_target=Path(extra['path']).resolve()
    if extra_target.parent!=supplement or not extra_target.name.endswith('_translated.csv'):
        raise ValueError('Supplement export outside its project')
    extra_source=extra_target.with_name(extra_target.name.replace('_translated.csv','.csv'))
    if (extra['status']!='passed' or extra['source_sha256']!=digest(extra_source)
            or extra['translation_sha256']!=digest(extra_target)):
        raise ValueError('Supplemental formal export hashes do not match')
    a,b=read_csv(extra_source),read_csv(extra_target)
    if len(a)!=len(b) or len(a)!=extra['records']:raise ValueError('Supplement alignment mismatch')
    mapping_path=extra_source.with_suffix('.mapping.json')
    mapping=json.loads(mapping_path.read_text(encoding='utf-8'))
    occurrence_mode='source_csv_sha256' not in mapping
    if mapping.get('source_csv_sha256',mapping.get('source_sha256'))!=digest(extra_source) or len(mapping['records'])!=len(a):
        raise ValueError('Supplement resource mapping mismatch')
    binding_report=None
    if occurrence_mode:
        binding_report=json.loads((supplement/'resource_bindings.json').read_text(encoding='utf-8'))
        if len(binding_report['records'])!=len(a):raise ValueError('Missing occurrence bindings')
    resource_cache={}
    for ordinal,(source_row,record) in enumerate(zip(a,mapping['records']),1):
        if record['ordinal']!=ordinal or record['source_sha256']!=hashlib.sha256(source_row.encode()).hexdigest():
            raise ValueError('Supplement source identity mismatch')
        if occurrence_mode:
            bound=binding_report['records'][ordinal-1]
            expected=f"{binding_report['resource']}#scene={bound['scene']};offset={bound['offset']:X};bytes={bound['bytes']}"
            if record['resource']!=expected or bound['source']!=source_row:
                raise ValueError('Occurrence locator/source mismatch')
            bindings=[dict(bound,resource=binding_report['resource'])]
            expected_resource_hash=binding_report['resource_sha256']
        else:
            bindings=record['bindings'];expected_resource_hash=mapping['resource_sha256']
        for binding in bindings:
            relative=Path(binding['resource'])
            if relative.is_absolute() or '..' in relative.parts:raise ValueError('Resource outside game')
            if relative not in resource_cache:
                raw=(ROOT/'Game'/relative).read_bytes();resource_cache[relative]=(raw,hashlib.sha256(raw).hexdigest())
            raw,rawhash=resource_cache[relative];offset,length=binding['offset'],binding['bytes']
            if (rawhash!=expected_resource_hash or offset<0 or length<1 or offset+2+length>len(raw)
                or int.from_bytes(raw[offset:offset+2],'little')!=length
                or hashlib.sha256(raw[offset+2:offset+2+length]).hexdigest()!=binding['source_bytes_sha256']):
                raise ValueError('Supplement source resource changed')
            if occurrence_mode and unescape_bytes(source_row)!=raw[offset+2:offset+2+length]:
                raise ValueError('Occurrence does not round-trip to original bytes')
    if any('\t' in s or '\n' in s or '\r' in s for s in a+b):raise ValueError('Unescaped supplemental TSV delimiter')
    return list(zip(a,b)),dict(project=str(supplement),records=len(a),validation_sha256=digest(report_path),mapping_sha256=digest(mapping_path))


def build(destination, supplement=None):
    source = ROOT / 'king-of-dragon-pass_text.csv'
    translated = ROOT / 'king-of-dragon-pass_text_translated.csv'
    validation = json.loads((ROOT / 'TranslateFiles/reports/final_validation.json').read_text(encoding='utf-8'))
    if (validation['status'] != 'passed' or validation['source_sha256'] != digest(source)
            or validation['translation_sha256'] != digest(translated)):
        raise ValueError('Approved export hashes do not match')
    originals, translations = read_csv(source), read_csv(translated)
    if len(originals) != len(translations) or len(originals) != validation['records']:
        raise ValueError('CSV alignment mismatch')
    if any('\t' in s or '\n' in s or '\r' in s for s in originals + translations):
        raise ValueError('Unescaped TSV delimiter in corpus')
    by_file = {}
    with (ROOT / 'king-of-dragon-pass_text_catalog.tsv').open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['kind'] == 'HTML text':
                relative = Path(r['source'])
                if relative.is_absolute() or '..' in relative.parts or relative.parts[:2] not in (('KoDp', 'Text'), ('KoDp', 'Manual')):
                    raise ValueError('HTML outside whitelist: ' + str(relative))
                by_file.setdefault(relative, {})[r['locator']] = int(r['corpus_index'])
    pages, replaced = [], 0
    for relative, mapping in by_file.items():
        candidates = [ROOT / 'release/KoDPCNHook/backup/html_original' / relative,
                      ROOT / 'Game' / relative]
        for path in candidates:
            if not path.is_file():
                continue
            text = path.read_text(encoding='utf-8-sig')
            seen = set()
            def replace(m):
                locator = f'{m[2].lower()}={replace.ordinal}'
                replace.ordinal += 1
                if locator not in mapping:
                    return m[0]
                index = mapping[locator]
                if normalize(m[3]) != unescape(originals[index]):
                    raise ValueError(f'Original HTML mismatch: {relative}:{locator}')
                seen.add(locator)
                return m[1] + render_html_inner(relative, locator, m[3], unescape(translations[index])) + m[4]
            replace.ordinal = 1
            try:
                rebuilt = TAG.sub(replace, text)
                if seen != set(mapping):
                    raise ValueError('HTML catalog locators missing')
                orig_imgs = IMG_RE.findall(text)
                new_imgs = IMG_RE.findall(rebuilt)
                if orig_imgs != new_imgs:
                    raise ValueError(f'HTML <img> mismatch in {relative}: orig={len(orig_imgs)} new={len(new_imgs)}')
                orig_hrefs = [HREF_RE.search(m.group(1)).group(1) for m in LINK_RE.finditer(text) if HREF_RE.search(m.group(1))]
                new_hrefs = [HREF_RE.search(m.group(1)).group(1) for m in LINK_RE.finditer(rebuilt) if HREF_RE.search(m.group(1))]
                if orig_hrefs != new_hrefs:
                    raise ValueError(f'HTML <a> href mismatch in {relative}: orig={orig_hrefs} new={new_hrefs}')
            except ValueError:
                continue
            pages.append((relative, rebuilt, len(seen), str(path), digest(path)))
            replaced += len(seen)
            break
        else:
            raise ValueError('No verified original HTML: ' + str(relative))
    pairs = list(zip(originals, translations))
    supplemental_report = []
    supplements = supplement if isinstance(supplement,list) else ([supplement] if supplement else [])
    for extra_project in supplements:
        extra_pairs,extra_report=load_supplement(extra_project)
        pairs.extend(extra_pairs);supplemental_report.append(extra_report)
    # The display hook has no scene/field identity. Never silently choose one
    # translation when resource occurrences of a source disagree. Keep every
    # occurrence in the report, and omit that key from the global dictionary.
    groups={}
    for index,(s,t) in enumerate(pairs):
        groups.setdefault(unescape_bytes(s),[]).append((index,s,t))
    conflicts=[];safe=[];excluded_raw=set()
    for raw,occurrences in groups.items():
        targets={unescape_bytes(t) for _,_,t in occurrences}
        if len(targets)>1:
            excluded_raw.add(raw)
            conflicts.append(dict(source=occurrences[0][1],occurrences=[dict(input_index=i,translation=t) for i,_,t in occurrences],policy='excluded: display hook has no resource identity'))
        else:safe.append((occurrences[0][1],occurrences[0][2]))
    pairs=safe
    approved_raw={unescape_bytes(s):unescape_bytes(t) for s,t in pairs}
    derived = {}
    ambiguous = set()
    for s, t in pairs:
        for es, et in expanded_pairs(unescape_bytes(s), unescape_bytes(t)):
            if es in excluded_raw:continue
            if es in approved_raw:
                if approved_raw[es]!=et:ambiguous.add(escape_bytes(es))
                continue
            key, value = escape_bytes(es), escape_bytes(et)
            if key in ambiguous: continue
            if key in derived and derived[key] != value:
                derived.pop(key); ambiguous.add(key); continue
            derived[key] = value
    # The displayed clan-history field omits its leading selection marker.
    for s, t in pairs:
        if s.startswith('?To prepare for the marriage of Ernalda and Orlanth,') and t.startswith('?'):
            derived[s[1:]] = t[1:]
    destination.mkdir(parents=True, exist_ok=False)
    (destination/'DICTIONARY_CONFLICTS.json').write_text(json.dumps(conflicts,ensure_ascii=False,indent=2),encoding='utf-8')
    dictionary = destination / 'translations.tsv'
    dictionary.write_text(''.join(s + '\t' + t + '\n' for s, t in pairs + list(derived.items())), encoding='utf-8', newline='')
    files = [{'path': dictionary.name, 'sha256': digest(dictionary), 'role': 'runtime_dictionary'}]
    for relative, text, count, origin, origin_hash in pages:
        output = destination / 'overlay' / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding='utf-8', newline='')
        files.append({'path': output.relative_to(destination).as_posix(), 'sha256': digest(output),
                      'role': 'html', 'records': count, 'verified_original': origin, 'original_sha256': origin_hash})
    report = {'status': 'built_pending_runtime', 'translation_sha256': digest(translated),
              'source_sha256': digest(source), 'dictionary_records': len(pairs),
              'conflicting_source_keys_excluded': len(conflicts),
              'derived_runtime_records': len(derived), 'ambiguous_variants_excluded': len(ambiguous),
              'supplement': supplemental_report,
              'html_files': len(pages), 'html_records': replaced, 'files': files,
              'game_files_modified': False, 'image_adapter': 'pending'}
    (destination / 'BUILD_MANIFEST.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--supplement', type=Path, action='append')
    args = parser.parse_args()
    build(args.output.resolve(), args.supplement)
