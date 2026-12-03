"use client";

/**
 * 훅 5단 — 한 단씩 열리고, 응답하면 다음이 열린다.
 *
 * ★ html 은 서버가 렌더한 것입니다. 여기서 문장을 만들지 않습니다.
 * ★ 공감률은 서버가 shown=true 를 줄 때만 그립니다. 100건 미만이면 안 그립니다.
 */
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { Say } from "@/components/Narration";
import { ReadingSpeaker } from './ReadingVoice';
import CharacterSpeech from './CharacterSpeech';
import SelfKnowledgeReading from './SelfKnowledgeReading';
import ReadingExposure from './ReadingExposure';
import { LENS_BY_ID } from "@/lib/lenses";
import { CONCERNS, useSession } from "@/lib/store";
import { track } from "@/lib/track";
import type { HookSegment } from "@shared/chart";
import ServerText from "@/components/ServerText";
import { ConcernArtwork } from "./ConcernArtwork";

/*
 * 노출 수를 화면에 낼 **바닥값** (2026-09-07).
 *
 * ★ 손님 화면에 「이 문장을 1명이 받아 갔소」가 나갔습니다. 그 자리는
 *   사회적 증거로 두었는데, 1명은 증거가 아니라 **반대 증거**로 읽힙니다
 *   — "아무도 안 봤다". 같은 화면에서 어떤 단은 1명, 어떤 단은 12명이라
 *   그 차이도 그대로 드러났습니다.
 *
 * ★ 서버는 그대로 정직하게 셉니다(`repo.exposure`). 감추는 것은
 *   **그리는 자리**뿐이고, 지어내는 숫자는 없습니다. 공감률을 100건
 *   전까지 안 그리는 것과 같은 까닭입니다.
 */
const MIN_SEEN_TO_DRAW = 30;

function Agreement({ statementId }: { statementId: string }) {
  const [data, setData] = useState<
    { shown: boolean; rate?: number; total?: number; seen?: number } | null>(null);
  useEffect(() => {
    let alive = true;
    api.agreement(statementId).then((d) => alive && setData(d)).catch(() => {});
    return () => { alive = false; };
  }, [statementId]);

  if (!data) return null;

  // 응답 100건 미만 → 공감률은 안 그립니다 (숫자를 지어내지 않습니다).
  //
  // ★ 다만 그 자리를 **비워 두지도** 않습니다. 전에는 사회적 증거가
  //   0인 채로 결제 갈림길까지 갔습니다. 몇 번 나갔는지는 지어내지
  //   않고 낼 수 있습니다 — 정확도 주장이 아니라 사실 진술입니다.
  //   0이면 아무것도 안 그립니다.
  if (!data.shown || data.rate == null) {
    if (!data.seen || data.seen < MIN_SEEN_TO_DRAW) return null;
    return (
      <div className="agr seen">
        <span className="dot" />
        {/* ★ 마침표를 답니다. 없으면 이 줄이 아래 버튼 글자와 한
            덩이로 읽혀, 막을 끊는 마지막 줄이 예순 자가 넘습니다. */}
        <span>이 문장을 <b>{data.seen.toLocaleString()}명</b>이 받아 갔어요.</span>
      </div>
    );
  }
  return (
    <div className="agr">
      <span>이 문장에</span>
      <div className="bar"><i style={{ ["--w" as string]: `${data.rate}%` }} /></div>
      <b>{data.rate}%</b>
      <span>가 &quot;그렇다&quot; · {data.total?.toLocaleString()}명.</span>
    </div>
  );
}

export default function HookSegments({
  segments, chartId, lensId, concern, charName, onMiss, onDone,
}: {
  segments: HookSegment[];
  chartId: string;
  lensId: string;
  concern: string;
  charName: string;
  /** 「아니오」가 몇 번 나왔는지 알린다. 부모가 훅을 다시 받아 온다. */
  onMiss?: (misses: number) => void;
  onDone?: () => void;
}) {
  const maskedPreview = segments.length > 0 && segments.every(seg => (seg.reader_html ?? seg.html).includes('first-reading-teaser'));
  const completePreview = segments.some(seg => (seg.reader_html ?? seg.html).includes('data-complete-first-reading'));
  // Restore only responses to this exact set of rendered statements.
  const edition = segments.map(segment => segment.statement_id).join('|');
  const [restored] = useState(() => {
    const review = useSession.getState().hookReview;
    const answers = review?.chartId === chartId && review.concern === concern && review.lensId === lensId && review.edition === edition ? review.answers : {};
    const replies: Record<number,string> = {};
    let count=0, misses=0;
    for (const seg of segments) {
      if (!Object.prototype.hasOwnProperty.call(answers,seg.stage)) break;
      const answer=answers[seg.stage];
      replies[count]=answer===null ? (seg.response_kind === "continue" ? "다음 내용을 이어서 볼게요." : "이 예시는 판단하지 않고 넘어갈게요.") : answer ? seg.yes : seg.no;
      if (answer===false) misses++;
      count++;
    }
    return {count,misses,replies};
  });
  const [open, setOpen] = useState(Math.min(restored.count+1,segments.length));
  const [replies, setReplies] = useState<Record<number, string>>(restored.replies);
  const [misses, setMisses] = useState(restored.misses);
  const voted = useRef(new Set<number>(Object.keys(restored.replies).map(Number)));
  const notified = useRef(false);
  useEffect(() => {
    if (!notified.current && restored.count === segments.length) {
      notified.current=true;
      onDone?.();
    }
  }, [restored.count,segments.length,onDone]);
  const advanceTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const activeHeading = useRef<HTMLElement | null>(null);
  /*
   * ★ 답한 마디를 **접지 않습니다** (2026-09-16).
   *
   *   손님이 짚었습니다 — "맞습니다 하면 다음 정확한 위치로 이동해야
   *   하는데 문제가 있어."
   *
   *   재보니 이랬습니다. 「맞습니다」를 누르면 도령이 받아 줍니다 —
   *   그게 이 화면에서 손님이 값을 받는 유일한 순간입니다. 그런데
   *   0.66초 뒤에 다음 마디가 열리면서, 열린 마디는 **하나뿐**이라는
   *   규칙에 걸려 방금 답한 마디가 통째로 접혔습니다. 대꾸가 접힌
   *   상자 안으로 들어가 버립니다 (그려짐=false). 동시에 화면은 다음
   *   마디 머리로 뜁니다. 그러니 손님 눈에는 **누르자 글이 사라지고
   *   화면이 튀는** 것으로 보입니다.
   *
   *   열린 마디를 하나로 묶어 둔 까닭은 화면이 길어지지 않게 하려는
   *   것이었는데, 그 대가로 대화의 받아치는 쪽을 버렸습니다. 대화는
   *   주고받는 것이오 — 받은 말을 지우면 그건 대화가 아닙니다.
   *
   *   이제 **열린 것은 열린 채로** 둡니다. 접는 것은 손님이 하오.
   */
  /*
   * ★ 옮겨 가는 자리는 **대꾸**입니다.
   *
   *   전에는 새 마디의 머리로 갔습니다. 그러면 방금 받은 말이 화면
   *   위로 밀려 나가고, 손님은 읽지도 못한 대꾸를 지나쳐 다음 글
   *   앞에 섭니다. 대꾸를 맨 위에 놓으면 그 아래에 새 마디 머리가
   *   바로 따라옵니다 — 받고, 이어집니다.
   */
  const replyNode = useRef<HTMLElement | null>(null);
  /*
   * ★ 방금 답한 자리는 **셈으로 짚지 않습니다.**
   *
   *   전에는 `open-2` 로 뒤에서 세었습니다. 그런데 마지막 마디를
   *   답하면 `open` 이 마디 수를 넘어가 그 셈이 한 칸 어긋납니다 —
   *   다섯째를 답했는데 넷째의 대꾸로 갔습니다. 그러면 마지막 대꾸도
   *   못 읽고, 그 아래 「무료 해석 보기」 단추도 1.2화면 아래에 남아
   *   화면에 누를 것이 하나도 없습니다.
   *
   *   센 값이 아니라 **적어 둔 값**을 씁니다.
   */
  const [answered, setAnswered] = useState<number>(-1);
  useEffect(() => {
    if (answered < 0) return;
    activeHeading.current?.focus({preventScroll:true});
    const go = replyNode.current ?? activeHeading.current;
    go?.scrollIntoView({block:"start", behavior:"auto"});
  }, [answered, open]);
  useEffect(() => () => {if(advanceTimer.current) clearTimeout(advanceTimer.current);}, []);

  /*
   * 몇 단까지 열렸는지 남깁니다. 초반이 어디서 끊기는지 여기가 답합니다.
   * 훅 첫 단이 안 꽂히면 두 번째를 안 누릅니다 — 그걸 숫자로 봐야
   * 문장을 고칠지 순서를 고칠지 정할 수 있습니다.
   */
  useEffect(() => {
    if (maskedPreview) {
      return;
    }
    const i = Math.min(open, segments.length) - 1;
    if (i >= 0) track("hook_shown", "a7", { stage: i });
  }, [open, segments.length, maskedPreview]);

  /*
   * yes=true 그렇소 · yes=false 아니오 · yes=null **글쎄올시다**
   *
   * ★ 이분법이 두 가지를 망가뜨리고 있었습니다.
   *   ① 애매한 사람이 **거짓 '그렇소'** 를 눌러 공감률을 오염시켰습니다.
   *   ② 답을 안 하면 다음 단이 안 열려서, 판단을 미루고 싶은 손님이나
   *      스크롤로 훑고 싶은 손님에게는 **막다른 화면**이었습니다.
   *      그 자리가 훅의 첫 단이면 그대로 이탈입니다.
   *
   *   중립은 서버가 **노출로만** 셉니다 (answer 를 안 보냅니다).
   */
  // Spoken dialogue is reserved for the optional first greeting.

  const vote = async (i: number, yes: boolean | null) => {
    if (voted.current.has(i)) return;
    voted.current.add(i);
    const session = useSession.getState();
    const prev = session.hookReview;
    const same = prev?.chartId === chartId && prev.concern === concern && prev.lensId === lensId;
    // A rejection can replace an unread action. Keep answers only to the
    // unchanged statements; never discard them merely because a later one changed.
    const previousIds = same ? (prev.edition ?? '').split('|') : [];
    const retained = same ? Object.fromEntries(Object.entries(prev.answers).filter(([stage]) => {
      const index = segments.findIndex(segment => segment.stage === stage);
      return index >= 0 && previousIds[index] === segments[index].statement_id;
    })) : {};
    session.set({ hookReview: { chartId, concern, lensId, edition,
      answers: { ...retained, [segments[i].stage]: yes } } });
    track("hook_answer", "a7", { stage: i, yes: yes === null ? 2 : yes ? 1 : 0 });
    const seg = segments[i];
    const say = yes === null
      ? (seg.response_kind === "continue" ? "다음 내용을 이어서 볼게요." : "이 예시는 판단하지 않고 넘어갈게요.")
      : yes ? seg.yes : seg.no;
    setReplies((r) => ({ ...r, [i]: say }));

    if (yes === false) {
      const n = misses + 1;
      setMisses(n);
      onMiss?.(n);
    }
    // Recording feedback must not hold the next paragraph behind a slow request.
    advanceTimer.current = setTimeout(() => {
      setOpen((n) => Math.max(n, i + 2));
      setAnswered(i);
      if (i + 1 >= segments.length) onDone?.();
    }, 660);
    try {
      await api.feedback({
        statement_id: seg.statement_id, chart_id: chartId,
        answer: yes === null ? null : yes ? 1 : 0,
        stage: seg.stage, lens_id: lensId, concern,
      });
    } catch {
      /* 기록 실패가 읽기를 막아서는 안 된다 */
    }
  };

  const lens = LENS_BY_ID[lensId];
  const concernWord = CONCERNS.find((c) => c.id === concern)?.label ?? "";

  // Partial insights are visible at once. The withheld condition is not in this
  // response, the DOM or accessibility labels; the free report supplies it.
  if (maskedPreview) {
    return <CharacterSpeech lensId={lensId}>
      <div className={`first-reading-preview${completePreview?' concern-first-preview':''}`} aria-label={`${concernWord} 첫 풀이`}>
        {segments.map((seg,index)=><section className="first-reading-preview-card" key={seg.statement_id}
          onClick={event=>{if ((event.target as HTMLElement).closest('a')) track('hook_skip','a7',{stage:index});}}>
          <p className="conversion-kicker">{seg.label}</p>
            <ReadingExposure screen="a7" stage={index+1} endStage={index+4} legacyHook={index} identity={seg.statement_id}><div dangerouslySetInnerHTML={{__html:seg.reader_html ?? seg.html}} /></ReadingExposure>
        </section>)}
        {completePreview&&<SelfKnowledgeReading mode="first" html={segments[0].reader_html??segments[0].html}/>}
        <div className="teaser-free-promise"><strong>{completePreview?'내 상황에서 달라지는 답을 이어 읽으세요.':'여기서 끊은 답은, 다음 장에서 모두 풀어드립니다.'}</strong><p>{completePreview?'상황별 해석과 지금 해볼 한 가지까지 무료입니다. 답을 고르지 않고 먼저 읽어도 됩니다.':'내 사주의 해석과 이유 · 올해와 다음 대운 · 상세 사례 · 실제로 꺼낼 말까지.'}</p></div>
          <a className="btn" href="/pay?step=d0#free-core" onClick={()=>{try{sessionStorage.setItem('sd.first-read:'+chartId,'1');}catch{}track('hook_skip','a7');}}>내 상황에 맞는 풀이 이어 읽기 · 무료</a>
        <p className="entry-footnote">무료 풀이 0원 · 카드 등록 없이 읽어요.</p>
      </div>
    </CharacterSpeech>;
  }

  return (
    <CharacterSpeech lensId={lensId}>
      {restored.count > 0 && <p className="conversion-note" role="status">앞서 읽은 {restored.count}개 내용을 불러왔어요. {restored.count === segments.length ? "무료 요약으로 이어서 봐 주세요." : "남은 이야기부터 이어서 봐 주세요."}</p>}
      {/*
        ★ 새로 열린 마디만 읽어 줍니다.
          이미 읽은 마디를 다시 읽으면 손님이 아래로 내릴 때마다
          도령이 처음부터 다시 말합니다. 그리고 소리가 꺼져 있으면
          **청하지도** 않습니다 — 만드는 데 값이 나가는 자리입니다.
      */}
      {segments.slice(0, open).map((seg, i) => (
        <section className="hook-chapter" key={seg.statement_id}>
          <header className={i===0 ? "hook-initial-heading" : "hook-chapter-heading"} tabIndex={-1} ref={node => {if(i === Math.min(open,segments.length)-1) activeHeading.current=node;}}>
            {CONCERNS.some(c => c.id === concern) && <span className="hook-topic-thumb" aria-hidden="true"><ConcernArtwork concern={concern as (typeof CONCERNS)[number]["id"]} /></span>}
            <span>{i+1}. {seg.label || "입력한 반복 패턴"}</span>
          </header>
        <div className="blk in">
          {/* ★ 몇 번째 마디인지. 0단은 label 이 비어 있어서 손님이
              어디쯤 왔는지 알 길이 없었습니다. */}
          {/*
            ★ 마디마다 그 사람의 얼굴을 답니다.

              0단은 아픈 데를 찌르는 자리라 **짚는 얼굴**로 나갑니다.
              말만 세고 얼굴이 평온하면 그 말이 안 꽂힙니다.
              마지막 단은 마무리라 누그러뜨립니다.
          */}
          {lens && <ReadingSpeaker lensId={lensId} label="고른 고민을 살펴보고 있어요" soft={i >= segments.length - 1} />}
          {/*
            ★ 몇 번째인지 옆에 **무엇에 대한 말인지**를 답니다.

              머리말에 한 번 적어 두어도, 아래로 내려가면 그 말은 화면
              밖으로 나갑니다. 그때부터 손님은 다시 「이게 뭐에 대한
              거지」 가 됩니다. 마디마다 짧게 남깁니다.
          */}
          <div className="stepno">
            {i + 1} / {segments.length}
            {concernWord && <em> · {concernWord}</em>}
          </div>
          {/*
            ★ 0단만 근거가 본문 **아래**로 갑니다 (seg.source_below).
              전에는 0단에 근거가 아예 없었습니다 — 손님이 이 집에서
              처음 읽는 문장이 하필 근거 없는 문장이라, "근거 대는 집"
              이라는 자리가 가장 센 첫 문장에서 사라졌습니다.
              그렇다고 찌르기 **위**에 놓으면 첫 문장이 강의가 됩니다.
              그래서 자리만 옮깁니다: 찌르고, 그 아래에 무엇을 보고 한
              말인지 적습니다.
          */}
          {/* ★ 근거는 **그려야** 합니다 (2026-09-15).
              엔진이 어려운 말에 다는 풀이는 `<i class="gl">` 로 싸여
              옵니다. 글자로 꽂으면 손님 눈에 꺾쇠가 그대로 보입니다 —
              「상관<i class="gl">(하고 싶은 말을…)</i>이 둘」. */}
          <div dangerouslySetInnerHTML={{ __html: seg.reader_html ?? seg.html }} />
          {seg.source && (
            <details className="hook-evidence"><summary>이 해석은 어디서 나왔어요?</summary>
              <ServerText className="src" html={seg.source} />
            </details>
          )}
          {/* ★ 조건을 source 가 아니라 statement_id 로 바꿉니다.
              source 로 걸어 두면, 근거가 없는 단은 응답이 100건 쌓여도
              공감률이 **영영** 안 붙습니다. 실제로 0단이 그랬습니다. */}
          {seg.response_kind !== "continue" && seg.statement_id && <Agreement statementId={seg.statement_id} />}

          {replies[i] === undefined && seg.response_kind === "continue" ? (
            <div className="hook-next-actions">
              <button className="btn" onClick={() => vote(i, null)}>{i + 1 === segments.length ? "이 내용까지 읽었어요" : `${segments[i+1].label || "다음 질문"} · 이어서 읽기`}</button>
              {seg.stage === "portrait" && <a className="conversion-note" href="/?step=a5b">내 상황을 알려주고 읽기 · 선택</a>}
              {seg.stage==='0'&&<details className="reading-feedback"><summary>내 상황과 맞지 않는 설명이 있나요? · 선택</summary><p>맞는 설명을 찾기 위해 다른 경험을 떠올릴 필요는 없어요. 이 설명을 보류하고 이어서 읽을 수 있어요.</p><button className="btn gh" onClick={()=>vote(i,false)}>이 설명은 내 상황과 달라요</button></details>}
            </div>
          ) : replies[i] === undefined ? (
            <>
              {/* ★ 막을 끊는 마지막 줄. 없으면 근거 줄과 버튼 글자가
                  한 덩이로 읽혀 끝이 무뎌집니다. 그리고 이건 참인
                  말입니다 — 「아니오」 둘이면 2단이 축을 바꿉니다
                  (bank.TURN_AT). 누르는 것이 다음 단을 정하오. */}
              <p className="sm hookhint">{seg.question || "위 예시와 비슷한 일을 겪고 있나요?"}</p>
              <div className="vt">
                <button onClick={() => vote(i, true)}>비슷한 일이 있어요</button>
                <button onClick={() => vote(i, false)}>내 상황과 달라요</button>
              </div>
              {/* ★ 세 번째 길. 이게 없어서 애매한 사람이 거짓 '그렇소' 를
                  눌렀고, 아무것도 안 누르면 다음 단이 안 열렸습니다. */}
              <button className="lk vt3" onClick={() => vote(i, null)}>
                답하지 않고 계속 읽기
              </button>
            </>
          ) : (
            <div className="react on"
                 ref={node => {if(i === answered) replyNode.current=node;}}>
              {/*
                ★ 여기가 얼굴이 없던 자리입니다.

                  `<div className="say">` 를 직접 그리고 있어서, 얼굴을
                  다는 `<Say>` 를 안 거쳤습니다. 그래서 **훅에만** 얼굴이
                  없었습니다 — 손님이 「그렇소/아니오」를 다섯 번 누르며
                  가장 오래 머무는 자리이고, 결제 갈림길 바로 앞입니다.

                  표정도 갈립니다. 그렇다 하면 짚는 얼굴(cut), 아니라
                  하면 물러서는 얼굴(soft)입니다. 세 번 아니라 했는데
                  같은 얼굴로 계속 짚으면 그때 손님은 이게 녹음이라는
                  걸 압니다.
              */}
              <Say who={charName} lens={lensId}
                   mood={replies[i] && seg.no === replies[i] ? "soft" : "cut"}>
                {replies[i]}
              </Say>
              {/*
                ★ 다음 마디를 **이름으로** 부릅니다 (2026-09-10).

                  「더 있소」 는 예고가 아닙니다. 이름을 대야 손님이
                  무엇이 남았는지 알고 그걸 보러 갑니다 — 이 집이
                  연출 점수에서 「이름으로 예고」 를 세는 까닭입니다
                  (engine/dramaturgy.NAMED_NEXT). 여태 이름을 대고
                  있었는데 낫표를 안 둘러 자에도 안 걸리고 눈에도
                  덜 띄었습니다.
              */}
              {i < segments.length - 1 && <p className="hook-next">다음 내용 · 「{segments[i+1].label || "그 선택 뒤의 다른 면"}」.</p>}
            </div>
          )}
        </div>
        </section>
      ))}
    </CharacterSpeech>
  );
}
