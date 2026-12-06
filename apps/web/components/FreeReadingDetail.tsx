"use client";
import FreeReadingAnchors from './FreeReadingAnchors';
import SelfKnowledgeReading from './SelfKnowledgeReading';
import type { ReportCut, LockedCut, DecisionWorkbench } from '@shared/chart';
import PaidDecisionWorkbench from './PaidDecisionWorkbench';
import ServerText from './ServerText';
import { ReadingSpeaker } from './ReadingVoice';
import CharacterSpeech from './CharacterSpeech';
import ReadingShareCard from './ReadingShareCard';
import { LENS_BY_ID } from '@/lib/lenses';
import InlinePaidReading from './InlinePaidReading';

export const FREE_DETAIL_IDS = new Set(['spine_depth', 'concern_scale', 'concern_turn', 'spine_scene', 'lens_bridge', 'solace', 'closing_cut']);

const CHAPTERS = [
  {id:'spine_depth', anchor:'free-core', label:'나를 이해하는 풀이', title:'', description:''},
  {id:'concern_scale', anchor:'free-analysis', label:'다섯 방향 분석', title:'내 고민을 다섯 방향에서 분석하면', description:'표현·보상·책임·지원·주도권 중 어느 조건을 먼저 살필지 비교합니다.'},
  {id:'concern_turn', anchor:'free-year', label:'올해의 흐름', title:'올해는 무엇을 활용하고 조정할까', description:'태어난 사주와 올해의 글자를 함께 읽고, 달라지는 해석을 확인합니다.'},
  {id:'spine_scene', anchor:'free-period', label:'현재·다음 대운', title:'이 고민을 지금 시기와 함께 읽으면', description:'현재와 다음 10년 구간에서 비교할 주제를 살펴봅니다.'},
  {id:'lens_bridge', anchor:'free-perspective', label:'상담자의 추가 해석', title:'이 풀이에서 놓치지 말아야 할 점', description:'상담자가 추가로 짚은 관점과 풀이를 적용할 조건을 읽습니다.'},
];

/** Lead with the personal verdict. Supplementary analysis remains free to open. */
export default function FreeReadingDetail({cuts, lensId, workbench, locked, onOpen, inlineAfter}: {cuts: ReportCut[]; lensId?: string; locked?: LockedCut[]; onOpen?: () => void; workbench?: DecisionWorkbench | null; inlineAfter?: string | null}) {
  /*
   * ★ 셈으로 지은 풀이(engine/insight)는 장 이름이 옛 목록(spine_depth …)에 없습니다.
   *   여기서 안 그리면 무료 풀이 전부가 「추가 무료 풀이」 접힌 상자 안으로 들어가
   *   손님 눈에는 빈 화면이었소. 받은 차례 그대로 펴고, 고민 장 뒤에 맛보기 상자를 세웁니다.
   */
  const insightCuts = cuts.filter(c => c.insight);
  if (insightCuts.length) return <CharacterSpeech lensId={lensId}><section className="free-reading-detail free-reading-story" aria-label="무료 풀이 본문">
    <FreeReadingAnchors revision={insightCuts.map(c=>c.id+':'+(c.reader_html??c.html)).join('|')}/>
    <ReadingSpeaker lensId={lensId} label="당신의 사주와 지금 고른 고민" />
    {insightCuts.map((c, i) => <section className="reading-chapter" key={c.id} data-free-chapter={c.id} id={i === 0 ? 'free-core' : undefined} tabIndex={-1}>
      <h2>{c.reader_title ?? c.title}</h2>
      <article className="cutbody" dangerouslySetInnerHTML={{__html: c.reader_html ?? c.html}} />
      <details className="reading-evidence"><summary>이 내용의 자세한 근거</summary><ServerText as="p" className="conversion-note" html={c.source} /></details>
      {lensId && locked && onOpen && c.id === inlineAfter && <InlinePaidReading after="lens_bridge" cuts={locked} lensId={lensId} onOpen={onOpen} />}
    </section>)}
    <ReadingShareCard lensId={lensId}/>
  </section></CharacterSpeech>;
  const rows = CHAPTERS.flatMap(chapter => cuts.filter(c => c.id === chapter.id).map(c => ({...c, chapter})));
  const ending = ['solace', 'closing_cut'].flatMap(id => cuts.filter(c => c.id === id))
    .map(c => c.reader_html ?? c.html).join('');
  const readyChapters = rows.map(c=>c.id+':'+(c.reader_html??c.html)).join('|');
  const counselor = lensId ? LENS_BY_ID[lensId] : undefined;
  if (!rows.length) return null;
  const whole=rows.find(c=>c.id==='spine_depth'&&(c.reader_html??c.html).includes('data-self-story="whole-v1"'));
  if(whole)return <CharacterSpeech lensId={lensId}><section className="free-reading-detail free-reading-story" aria-label="무료 풀이 본문" data-whole-reading>
    <FreeReadingAnchors revision={readyChapters}/>
    <ReadingSpeaker lensId={lensId} label="사주에서 읽은 모습과 내가 직접 알려준 나"/>
    <section id="free-core" tabIndex={-1} data-free-chapter="spine_depth"><SelfKnowledgeReading html={whole.reader_html??whole.html}/></section>
  </section></CharacterSpeech>;
  return <CharacterSpeech lensId={lensId}><section className="free-reading-detail free-reading-story" aria-label="무료 풀이 본문">
    <FreeReadingAnchors revision={readyChapters}/>
    <ReadingSpeaker lensId={lensId} label="당신의 사주와 지금 고른 고민" />
    {rows.map(c => <section className="reading-chapter" key={c.id} data-free-chapter={c.id}
      id={c.chapter.anchor} tabIndex={-1}>
      {c.id!=='spine_depth' ? <details className="free-reading-supplement">
        <summary><span className="free-chapter-heading"><strong>{c.chapter.title}</strong><small>{c.chapter.description}</small></span><span className="free-chapter-access">무료</span></summary>
        <article dangerouslySetInnerHTML={{__html:(c.reader_html ?? c.html) + (c.id === 'lens_bridge' ? ending : '')}} />
      </details> : <>
        {c.chapter.title && <h2>{c.chapter.title}</h2>}
        <SelfKnowledgeReading html={c.reader_html??c.html}/>
      </>}
      <details className="reading-evidence"><summary>이 내용의 자세한 근거</summary><ServerText as="p" className="conversion-note" html={c.source} /></details>
    </section>)}
    {workbench && <details id="free-reading-practice" tabIndex={-1} className="free-reading-workbench"><summary>실제 고민의 선택도 정리하고 싶다면 · 무료</summary><PaidDecisionWorkbench key={workbench.id} data={workbench}/></details>}
    <ReadingShareCard lensId={lensId}/>
  </section></CharacterSpeech>;
}
