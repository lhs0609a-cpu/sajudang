"use client";

/**
 * @screen s1 s2
 * S · 건너오다 — s1 받은 분석지 · s2 의심 풀기
 *
 * 링크를 받고 처음 들어온 사람이 보는 화면.
 * 이 사람은 우리를 모르고, 사주를 안 믿을 수도 있습니다.
 *
 * 순서를 지킵니다.
 *   ① 누가 보냈는지 먼저 밝힌다 (광고가 아니라 친구가 보낸 것)
 *   ② 친구의 것을 보여준다 (자랑이 아니라 근거가 붙은 글)
 *   ③ **의심을 먼저 꺼낸다** — 우리가 먼저 말한다
 *   ④ 그제야 권한다. 값은 묻지 않는다.
 *
 * ★ 이 화면에서 적중률·통계·과학 같은 말을 쓰지 않습니다.
 *   의심을 이기려고 거짓을 보태면 그 자리에서 끝납니다.
 */
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { strengthLabel, flowLabel } from "@/lib/reading-labels";
import Shell from "@/components/Shell";
import ServerText from "@/components/ServerText";
import ActOut from "@/components/ActOut";
import Scene from "@/components/scene/Scene";
import { Narration, Say } from "@/components/Narration";
import SinsalFigure from "@/components/scene/SinsalFigure";
import Doubts from "@/components/Doubts";
import { api, ApiError } from "@/lib/api";
import type { Shared } from "@shared/chart";
import SharedSentenceCard from '@/components/SharedSentenceCard';

const EL_WORD: Record<string, string> = {
  목: "나무", 화: "불", 토: "흙", 금: "쇠", 수: "물",
};

export default function SharedView({ token }: { token: string }) {

  const router = useRouter();

  const [d, setD] = useState<Shared | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .openShare(token)
      .then((r) => {
        if (!alive) return;
        setD(r);
        void api.countShareOpen(token).catch(() => {});
      })
      .catch((e) => {
        if (alive) setErr(e instanceof ApiError ? e.message : "링크를 열지 못했어요.");
      });
    return () => { alive = false; };
  }, [token]);

  if (err) {
    return (
      <Shell screen="s1" title="공유한 풀이를 찾지 못했습니다" legal>
        <Scene id="gate" className="hero" />
        <Say who="도령" lens="pungun">{err}</Say>
        <button className="btn mt" onClick={() => router.push("/")}>
          내 고민으로 무료 해석 시작하기
        </button>
      </Shell>
    );
  }
  if (!d) {
    return <Shell screen="s1" title="공유한 풀이 불러오기"><Narration lines={["공유한 풀이를 불러오고 있어요."]} /></Shell>;
  }

  const who = d.from_name || d.name;
  if(d.reveal==='sentence')return <SharedSentenceCard card={d}/>;

  return (
    /*
     * ★ 이 화면은 **한 번도 점수를 안 받고 있었습니다.**
     *
     *   `@screen s1 s2` 라 적혀 있어 화면 지도(screen_graph)는 32개를
     *   다 세는데, 연출 자(screenscan)는 `<Shell screen="…">` 선언을
     *   보고 잘라 냅니다. 여기에 그 선언이 없었고, 이 파일이 스캔
     *   목록(PAGES)에도 없었습니다. 그래서 스물일곱만 재고 있었습니다.
     *
     *   하필 여기는 **남이 보낸 링크로 처음 들어오는 자리**입니다
     *   (docs/15). 이 집을 처음 보는 사람이 가장 많이 서는 화면이
     *   점수 밖에 있었습니다.
     */
    <Shell screen="s1" title="공유한 풀이" legal>
      {/* editorial95:s1 */}
                        {/* ★ 이 집을 **처음 보는 사람**이 서는 자리요. 설명으로 열면
          그 자리에서 나갑니다. 지문으로 열고 한 줄로 짚습니다. */}
      <Narration lines={["이 사람에게 남은 문장, 당신에게는 어떤 풀이일까요?"]} />
      <Scene id="gate" className="hero" />
      <p className="sm">친구가 공유한 풀이의 일부요. <mark>생년월일은 싣지 않았어요.</mark> 실제 경험과 맞는지는 글을 보낸 사람에게 물어보세요.</p>
      {/*
        ★ 이 집을 **처음 보는 사람이 서는 화면**입니다. 그런데 분량이
          900자 자리에 720자였고, 비유 62 · 셀 수 있는 값 넷이었습니다.
          처음 온 사람에게 가장 낮은 화면을 내밀고 있었소.
      */}
      <p className="sm">사주는 태어난 해·달·날·시를 각각 두 글자로 옮겨 읽어요. 시간을 알면 <b>8글자</b>, 모르면 그 부분을 빼고 <b>6글자</b>만 사용해요.</p>
      <p className="sm">공유한 사람에게 맞는 풀이가 읽는 사람에게도 맞는다는 뜻은 아니에요. 내 출생 정보와 지금 궁금한 고민을 넣으면 무엇이 달라지는지 비교해 볼 수 있어요.</p>

      {/* ① 누가 보냈는가 */}
      {/*
        ★ 여기가 스물여덟 중 **꼴찌(45)** 였습니다. 그리고 하필
          이 집을 **처음 보는 사람**이 서는 자리입니다.

          여는 줄이 「보내셨소」로 시작해 콜드 오픈이 아니었고,
          받은 사람 얘기가 한 줄도 없었습니다. 남의 사주를 대신
          읽어 주는 화면이라 더 그랬습니다 — 이 종이의 주인은
          여기 없고, 보는 사람은 구경꾼이 됩니다.

          ★ 파는 말은 안 얹습니다. 유입 화면입니다 (docs/15) —
            적중률·과학·통계 같은 말은 이 집이 금지한 것입니다.
            적는 건 **이 화면이 이미 아는 것**뿐입니다.
      */}
      <Narration
        lines={
          who
            ? [`${who}님이 이 종이를 보내 왔어요.`,
               "공유한 해석을 확인할 수 있어요."]
            : ["누가 보냈는지는 적혀 있지 않아요.",
               "받은 종이만 여기 있어요."]
        }
      />
      <Say who="도령" lens="pungun">
        사주당 길잡이 풍운도령이에요. 이 화면은 누군가 공유한 사주 풀이이에요.
        지금 읽는 분의 출생 정보로 만든 풀이가 아니에요.
        <br />
        해석의 근거와 시각 미상 여부를 함께 확인해 주세요. 내 해석을 보고 싶다면 아래에서 새로 시작할 수 있어요.
      </Say>
      <span className="src">
        공유한 사람이 입력한 사주를 바탕으로 한 풀이예요. 출생 시간을 모르면 시간의 글자는 제외해요. 생년월일시와 출생 도시는 공유하지 않으며, 링크는 90일 뒤 만료됩니다.
      </span>

      {/* ② 친구의 것 */}
      <div className="card sumhead">
        <p className="sm">{who ? `${who}님의 사주` : "공유된 사주"}</p>
        <p className="gz">{d.day_gan} · {d.ilgan_name}</p>
        <p className="hl">{d.headline}</p>
        <div className="three">
          {/* ★ 서버 글은 그려야 하오 — 셋째 줄에 형광펜이 붙어 옵니다. */}
          {d.three_lines.map((l, i) => (
            <p key={i}><span className="n">{i + 1}</span><ServerText html={l} /></p>
          ))}
        </div>
        {d.pillars && (
          <div className="pillars sm">
            {d.pillars.map((p) => (
              <div className="p" key={p.label}>
                <span className="lb">{p.label}</span><b>{p.gz}</b>
              </div>
            ))}
            {d.hour_known === false && (
              <div className="p locked"><span className="lb">시주</span><b>◇◇</b></div>
            )}
          </div>
        )}
        <p className="sm">
          {strengthLabel(d.strength)} · {flowLabel(d.flow)}<br />계산값이 가장 작은 글자 종류: {EL_WORD[d.weak_el]}
        </p>
      </div>

      {/* 친구 함께 나온 글자 조합 — 길신부터 보여준다 */}
      {d.sinsal && d.sinsal.length > 0 && (
        <details className="blk in">
          <summary>{who ? who + "님의 글자 조합 더 보기" : "함께 나온 글자 조합 더 보기"}</summary>
          {[...d.sinsal]
            .sort((a, b) => (a.kind === "길신" ? -1 : 1) - (b.kind === "길신" ? -1 : 1))
            .map((x) => (
              <SinsalFigure key={x.key + x.at.join()} sinsalKey={x.key}
                            at={x.at} size={120} />
            ))}
        </details>
      )}

      <p className="sm">
        생년월일과 출생 지역은 이 링크에 담기지 않았어요.
        {who ? ` ${who}님이 무엇이 담기는지 보고 보내신 거예요.` : ""}
      </p>

      {/* ③ ★ 의심 풀기 — 우리가 먼저 꺼낸다.
          문장은 components/Doubts.tsx 에 한 벌만 두오. 전에는 이 화면
          안에 갇혀 있어서, 직접 들어온 사람은 한 번도 못 봤소. */}
      <Doubts first={0} />

      {/* 친구가 받은 단서까지 같이 보여준다 */}
      {d.caveats?.length > 0 && (
        <div className="caveat">
          <div className="lab">이 풀이로 알 수 없는 것</div>
          {d.caveats.map((c) => <p className="sm" key={c}>· {c}</p>)}
          <p className="sm" style={{ color: "var(--paper3)" }}>
            잘 맞는 부분만 골라 보여드리지 않아요.
            확인할 수 없는 내용도 함께 적었어요.
          </p>
        </div>
      )}

      {/* ④ 그제야 권한다 */}
      <div className="blk in">
        <Say who="도령" lens="pungun">
          {who ? `${who}님 것은 여기까지요.` : "받으신 것은 여기까지요."}
          <br />당신이 자꾸 같은 고민으로 돌아오는 이유는 무엇일까요? 내 사주와 지금의 상황으로 무료 풀이를 펼쳐보세요.
        </Say>
        {/*
          ★ 막이 그냥 끝나고 있었습니다. 남의 종이를 다 보고 나서
            버튼 둘이 나올 뿐이라, 「나도 해볼까」가 손님 머릿속에서
            혼자 서야 했소. 재촉이 아니라 **무엇이 다른지**를
            한 줄로 말하오 — 여기 있는 건 남의 글자입니다.
        */}
        <ActOut kind="남긴 물음" next="상담자 목록">
          이 페이지는 공유한 사람의 풀이예요.
          내 고민을 살펴보려면 내 출생 정보를 입력해 주세요.
        </ActOut>
        {/*
          ★ 열린 횟수가 **버튼 아래**에 있었습니다. 그건 고를 때
            보라고 있는 수인데, 다 고르고 난 자리에 놓여 있었소.
            누르기 전에 보이게 위로 올리오.
        */}
        <p className="sm" style={{ textAlign: "center", color: "var(--paper3)" }}>
          이 공유 페이지는 {d.views}번 열렸어요.
        </p>
        <button className="btn mt" onClick={() => router.push("/")}>
          내 고민에는 어떤 답일까 · 무료로 읽기
        </button>
        <button className="btn gh" onClick={() => router.push("/lobby")}>
          상담자 소개 보기
        </button>
      </div>
    
      </Shell>
  );
}
