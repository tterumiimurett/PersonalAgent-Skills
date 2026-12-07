#!/usr/bin/env python3
"""Shared Class A semantic-component renderer for translated arXiv/PDF papers.

This module normalizes LaTeXML semantic structures after translated text has been
integrated. It deliberately does not perform translation and does not apply to
Class B native/authored interactive HTML.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, NavigableString, Tag


_TEX_STYLE_RE = re.compile(r'\\(?:textsc|textit|textbf|emph)\{([^{}]*)\}')
_TEX_URL_RE = re.compile(r'\\url\{([^{}]*)\}')
_TEX_COMMAND_RE = re.compile(r'\\[A-Za-z]+\s*')
_TEX_ACUTE_RE = re.compile(r"\\'([aeiouAEIOU])")
_TEX_UMLAUT_RE = re.compile(r'\\"([aeiouAEIOU])')
_TEX_ACUTE_CHARS = {'a':'á','e':'é','i':'í','o':'ó','u':'ú','A':'Á','E':'É','I':'Í','O':'Ó','U':'Ú'}
_TEX_UMLAUT_CHARS = {'a':'ä','e':'ë','i':'ï','o':'ö','u':'ü','A':'Ä','E':'Ë','I':'Ï','O':'Ö','U':'Ü'}


@dataclass
class ComponentReport:
    citation_groups: int = 0
    citation_keys: int = 0
    bibliography_items: int = 0
    footnotes: int = 0
    data_tables: int = 0
    equation_tables: int = 0
    image_figures: int = 0
    localized_same_paper_links: int = 0

    def as_dict(self) -> dict[str, int]:
        return self.__dict__.copy()


def _split_top_level(text: str) -> list[str]:
    parts: list[str] = []
    start = 0
    brace = 0
    quote = False
    escape = False
    for i, ch in enumerate(text):
        if escape:
            escape = False
            continue
        if ch == '\\':
            escape = True
            continue
        if ch == '"' and brace == 0:
            quote = not quote
        elif not quote:
            if ch == '{':
                brace += 1
            elif ch == '}':
                brace = max(0, brace - 1)
            elif ch == ',' and brace == 0:
                parts.append(text[start:i])
                start = i + 1
    parts.append(text[start:])
    return parts


def _strip_outer(value: str) -> str:
    value = value.strip().rstrip(',').strip()
    while len(value) >= 2 and ((value[0] == '{' and value[-1] == '}') or (value[0] == '"' and value[-1] == '"')):
        value = value[1:-1].strip()
    return value


def clean_tex(value: str) -> str:
    value = _strip_outer(value)
    value = value.replace('{-}', '-').replace('~', ' ').replace('\\&', '&').replace('--', '–')
    value = _TEX_STYLE_RE.sub(r'\1', value)
    value = _TEX_URL_RE.sub(r'\1', value)
    value = _TEX_COMMAND_RE.sub('', value)
    value = value.replace('{', '').replace('}', '')
    value = _TEX_ACUTE_RE.sub(lambda m: _TEX_ACUTE_CHARS[m.group(1)], value)
    value = _TEX_UMLAUT_RE.sub(lambda m: _TEX_UMLAUT_CHARS[m.group(1)], value)
    return ' '.join(value.split())


def parse_bibtex(path: str | Path) -> dict[str, dict[str, str]]:
    text = Path(path).read_text(encoding='utf-8')
    entries: dict[str, dict[str, str]] = {}
    pos = 0
    header = re.compile(r'@(\w+)\s*\{\s*([^,]+)\s*,', re.S)
    while True:
        match = header.search(text, pos)
        if not match:
            break
        depth = 1
        i = match.end()
        quote = False
        escape = False
        while i < len(text) and depth:
            ch = text[i]
            if escape:
                escape = False
            elif ch == '\\':
                escape = True
            elif ch == '"':
                quote = not quote
            elif not quote:
                if ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
            i += 1
        if depth:
            raise RuntimeError(f'unclosed BibTeX entry at byte {match.start()}')
        fields: dict[str, str] = {'ENTRYTYPE': match.group(1).lower(), 'ID': match.group(2).strip()}
        for part in _split_top_level(text[match.end():i-1]):
            if '=' not in part:
                continue
            key, value = part.split('=', 1)
            fields[key.strip().lower()] = clean_tex(value)
        entries[fields['ID']] = fields
        pos = i
    return entries


def bib_target(key: str) -> str:
    return 'bib-' + re.sub(r'[^A-Za-z0-9_.-]+', '-', key).strip('-')


def format_bibliography_entry(entry: dict[str, str]) -> str:
    authors = entry.get('author', '').replace(' and ', '; ')
    title = entry.get('title', '')
    venue = entry.get('journal') or entry.get('booktitle') or entry.get('publisher') or ''
    year = entry.get('year', '')
    volume = entry.get('volume', '')
    pages = entry.get('pages', '')
    pieces: list[str] = []
    if authors:
        pieces.append(authors)
    if title:
        pieces.append(f'“{title}”')
    tail = ', '.join(x for x in (venue, volume and f'vol. {volume}', pages and f'pp. {pages}', year) if x)
    if tail:
        pieces.append(tail)
    return '. '.join(pieces).rstrip('.') + '.'


def _copy_id(source: Tag, target: Tag) -> None:
    if source.get('id'):
        target['id'] = source['id']


def normalize_citations(article: Tag, soup: BeautifulSoup, bib_file: str | Path) -> tuple[list[str], int]:
    entries = parse_bibtex(bib_file)
    citation_nodes = list(article.select('cite .ltx_missing_citation'))
    citation_keys: list[str] = []
    keys: list[str] = []
    seen_keys: set[str] = set()
    for node in citation_nodes:
        key = node.get_text('', strip=True)
        citation_keys.append(key)
        if key not in seen_keys:
            seen_keys.add(key)
            keys.append(key)
    missing = [key for key in keys if key not in entries]
    if missing:
        raise RuntimeError(f'cited keys missing from BibTeX: {missing}')
    number_for = {key: i for i, key in enumerate(keys, 1)}
    for node, key in zip(citation_nodes, citation_keys):
        anchor = soup.new_tag('a', href='#' + bib_target(key))
        anchor['class'] = ['paper-citation-ref']
        anchor['data-cite-key'] = key
        anchor.string = str(number_for[key])
        _copy_id(node, anchor)
        node.replace_with(anchor)

    bibliography = article.select_one('section.ltx_bibliography#bib')
    if bibliography is None:
        bibliography = soup.new_tag('section', id='bib')
        bibliography['class'] = ['ltx_bibliography']
        article.append(bibliography)
    old_ids = [str(e['id']) for e in bibliography.select('[id]') if e.get('id')]
    bibliography['class'] = list(dict.fromkeys((bibliography.get('class') or []) + ['paper-bibliography']))
    bibliography.clear()
    heading = soup.new_tag('h2')
    heading['class'] = ['ltx_title', 'ltx_title_bibliography']
    heading.string = '参考文献'
    bibliography.append(heading)
    listing = soup.new_tag('ol')
    listing['id'] = 'bib.L1' if 'bib.L1' in old_ids else 'paper-bibliography-list'
    listing['class'] = ['paper-bibliography-list']
    for key in keys:
        item = soup.new_tag('li', id=bib_target(key))
        item['data-cite-key'] = key
        item.append(format_bibliography_entry(entries[key]))
        listing.append(item)
    bibliography_ids = {str(e['id']) for e in bibliography.select('[id]') if e.get('id')}
    for old_id in old_ids:
        if old_id != listing.get('id') and old_id not in bibliography_ids:
            inert = soup.new_tag('span', id=old_id)
            inert['class'] = ['source-anchor']
            inert['aria-hidden'] = 'true'
            listing.append(inert)
    bibliography.append(listing)
    return keys, len(keys)


def normalize_footnotes(article: Tag, soup: BeautifulSoup) -> int:
    records: list[tuple[str, list[Tag | NavigableString], list[str]]] = []
    for note in list(article.select('.ltx_note.ltx_role_footnote')):
        note_id = str(note.get('id') or f'footnote{len(records)+1}')
        descendant_ids = [str(e['id']) for e in note.select('[id]') if e.get('id')]
        content = note.select_one('.ltx_note_content')
        body_nodes: list[Tag | NavigableString] = []
        if content:
            for child in list(content.contents):
                if isinstance(child, Tag) and ('ltx_note_mark' in (child.get('class') or []) or 'ltx_tag_note' in (child.get('class') or [])):
                    continue
                body_nodes.append(child.extract() if isinstance(child, Tag) else NavigableString(str(child)))
        # URL-only footnotes are citations to an external resource. Their inline
        # marker should open that resource directly instead of forcing a detour
        # through the document-end footnote list. The list remains as a source
        # inventory and its backlink still targets the marker ID.
        body_links: list[Tag] = []
        body_text_parts: list[str] = []
        for body_node in body_nodes:
            if isinstance(body_node, Tag):
                if body_node.name == 'a' and body_node.get('href'):
                    body_links.append(body_node)
                body_links.extend(body_node.select('a[href]'))
                body_text_parts.append(body_node.get_text(' ', strip=True))
            else:
                body_text_parts.append(str(body_node).strip())
        body_links = list(dict.fromkeys(body_links))
        body_text = ' '.join(part for part in body_text_parts if part).strip()
        direct_external_href: str | None = None
        if len(body_links) == 1:
            candidate = str(body_links[0].get('href', ''))
            link_text = body_links[0].get_text(' ', strip=True)
            if re.match(r'^https?://', candidate) and body_text == link_text:
                direct_external_href = candidate

        marker = soup.new_tag('sup')
        marker['class'] = ['paper-footnote-ref']
        anchor = soup.new_tag('a', href=direct_external_href or ('#' + note_id), id=note_id + '-ref')
        if direct_external_href:
            anchor['target'] = '_blank'
            anchor['rel'] = 'noopener noreferrer'
            anchor['data-footnote-id'] = note_id
            anchor['aria-label'] = f'脚注 {len(records)+1}：打开外部链接'
        else:
            anchor['aria-label'] = f'脚注 {len(records)+1}'
        anchor.string = str(len(records)+1)
        marker.append(anchor)
        note.replace_with(marker)
        records.append((note_id, body_nodes, descendant_ids))
    if not records:
        return 0
    section = soup.new_tag('section')
    section['class'] = ['paper-footnotes']
    section['aria-label'] = '脚注'
    heading = soup.new_tag('h2')
    heading.string = '脚注'
    section.append(heading)
    listing = soup.new_tag('ol')
    for i, (note_id, body_nodes, descendant_ids) in enumerate(records, 1):
        item = soup.new_tag('li', id=note_id)
        for node in body_nodes:
            item.append(node)
        existing_ids = {e.get('id') for e in item.select('[id]') if e.get('id')}
        for old_id in descendant_ids:
            if old_id not in existing_ids and old_id != note_id:
                inert = soup.new_tag('span', id=old_id)
                inert['class'] = ['source-anchor']
                inert['aria-hidden'] = 'true'
                item.append(inert)
        back = soup.new_tag('a', href='#' + note_id + '-ref')
        back['class'] = ['footnote-backref']
        back['aria-label'] = f'返回脚注 {i} 标记'
        back.string = ' ↩'
        item.append(back)
        listing.append(item)
    section.append(listing)
    bibliography = article.select_one('section.paper-bibliography,section.ltx_bibliography#bib')
    if bibliography:
        bibliography.insert_before(section)
    else:
        article.append(section)
    # LaTeXML often leaves empty source-CSS-dependent wrappers behind after
    # the role-footnote node is replaced. Preserve wrapper IDs as inert anchors.
    for wrapper in list(article.select('.ltx_note_outer,.ltx_note_content')):
        wrapper_ids = [str(e['id']) for e in wrapper.select('[id]') if e.get('id')]
        replacement = soup.new_tag('span')
        if wrapper.get('id'):
            replacement['id'] = wrapper['id']
        replacement['class'] = ['source-anchor']
        replacement['aria-hidden'] = 'true'
        for old_id in wrapper_ids:
            if old_id != replacement.get('id'):
                inert = soup.new_tag('span', id=old_id)
                inert['class'] = ['source-anchor']
                inert['aria-hidden'] = 'true'
                replacement.append(inert)
        wrapper.replace_with(replacement)
    return len(records)


def normalize_figures_tables_equations(article: Tag, soup: BeautifulSoup) -> tuple[int, int, int]:
    image_figures = list(article.select('figure.ltx_figure, figure.paper-figure'))
    for figure in image_figures:
        if 'ltx_figure' not in (figure.get('class') or []):
            continue
        figure['class'] = list(dict.fromkeys((figure.get('class') or []) + ['paper-figure']))
    data_tables = 0
    for figure in article.select('figure.ltx_table'):
        figure['class'] = [c for c in (figure.get('class') or []) if c != 'paper-figure']
        figure['class'] = list(dict.fromkeys(figure['class'] + ['paper-table']))
        table = figure.find('table')
        if table is None:
            raise RuntimeError(f'table figure without table: {figure.get("id")}')
        if table.find_parent(class_='table-scroll') is None:
            scroller = soup.new_tag('div')
            scroller['class'] = ['table-scroll']
            scroller['tabindex'] = '0'
            caption = figure.find('figcaption')
            label = caption.get_text(' ', strip=True) if caption else figure.get('id', '表格')
            scroller['aria-label'] = f'{label[:80]}；可横向滚动'
            table.wrap(scroller)
        # LaTeXML often nests the native table in presentation-only flex/cell
        # wrappers. Canonical table components require a direct-child scroller.
        scroller = table.find_parent(class_='table-scroll')
        if scroller is not None and scroller.parent is not figure:
            scroller.extract()
            caption = figure.find('figcaption', recursive=False)
            if caption is not None:
                caption.insert_after(scroller)
            else:
                figure.insert(0, scroller)
        data_tables += 1
    equations = 0
    for table in article.select('table.ltx_equation'):
        if table.find_parent(class_='paper-equation') is None:
            wrapper = soup.new_tag('div')
            wrapper['class'] = ['paper-equation']
            table.wrap(wrapper)
        equations += 1
    return len(image_figures), data_tables, equations


def normalize_latexml_errors(article: Tag) -> None:
    row_colors = {'Gemini-2.5':'model-closed', 'Freeze-Omni':'model-open', 'Moshi':'model-open'}
    for error in article.select('.ltx_ERROR'):
        if error.get_text('', strip=True) == r'\rowcolor':
            row = error.find_parent('tr')
            row_text = row.get_text(' ', strip=True) if row else ''
            if row is not None:
                for model_name, row_class in row_colors.items():
                    if model_name in row_text:
                        row['class'] = list(dict.fromkeys((row.get('class') or []) + [row_class]))
                        break
            error.clear()
            error['class'] = list(dict.fromkeys((error.get('class') or []) + ['source-anchor']))
            error['aria-hidden'] = 'true'
    for text_node in list(article.find_all(string=re.compile(r'^(?:gray|green)!20'))):
        raw = str(text_node)
        color, clean = raw.split('!20', 1)
        row = text_node.find_parent('tr')
        text_node.replace_with(clean)
        if row is not None:
            row_class = 'model-closed' if color == 'gray' else 'model-open'
            row['class'] = list(dict.fromkeys((row.get('class') or []) + [row_class]))


def _localized_crossref_label(target: Tag, current: str) -> str | None:
    normalized = re.sub(r'\s+', ' ', current).strip()
    if target.name == 'figure' and 'ltx_table' in (target.get('class') or []):
        return re.sub(r'^Table\s*', '表 ', normalized) if normalized.startswith('Table') else None
    if target.name == 'figure':
        return re.sub(r'^Figure\s*', '图 ', normalized) if normalized.startswith('Figure') else None
    if target.name == 'table' and 'ltx_equation' in (target.get('class') or []):
        return re.sub(r'^Equation\s*', '式 ', normalized) if normalized.startswith('Equation') else None
    return None


def normalize_links(article: Tag, arxiv_id: str) -> int:
    localized = 0
    internal_anchors: list[Tag] = []
    for anchor in article.select('a[href]'):
        href = str(anchor.get('href', ''))
        # LaTeXML can prefix mailto links with the arXiv document path.
        malformed_mailto = re.search(r'(?:^|/)mailto:(.+)$', href)
        if malformed_mailto:
            href = 'mailto:' + malformed_mailto.group(1)
            anchor['href'] = href
        same_paper = False
        parsed = None
        if 'arxiv.org' in href:
            parsed = urlsplit(href)
            same_paper = parsed.netloc == 'arxiv.org' and f'/html/{arxiv_id}' in parsed.path
        if same_paper and parsed is not None and parsed.fragment:
            href = '#' + parsed.fragment
            anchor['href'] = href
            localized += 1
        elif href.startswith('/') and f'/html/{arxiv_id}' in href and '#' in href:
            href = '#' + href.split('#', 1)[1]
            anchor['href'] = href
            localized += 1
        if href.startswith('#'):
            internal_anchors.append(anchor)
        elif re.match(r'^https?://', href):
            anchor['target'] = '_blank'
            anchor['rel'] = 'noopener noreferrer'
    targets_by_id: dict[str, Tag] = {}
    for target in article.select('[id]'):
        targets_by_id.setdefault(str(target['id']), target)
    for anchor in internal_anchors:
        target = targets_by_id.get(str(anchor['href'])[1:])
        if target is None:
            raise RuntimeError(f'missing internal fragment target: {anchor["href"]}')
        replacement = _localized_crossref_label(target, anchor.get_text(' ', strip=True))
        if replacement:
            label = anchor.select_one('.ltx_ref_tag')
            if label is not None:
                label.string = replacement
            else:
                # Preserve child IDs when possible; only replace a direct text-only label.
                if not anchor.select('[id]'):
                    anchor.string = replacement
    return localized


def normalize_components(article: Tag, soup: BeautifulSoup, *, arxiv_id: str, bib_file: str | Path | None = None) -> ComponentReport:
    report = ComponentReport()
    normalize_latexml_errors(article)
    report.image_figures, report.data_tables, report.equation_tables = normalize_figures_tables_equations(article, soup)
    if bib_file is not None:
        keys, count = normalize_citations(article, soup, bib_file)
        report.citation_keys = len(keys)
        report.bibliography_items = count
    report.citation_groups = len(article.select('cite'))
    report.footnotes = normalize_footnotes(article, soup)
    # Use native list markers in the canonical shell. Source inline marker
    # suppression is invalid after LaTeXML CSS is discarded.
    for item in article.select('li[style]'):
        style = re.sub(r'(?:^|;)\s*list-style-type\s*:\s*none\s*;?', ';', str(item.get('style', '')), flags=re.I)
        style = style.strip(' ;')
        if style:
            item['style'] = style
        else:
            item.attrs.pop('style', None)
    report.localized_same_paper_links = normalize_links(article, arxiv_id)
    return report


def build_toc(article: Tag) -> str:
    parts: list[str] = []
    for section in article.select('section[id]'):
        heading = section.find(['h2', 'h3'], recursive=False) or section.find(['h2', 'h3'])
        if not heading:
            continue
        label = ' '.join(heading.get_text(' ', strip=True).split())
        cls = 'toc-h3' if heading.name == 'h3' else 'toc-h2'
        parts.append(f'<a class="{cls}" href="#{html.escape(section["id"])}">{html.escape(label)}</a>')
    return ''.join(parts)


WARM_PAPER_CSS = r'''
:root{--paper:#f6efe3;--paper-deep:#ead9c2;--surface:#fffaf1;--surface-2:#faf1e3;--ink:#27231f;--muted:#6c6258;--line:#dfceb6;--accent:#8e4424;--teal:#2f6e70;--shadow:0 18px 50px rgba(75,48,25,.10)}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:24px}body{margin:0;background:linear-gradient(180deg,#f8f1e8,#efe0cb);color:var(--ink);font-family:"Noto Sans SC","Source Han Sans SC","PingFang SC",system-ui,sans-serif;font-size:18px;line-height:1.82}a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:.18em;overflow-wrap:anywhere}.hero{max-width:1180px;margin:0 auto;padding:52px 28px 30px}.eyebrow{font-size:13px;letter-spacing:.12em;font-weight:800;color:var(--accent);text-transform:uppercase}.hero h1{max-width:1000px;margin:14px 0 13px;font-family:"Noto Serif SC","Source Han Serif SC",serif;font-size:clamp(36px,4.3vw,54px);line-height:1.18;letter-spacing:-.025em;text-wrap:balance}.hero .original{max-width:950px;color:#51483f;font-family:Georgia,serif;font-size:18px;line-height:1.45}.hero .meta{margin-top:14px;color:var(--muted);font-size:15px}.hero .note{max-width:980px;margin-top:22px;padding:16px 19px;border:1px solid var(--line);border-radius:14px;background:rgba(255,250,241,.72);color:#4e443a;font-size:15px}.layout{max-width:1320px;margin:0 auto;display:grid;grid-template-columns:280px minmax(0,1fr);gap:28px;padding:10px 28px 88px}.toc{position:sticky;top:18px;align-self:start;max-height:calc(100vh - 36px);overflow:auto;padding:18px;background:rgba(255,250,241,.86);border:1px solid var(--line);border-radius:16px;box-shadow:0 10px 30px rgba(75,48,25,.07)}.toc h2{margin:0 0 10px;font-size:16px;border:0;padding:0}.toc a{display:block;padding:5px 0;border:0;text-decoration:none;color:#51483f;font-size:14px;line-height:1.4}.toc .toc-h3{padding-left:15px;color:#73685c}.content{min-width:0;padding:48px 54px;background:var(--surface);border:1px solid var(--line);border-radius:22px;box-shadow:var(--shadow)}.paper-article{max-width:900px;min-width:0;margin:0 auto}.paper-article article{min-width:0}.source-frontmatter-preserved{display:none!important}.source-anchor{display:block;height:0;overflow:hidden}.ltx_abstract{margin:0 0 38px;padding:24px 27px;background:var(--surface-2);border:1px solid var(--line);border-radius:16px}.ltx_abstract:before{content:none!important}.ltx_abstract h6{margin:0 0 10px;color:var(--accent);font-size:17px}.ltx_classification{margin:-22px 0 38px;color:var(--muted);font-size:15px}.ltx_classification h6{display:inline;margin:0 .45em 0 0;color:#493f36;font-size:15px}h2{margin:52px 0 18px;padding-top:13px;border-top:1px solid var(--line);font-family:"Noto Serif SC","Source Han Serif SC",serif;font-size:30px;line-height:1.28}h3{margin:36px 0 14px;font-size:23px;line-height:1.35}h4{margin:28px 0 11px;font-size:19px}p{margin:0 0 1.12em}.ltx_para{margin:0}.ltx_tag_section,.ltx_tag_subsection{color:var(--accent)}.paper-figure{margin:34px 0;padding:20px;background:#fffdf8;border:1px solid var(--line);border-radius:16px}.paper-figure img,.paper-figure svg{display:block;max-width:100%;height:auto;margin:0 auto}.paper-figure figcaption{margin-top:14px;color:var(--muted);font-size:14px;line-height:1.65;text-align:center}.paper-table{max-width:100%;margin:34px 0;padding:0;background:#fffdf8;border:1px solid var(--line);border-radius:16px;overflow:visible}.paper-table>figcaption{padding:16px 18px 13px;margin:0;border-bottom:1px solid var(--line);color:#5e544a;font-size:14px;line-height:1.65;text-align:left}.table-scroll{position:relative;max-width:100%;overflow-x:auto;overscroll-behavior-inline:contain;padding:0 0 8px;scrollbar-color:var(--accent) #eadfce;scrollbar-width:thin}.table-scroll:focus{outline:3px solid rgba(47,110,112,.28);outline-offset:3px}.table-scroll table{border-collapse:collapse;width:max-content;min-width:100%;font-size:14px;line-height:1.45}.table-scroll th,.table-scroll td{padding:9px 11px;border:1px solid #e7dac8;vertical-align:middle}.table-scroll th{background:#f2e4d2;font-weight:750;white-space:nowrap}.table-scroll .ltx_inline-block,.table-scroll .ltx_p{width:auto!important}.table-scroll .ltx_text{font-size:inherit!important}.model-open{background:#edf6ea}.model-closed{background:#efefed}.paper-equation{max-width:100%;margin:26px 0;padding:8px 0;font-size:1.08em;overflow-x:auto}.paper-equation table{width:auto!important;min-width:0!important;margin:0 auto;border-collapse:collapse}.paper-equation td{border:0!important;padding:2px 6px!important;background:transparent!important}.paper-footnote-ref{font-size:.72em;line-height:0;vertical-align:super}.paper-footnote-ref a{text-decoration:none}.paper-footnotes{margin:48px 0 30px;padding:20px 23px;background:var(--surface-2);border:1px solid var(--line);border-radius:14px}.paper-footnotes h2{margin:0 0 12px;padding:0;border:0;font-size:21px}.paper-footnotes ol{margin:0;padding-left:1.5em}.paper-footnotes li{margin:.55em 0;font-size:14px;line-height:1.55;overflow-wrap:anywhere}.footnote-backref{text-decoration:none}.paper-bibliography{margin-top:52px}.paper-bibliography-list{padding-left:2.2em}.paper-bibliography-list li{margin:0 0 1.15em;padding-left:.35em;color:#504941;font-size:14px;line-height:1.68;scroll-margin-top:24px}.paper-citation-ref{font-variant-numeric:tabular-nums;text-decoration:none}.paper-article ul,.paper-article ol{padding-left:1.55em}.paper-article li{margin:.45em 0}.paper-article .ltx_tag_item{display:none}.paper-article li>.ltx_para{margin:0}math,.MathJax,.ltx_Math{max-width:100%}pre,code{overflow-wrap:anywhere;word-break:break-word}pre{white-space:pre-wrap;overflow-x:auto}@media(max-width:900px){.layout{display:block;padding:10px 12px 54px}.toc{position:relative;max-height:none;margin-bottom:14px}.content{padding:28px 20px}.hero{padding:34px 18px 24px}.hero h1{font-size:34px}body{font-size:17px}}
'''


def render_warm_paper_page(*, title_zh: str, title_en: str, eyebrow: str, authors_html: str, metadata_html: str, note_html: str, article: Tag, extra_css: str = '') -> str:
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0"><meta name="paper-renderer" content="canonical-paper-renderer-v2"><title>{html.escape(title_zh)}</title><style>{WARM_PAPER_CSS}\n{extra_css}</style></head><body><header class="hero"><div class="eyebrow">{html.escape(eyebrow)}</div><h1>{html.escape(title_zh)}</h1><div class="original">{html.escape(title_en)}</div><div class="meta">{authors_html}<br>{metadata_html}</div><div class="note">{note_html}</div></header><main class="layout"><nav class="toc" aria-label="目录"><h2>目录</h2>{build_toc(article)}</nav><div class="content"><article class="paper-article">{str(article)}</article></div></main></body></html>'''
