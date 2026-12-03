"""Plain language on presentation fields only, never calculation or account data."""
from .plain_reading import html,text

FIELDS={'html','reader_html','source','title','reader_title','label','question','yes','no',
        'note','reason','summary','description','action','review','proof','reading','explanation',
        'counter','verdict','headline','three_lines','score_says','reader_lines','lines','teaser',
        'deliverable','basis','caveats','reader_summary','reader_scene','reader_mechanism',
        'reader_evidence','reader_question','reader_teaser','reader_deliverable','q','q2','q3','q4','q5',
        'character_axis','focus','scene','decision','trap','example','steps','specialist_axis',
        'specialist_action','specialist_review','specialist_verdict','specialist_close','case_summary',
        'open','close','tagline','about','timing','perspective','limitations','answers','context',
        'hint','subtitle','empty','message','meaning','interpretation','opening','closing',
        'text','notes','terms_html','evidence','role_evidence','scope','t','k','asks'}
OPAQUE={'features','pillars','birth','correction','chart','raw','user','account','orders'}

def present(value,field='',name=None,concern=None,sex=None):
    if field in OPAQUE:return value
    if field=='interpretation' and isinstance(value,dict) and value.get('evidence_version'):
        return value  # Decision audit is structured data, not presentation copy.
    if isinstance(value,dict):
        # The reading renderer has already simplified and voiced these fields.
        # Running the neutral utility-copy pass here used to erase every voice.
        from .character_speech import VERSION
        if value.get('speech_version')==VERSION:return value
        name=value.get('name') or name
        concern=value.get('concern') or concern
        return {k:present(v,k,name,concern,sex) for k,v in value.items()}
    if isinstance(value,list):return [present(v,field,name,concern,sex) for v in value]
    if isinstance(value,str) and field in FIELDS:
        return html(value,concern,sex,name) if '<' in value else text(value,concern,sex,name)
    return value
