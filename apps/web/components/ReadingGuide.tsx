import type { ReportResponse } from '@shared/chart';
import CompanionCat from './CompanionCat';
import ServerText from "@/components/ServerText";
import { IllustratedNote } from "./ReadingArtwork";
import { ReadingSpeaker } from './ReadingVoice';
import CharacterSpeech from './CharacterSpeech';
export default function ReadingGuide({guide,revelation,preview=false,lensId}:{guide:NonNullable<ReportResponse['editorial']>;revelation?:{title:string;body:string;source:string;mechanism?:string;sourceKind?:'example'|'answers'|'feedback'}|null;preview?:boolean;lensId?:string}) {
  const answered=revelation?.sourceKind==='answers';
  return <CharacterSpeech lensId={lensId}><section className="conversion-card interpretation-card" aria-label="사주와 직접 고른 상황으로 읽는 첫 해석">
    <ReadingSpeaker lensId={lensId} label="먼저 이 대목부터" />
    <p className="conversion-kicker">{answered?'직접 고른 답에서 먼저 살필 점':revelation?.sourceKind==='feedback'?'다르다는 응답을 반영한 해석':'이번 고민에서 살펴볼 것'}</p>
    <h2 style={{fontSize:22,lineHeight:1.55}}>{revelation?.title ?? guide.question}</h2>
    {revelation?.body && <p className="reading-revelation">{revelation.body}</p>}
    <details className="reading-reason"><summary>{answered?'내 답과 사주 근거는 어떻게 다른가요?':'왜 내 사주에 이 질문을 했나요?'}</summary>
      {revelation?.mechanism && <p>{revelation.mechanism}</p>}
      <ServerText as="p" className="conversion-note" html={`읽은 근거 · ${revelation?.source ?? guide.observation}`} />
    </details>
    <p className="conversion-note">{answered?"고른 답은 직접 고른 답입니다. 생활 예시는 비교를 위한 것이며, 사주로 알아낸 경험이 아닙니다.":"생년월일에서 계산한 전통 해석이에요. 실제 경험과 다르면 맞는 말로 취급하지 마세요."}</p>
    {!revelation && <div className="reading-verdict"><span>이 상담자가 자세히 보는 것</span><strong>{guide.perspective}</strong><p>{guide.question}</p></div>}
    {preview ? <><p className="conversion-note">아래에서 이 해석의 이유를 이어 읽을 수 있어요. 읽은 뒤 별도의 과제를 하지 않아도 됩니다.</p></> : <>
    <p className="conversion-note">{guide.boundary}</p>
    {/* ★ 접어 두지 않습니다 (2026-09-17). 이 한 줄이 「내 얘기구나」를
        만드는 자리인데 눌러야 열리고 있었습니다. */}
    {!revelation?.body && <p className="reading-scene">{guide.scene}</p>}
    <CompanionCat state="rest" message="한 번에 다 안 읽어도 된다냥. 궁금한 것부터 보자!" />
    </>}
  </section></CharacterSpeech>;
}
