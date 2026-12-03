import type {ReportResponse} from '@shared/chart';
import {readingText,READING_QUESTIONS} from './reading-journey';

export type ReadingNote = {
  id: string; chartId: string; lensId: string; concern: string; chapterId: string;
  question: string; answer: string; basis: string; action: string; exception: string;
  facts: string; next: string; review: string; savedAt: number;
};
export const NOTES_KEY='sd.reading-notes.v1';
export const noteId=(chartId:string,lensId:string,concern:string,chapterId:string)=>JSON.stringify([chartId,lensId,concern,chapterId]);
const fields=['id','chartId','lensId','concern','chapterId','question','answer','basis','action','exception','facts','next','review'] as const;
export function readNotes(storage: Pick<Storage,'getItem'>): ReadingNote[] {
  try {
    const rows:unknown=JSON.parse(storage.getItem(NOTES_KEY)??'[]');
    if(!Array.isArray(rows))return [];
    return rows.filter((r):r is ReadingNote=>!!r && fields.every(k=>typeof r[k]==='string'&&r[k].length<=6000)
      && Number.isFinite(r.savedAt) && r.id===noteId(r.chartId,r.lensId,r.concern,r.chapterId)).slice(0,20);
  } catch {return [];}
}
export function saveNote(storage:Pick<Storage,'getItem'|'setItem'>,row:ReadingNote) {
  storage.setItem(NOTES_KEY,JSON.stringify([row,...readNotes(storage).filter(n=>n.id!==row.id)].slice(0,20)));
}
export function removeNote(storage:Pick<Storage,'getItem'|'setItem'>,id:string) {
  storage.setItem(NOTES_KEY,JSON.stringify(readNotes(storage).filter(n=>n.id!==id)));
}
export function noteText(n:ReadingNote) {
  return [['내 질문',n.question],['풀이에서 읽은 답',n.answer],['계산 근거',n.basis],['내 경험과 다르다면',n.exception],
    ['풀이에서 제안한 행동',n.action],['실제로 확인한 조건',n.facts],['내가 선택한 다음 행동',n.next],['다시 확인할 질문',n.review]]
    .filter(([,v])=>v).map(([k,v])=>`${k}\n${v}`).join('\n\n');
}
/** Only an actually returned, accessible chapter can become a note. */
export function noteFromReport(report:ReportResponse,requested?:string|null,question?:string):ReadingNote|null {
  if(report.free_journey?.resting || (report.practice as {suggestion_available?:boolean}|null)?.suggestion_available===false)return null;
  const cut=requested ? report.cuts.find(c=>c.id===requested) : report.cuts.find(c=>c.id==='spine_depth');
  if(!cut)return null;
  const html=cut.reader_html??cut.html;
  const title=html.match(/<h2\b[^>]*class=["'][^"']*portrait-verdict[^"']*["'][^>]*>([\s\S]*?)<\/h2>/i)?.[1];
  const paras=[...html.split('<details')[0].matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/gi)].map(x=>readingText(x[1])).filter(Boolean);
  const lead=html.match(/<p\b[^>]*class=["'][^"']*portrait-lead[^"']*["'][^>]*>([\s\S]*?)<\/p>/i)?.[1];
  const answer=title ? [readingText(title),readingText(lead??'')].filter(Boolean).join('\n') : paras.slice(0,2).join('\n');
  if(!answer)return null;
  return {id:noteId(report.chart_id,report.lens.id,report.concern,cut.id),chartId:report.chart_id,lensId:report.lens.id,
    concern:report.concern,chapterId:cut.id,question:question??(cut.id==='spine_depth'?READING_QUESTIONS[report.concern]:undefined)??cut.reader_title??cut.title,answer,
    basis:readingText(cut.source),action:requested ? '' : readingText(report.practice?.action??''),
    exception:readingText(report.practice?.review??report.editorial?.boundary??''),facts:'',next:'',review:'',savedAt:Date.now()};
}
