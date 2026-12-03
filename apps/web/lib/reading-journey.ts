import type { ReportCut } from '@shared/chart';

export const READING_QUESTIONS: Record<string,string> = {
  money:'돈은 벌었는데, 왜 내 몫은 남지 않을까?',
  work:'책임은 늘어나는데, 내 자리는 왜 그대로일까?',
  love:'마음은 다 줬는데, 왜 나만 애쓰는 것 같을까?',
  people:'좋은 사람으로 남느라, 내 마음을 뒤로 미뤘을까?',
  dir:'버텨야 할 때일까, 방향을 바꿀 때일까?',
  health:'조금만 더 버티자는 말, 나에게 너무 자주 했을까?',
  real_estate:'집을 고르는 일, 내가 놓친 조건은 없을까?',
};

/** Use actual free report text; never invent a personalized claim for the teaser. */
export function readingText(html: string) {
  return html.replace(/<i\b[^>]*class=["']gl["'][^>]*>[\s\S]*?<\/i>/gi,'')
    .replace(/<\/?(?:p|div|br|li|section)\b[^>]*>/gi,' ').replace(/<[^>]+>/g,'').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&')
    .replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/\s+/g,' ').trim();
}
export function freeRevelation(cuts: ReportCut[]) {
  // The authored reading contains the chart-specific specialist judgement.
  // Archived calculation prose below it is evidence, not the current headline.
  const specialist = cuts.find(c => c.id === 'spine_depth');
  if (specialist?.reader_summary && specialist.reader_evidence) {
    return {title:specialist.reader_summary,body:specialist.reader_scene ?? '',source:specialist.reader_evidence,mechanism:specialist.reader_mechanism,sourceKind:specialist.reader_scene_source};
  }
  const visible = (specialist?.reader_html??specialist?.html)?.split('<details')[0];
  const portraitTitle=visible?.match(/<h2\b[^>]*class=["'][^"']*portrait-verdict[^"']*["'][^>]*>([\s\S]*?)<\/h2>/i)?.[1];
  if(portraitTitle) {
    const lead=visible?.match(/<p\b[^>]*class=["'][^"']*portrait-lead[^"']*["'][^>]*>([\s\S]*?)<\/p>/i)?.[1];
    return {title:readingText(portraitTitle),body:readingText(lead??''),source:readingText(specialist?.source??'')};
  }
  const paragraphs = visible ? [...visible.matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/gi)] : [];
  if (paragraphs.length >= 2) {
    return {title:readingText(paragraphs[0][1]),body:'',source:readingText(paragraphs[1][1])};
  }
  const cut=cuts.find(c=>c.id==='why') ?? cuts.find(c=>c.id==='spine');
  if (!cut) return null;
  const bite=cut.html.match(/<p\b[^>]*class=["'][^"']*\bbite\b[^"']*["'][^>]*>([\s\S]*?)<\/p>/i)?.[1];
  if (!bite) {
    const paragraph = cut.html.match(/<p\b[^>]*>([\s\S]*?)<\/p>/i)?.[1];
    if (!paragraph) return null;
    return {title:readingText(paragraph),body:'',source:readingText(cut.source)};
  }
  const marked=bite.match(/<mark\b[^>]*>([\s\S]*?)<\/mark>/i);
  const title=readingText(marked?.[1] ?? bite);
  const body=marked ? readingText(bite.replace(marked[0],'')) : '';
  return {title,body,source:readingText(cut.source)};
}
