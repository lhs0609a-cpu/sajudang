"""Break long prose at sentence boundaries without changing words or inline HTML."""
import re

PARA = re.compile(r'(<p\b[^>]*>)(.*?)</p>', re.S)
TOKEN = re.compile(r'<[^>]+>|[^<]+')
TAG = re.compile(r'<[^>]+>')


def split_prose(value: str) -> str:
    def paragraph(match):
        opening, body = match.groups()
        if len(TAG.sub('', body)) <= 150:
            return match.group()
        # Only split outside inline elements: every output paragraph remains
        # balanced and links/emphasis retain their complete original contents.
        depth = 0
        chunks, pending = [], ''
        for token in TOKEN.findall(body):
            if token.startswith('<'):
                if token.startswith('</'):
                    depth = max(0, depth - 1)
                elif not token.endswith('/>') and not re.match(r'<(?:br|hr|img)\b', token):
                    depth += 1
                pending += token
                continue
            parts = re.split(r'(?<=[.!?])\s+', token) if depth == 0 else [token]
            for index, part in enumerate(parts):
                pending += part
                if index < len(parts)-1:
                    if len(TAG.sub('', pending)) >= 80:
                        chunks.append(pending)
                        pending = ''
                    else:
                        pending += ' '
        if pending:
            chunks.append(pending)
        return ''.join(opening + chunk + '</p>' for chunk in chunks)
    value = PARA.sub(paragraph, value)
    # A continuous run of prose gets a visible resting point, even when it
    # already consists of short paragraphs. Existing headings reset the run.
    out, last, run = [], 0, 0
    for match in PARA.finditer(value):
        between = value[last:match.start()]
        if re.search(r'<h[1-6]\b|</div>|<hr\b', between):
            run = 0
        out.append(between)
        size = len(TAG.sub('', match.group()))
        if run and run + size > 280:
            out.append('<hr class="reading-pause" aria-hidden="true"/>')
            run = 0
        out.append(match.group())
        run += size
        last = match.end()
    out.append(value[last:])
    return ''.join(out)


def evidence_lines(value: str) -> str:
    """Preserve source facts and punctuation, placing top-level facts on rows."""
    out, depth = [], 0
    for token in TOKEN.findall(value):
        if token.startswith('<'):
            if token.startswith('</'):
                depth = max(0, depth - 1)
            elif not token.endswith('/>') and not re.match(r'<(?:br|hr|img)\b', token):
                depth += 1
            out.append(token)
        else:
            out.append(token.replace(' · ', ' · <br/>') if depth == 0 else token)
    return ''.join(out)
