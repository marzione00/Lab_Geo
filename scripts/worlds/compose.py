#!/usr/bin/env python3
"""Indagini dedicate ai mondi complementari dell'atlante.

Ogni file scripts/worlds/spec/<modulo>.py definisce MODULE (metodo, codice R, controlli, guida) e WORLDS
(scenario geologico di ciascun mondo del sistema). Il programma unisce i due livelli e scrive:

  python3 scripts/worlds/compose.py scenari   -> scripts/worlds/scenari.json (parametri dei generatori)
  python3 scripts/worlds/compose.py progetti  -> content/research-mondo-<id>.json, source.R, varianti.json
  python3 scripts/worlds/compose.py guide     -> come progetti, più le guide con i valori calcolati

Il passo guide usa scripts/worlds/valori.json (scritto da scripts/worlds/valori.R) per inserire nei testi
i valori calcolati: [[v0|Nome della metrica]] indica la configurazione iniziale, [[v1|...]] la prima variante.
Sequenza completa: scenari, genera.R, progetti, valori.R, guide.
"""
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = ROOT / 'scripts/worlds/spec'
ORDER = ['id', 'worldId', 'module', 'synthetic', 'level', 'title', 'question', 'narrative', 'prerequisites',
         'preparation', 'steps', 'limitations', 'sources', 'controls', 'code', 'formula', 'formulaExplanation',
         'reading']
FAMILY_LEVEL = {'gaia': 1, 'temperate': 1, 'ocean': 2, 'forest': 2, 'plains': 2, 'swamp': 3, 'desert': 3,
                'arctic': 3, 'rocky': 4, 'barren': 4, 'volcanic': 4, 'acid': 5, 'gas': 5}
SUPERSCRIPT = str.maketrans('-+0123456789', '⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹')


def load_specs():
    specs = []
    for path in sorted(SPEC.glob('*.py')):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        specs.append((mod.MODULE, mod.WORLDS))
    return specs


def fill(text, names):
    """Sostituisce {{nome}} con i termini dello scenario; un nome mancante è un errore."""
    def sub(m):
        key = m.group(1)
        if key not in names:
            raise KeyError('Segnaposto senza valore: ' + key)
        return str(names[key])
    return re.sub(r'\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}', sub, text)


def number(value):
    """Valore di una metrica R in notazione italiana: virgola decimale, potenze di dieci in apice."""
    def one(m):
        sign, mant, exp = m.group(1), m.group(2), m.group(4)
        out = ('−' if sign else '') + mant.replace('.', ',')
        if exp:
            out += '·10' + str(int(exp)).translate(SUPERSCRIPT)
        return out
    return re.sub(r'(?<![\w.])(-)?(\d+(?:\.\d+)?)(e([+-]?\d+))?', one, value.strip())


def values_fill(text, wid, values):
    def sub(m):
        tag, name = m.group(1), m.group(2)
        try:
            return number(values[wid][tag][name])
        except KeyError as exc:
            raise KeyError('Valore assente per ' + wid + ': ' + tag + '|' + name) from exc
    return re.sub(r'\[\[(v\d+)\|(.+?)\]\](?!\])', sub, text)


def deep(obj, fn):
    if isinstance(obj, str):
        return fn(obj)
    if isinstance(obj, list):
        return [deep(x, fn) for x in obj]
    if isinstance(obj, dict):
        return {k: deep(v, fn) for k, v in obj.items()}
    return obj


def merged(module, wid, world):
    names = dict(module.get('names', {}))
    names.update(world.get('names', {}))
    names['mondo'] = world['planet']
    f = lambda s: fill(s, names)
    controls = deep(world.get('controls', module['controls']), f)
    for c in controls:
        c.update(world.get('control_values', {}).get(c['key'], {}))
    controls.append({'key': 'seed', 'type': 'number', 'label': 'Seme riproducibile',
                     'help': module.get('seed_help', 'Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.'),
                     'value': 2026, 'min': 1, 'max': 9999, 'step': 1})
    project = {
        'id': 'mondo-' + wid,
        'worldId': wid,
        'module': module['id'],
        'synthetic': True,
        'level': FAMILY_LEVEL[world['family']],
        'title': world['title'],
        'question': world['question'],
        'narrative': world['narrative'],
        'prerequisites': world.get('prerequisites', module['prerequisites']),
        'preparation': world.get('preparation', module['preparation']),
        'steps': world['steps'],
        'limitations': world.get('limitations', []) + deep(module.get('limitations', []), f),
        'sources': world['sources'] + module['sources'],
        'controls': controls,
        'code': f(module['code']).rstrip('\n') + '\n',
        'formula': world.get('formula', module['formula']),
        'formulaExplanation': f(world.get('formulaExplanation', module['formulaExplanation'])),
        'reading': f(module['reading']) + (' ' + world['reading'] if world.get('reading') else ''),
    }
    guide = deep(module['guide'], f)
    guide['interpretation'] = world['interpretation'] + deep(module['guide'].get('interpretation', []), f)
    for k in ('alternatives', 'pitfalls'):
        guide[k] = deep(module['guide'].get(k, []), f) + world.get(k, [])
    if 'observe' in world:
        for i, text in world['observe'].items():
            guide['stages'][int(i)]['observe'] = text
    blocks = re.split(r'\n\s*\n', project['code'].strip())
    assigned = [b for s in guide['stages'] for b in s['blocks']]
    if assigned != list(range(len(blocks))):
        raise ValueError(wid + ': i passaggi della guida coprono i blocchi ' + str(assigned) + ' su ' + str(len(blocks)))
    variants = module.get('variants', []) + world.get('variants', [])
    return project, guide, variants


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def compact_numbers(text):
    return re.sub(r'\[\s*(\d+(?:,\s*\d+)*)\s*\]', lambda m: '[' + ', '.join(re.findall(r'\d+', m.group(1))) + ']', text)


def main(step):
    specs = load_specs()
    if step == 'scenari':
        out = {}
        for module, worlds in specs:
            for wid, w in worlds.items():
                out[wid] = {'module': module['id'], 'family': w['family'], 'planet': w['planet'],
                            'seed': w['seed'], 'gen': w['gen'], 'columns': w['columns'],
                            'dataset': w['dataset'], 'processing': w['processing'], 'limits': w['limits']}
        write_json(ROOT / 'scripts/worlds/scenari.json', out)
        print(len(out), 'scenari')
        return
    values_path = ROOT / 'scripts/worlds/valori.json'
    values = json.loads(values_path.read_text()) if step == 'guide' else None
    guides_path = ROOT / 'content/solution-guides-research.json'
    guides = json.loads(guides_path.read_text())
    variants_out = {}
    n = 0
    for module, worlds in specs:
        for wid, w in worlds.items():
            project, guide, variants = merged(module, wid, w)
            variants_out[wid] = [{c['key']: c['value'] for c in project['controls']}] + [
                {**{c['key']: c['value'] for c in project['controls']}, **v} for v in variants]
            if values is not None and wid in values:
                fn = lambda s, wid=wid: values_fill(s, wid, values)
                guide = deep(guide, fn)
                for k in ('narrative', 'steps', 'limitations', 'question', 'formulaExplanation'):
                    project[k] = deep(project[k], fn)
                guides[project['id']] = guide
            ordered = {k: project[k] for k in ORDER if k in project}
            write_json(ROOT / 'content' / ('research-' + project['id'] + '.json'), ordered)
            d = ROOT / 'assets/research' / project['id']
            d.mkdir(parents=True, exist_ok=True)
            (d / 'source.R').write_text(project['code'])
            n += 1
    write_json(ROOT / 'scripts/worlds/varianti.json', variants_out)
    produced = {'mondo-' + w for w in variants_out}
    for f in (ROOT / 'content').glob('research-mondo-*.json'):
        if f.stem[len('research-'):] not in produced:
            f.unlink()
    for k in [k for k in guides if k.startswith('mondo-') and k not in produced]:
        del guides[k]
    if values is not None:
        guides_path.write_text(compact_numbers(json.dumps(guides, ensure_ascii=False, indent=2)) + '\n')
    print(n, 'progetti', '(guide aggiornate)' if values is not None else '(guide non aggiornate)')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'guide')
