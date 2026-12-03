"use client";
import CharacterSpeech from './CharacterSpeech';

/**
 * 이 캐릭터가 따로 받는 것 — 추가 입력.
 *
 * ★ 여기가 통째로 없었습니다.
 *   서버는 `needs_input` 으로 무엇이 필요한지 말하고 `/v1/report/choices`
 *   로 고를 것까지 내려보내는데, **화면이 그 둘을 하나도 안 썼습니다.**
 *   그래서 그 컷이 조용히 사라졌습니다 — 재보니 **51.3%** 입니다.
 *   값을 치른 사람도 잃습니다. 무엇을 잃는지도 모른 채로.
 *
 * ★ 저장하지 않습니다.
 *   여기서 받은 것은 리포트 요청에 실어 보내고 그걸로 끝입니다.
 *   특히 상대 사주는 **제3자의 생년월일**이라 본인 동의가 없습니다.
 *   계산하고 버립니다. (engine/extras.py · docs/11)
 *
 * ★ 얼굴 사진은 여기 없습니다. 생체인식정보라 받지 않습니다.
 */
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import ChoiceGrid from "./ChoiceGrid";

type Choice = { id: string; label: string; image?: string };
type Choices = {
  situation: Choice[];
  stance: Choice[];
  blood: string[];
  image: Choice[];
  cards: Choice[];
  /* 만남 — 누구랑 · 어떻게. 자유 입력은 안 받습니다. */
  meet_who: Choice[];
  meet_how: Choice[];
};

const TITLE: Record<string, string> = {
  blood: "혈액형 선택하기",
  image: "마음에 남는 그림 하나를 골라 주세요",
  cards: "카드 3장을 골라 주세요",
  context: "지금 어떤 상황인가요?",
  partner: "상대방의 생년월일을 알고 있나요?",
  meet: "누구 일이에요? 어떻게 만나셨어요?",
};

const WHY: Record<string, string> = {
  blood: "선택하지 않아도 돼요. 혈액형으로 성격이나 궁합을 판단하지 않아요.",
  image: "고른 그림을 현재 고민을 돌아보는 질문의 참고로 써요. 성격이나 미래를 알아내는 검사는 아니에요.",
  cards: "고른 카드와 순서를 확인해요. 카드로 실제 사건이나 결과를 예측하지 않아요.",
  context: "직접 고른 답을 풀이의 참고로 사용해요.",
  partner: "상대의 출생 글자와 맞대 봐요. 적으신 것은 남기지 않아요.",
  /*
   * ★ 맞히는 것이 아니라 **대 보는 것**이라고 적소.
   *   여덟 글자로 만난 경위를 뽑을 수는 없습니다. 다만 짝을 보는
   *   글자가 어느 궁에 앉았는지는 이미 셈이 끝나 있어, 적으신 결과
   *   겹치는지 어긋나는지를 볼 수 있습니다 — 넉 자를 대 보는 것과
   *   같은 구조입니다.
   */
  meet: "직접 알려 준 만남의 상황을 참고해요. 이 추가 답변은 보관하지 않아요.",
};

export default function ExtraAsk({
  need, onSubmit, busy,
}: {
  need: string;
  onSubmit: (extras: Record<string, unknown>) => void;
  busy?: boolean;
}) {
  const [ch, setCh] = useState<Choices | null>(null);
  const [pick, setPick] = useState<string | null>(null);
  const [picks, setPicks] = useState<string[]>([]);
  const [stance, setStance] = useState<string | null>(null);
  const [months, setMonths] = useState("");
  const [who, setWho] = useState<string | null>(null);
  const [how, setHow] = useState<string | null>(null);
  const [p, setP] = useState({ year: "", month: "", day: "", sex: "F" });

  const [chErr, setChErr] = useState(false);
  const [tryAt, setTryAt] = useState(0);

  useEffect(() => {
    let alive = true;
    setChErr(false);
    api.reportChoices()
      .then((c) => alive && setCh(c as Choices))
      /*
       * ★ 여기서 실패를 통째로 삼키고 있었습니다 — `.catch(() => {})`.
       *   고를 것을 못 받으면 `ch` 가 영영 null 이라 손님은
       *   「고를 것을 펴는 중이오…」 를 **끝없이** 봅니다. 오류도
       *   없고 다시 할 길도 없습니다. 값을 치른 사람일 수 있습니다.
       */
      .catch(() => alive && setChErr(true));
    return () => { alive = false; };
  }, [tryAt]);

  if (chErr && !ch) {
    return (
      <div className="ask blk">
        <p className="sm">추가 질문을 불러오지 못했어요. 아래 버튼으로 다시 시도해 주세요.</p>
        <button className="btn gh mt" onClick={() => setTryAt((n) => n + 1)}>
          다시 펴 보겠습니다
        </button>
      </div>
    );
  }
  if (!ch) return <p className="sm">고를 것을 펴는 중이에요…</p>;

  const togglePick = (id: string) =>
    setPicks((v) => v.includes(id) ? v.filter((x) => x !== id)
                                   : v.length >= 3 ? v : [...v, id]);

  let body: React.ReactNode = null;
  let ready = false;
  let build: () => Record<string, unknown> = () => ({});

  if (need === "meet") {
    /*
     * ★ 정해진 칸으로만 받습니다.
     *   자유 입력은 개인정보가 섞이고 가드를 우회합니다 (CLAUDE.md).
     *   그래서 「누구랑」 넷 · 「어떻게」 여섯 중에서 고릅니다.
     *
     * ★ 상대의 이름도 생년월일도 안 받습니다. 여기서 받는 것은
     *   **그대와 그 자리의 결**뿐입니다.
     */
    ready = !!who && !!how;
    build = () => ({ meet: { who, how } });
    body = (
      <>
        <p className="pickme">누구 일인지 하나 골라 주세요.</p>
        <div className="og c2">
          {ch.meet_who.map((x) => (
            <button key={x.id} className={`op ${who === x.id ? "on" : ""}`}
                    onClick={() => setWho(x.id)}>{x.label}</button>
          ))}
        </div>
        <p className="pickme mt">어떻게 만났나요?</p>
        <div className="og c2">
          {ch.meet_how.map((x) => (
            <button key={x.id} className={`op ${how === x.id ? "on" : ""}`}
                    onClick={() => setHow(x.id)}>{x.label}</button>
          ))}
        </div>
        {/*
          ★ 재회는 판정하지 않습니다 (docs/11). 고르기 전에 미리
            말해 둡니다 — 기대를 심어 놓고 안 주는 것이 더 나쁩니다.
        */}
        {who === "past" && (
          <p className="sm mt">
            다시 될지 안 될지는 <b>말하지 않아요</b>. 그건 이 집이 안 하는
            일이에요. 지금 무엇이 남았는지만 봐요.
          </p>
        )}
      </>
    );
  } else if (need === "blood") {
    ready = !!pick;
    build = () => ({ blood: { type: pick } });
    body = (
      <div className="og" style={{ gridTemplateColumns: "repeat(4,1fr)" }}>
        {ch.blood.map((b) => (
          <button key={b} className={`op ${pick === b ? "on" : ""}`}
                  style={{ textAlign: "center" }} onClick={() => setPick(b)}>
            {b}
          </button>
        ))}
      </div>
    );
  } else if (need === "image") {
    ready = !!pick;
    build = () => ({ image: { pick } });
    body = (
      <ChoiceGrid label="그림 선택" choices={ch.image} selected={pick ? [pick] : []}
        onPick={setPick} disabled={busy} />
    );
  } else if (need === "cards") {
    ready = picks.length === 3;
    build = () => ({ cards: { picks } });
    body = (
      <>
        <ChoiceGrid label="패 석 장 선택" choices={ch.cards} selected={picks}
          onPick={togglePick} disabled={busy} ordered concealed limit={3} />
        <p className="sm">{picks.length} / 3</p>
      </>
    );
  } else if (need === "context") {
    ready = !!pick && !!stance;
    build = () => ({
      context: { situation: pick, stance,
                 months: months === "" ? 0 : Number(months) },
    });
    body = (
      <>
        <ChoiceGrid label="현재 상황" choices={ch.situation} selected={pick ? [pick] : []}
          onPick={setPick} disabled={busy} />
        <p className="sm mt">현재 어떻게 대응하고 있나요?</p>
        <div className="og" style={{ gridTemplateColumns: "repeat(3,1fr)" }}>
          {ch.stance.map((x) => (
            <button key={x.id} className={`op ${stance === x.id ? "on" : ""}`}
                    style={{ textAlign: "center" }}
                    onClick={() => setStance(x.id)}>{x.label}</button>
          ))}
        </div>
        <p className="sm mt">그리 된 지 몇 달이에요? (모르면 비워 두세요)</p>
        <input className="fld" inputMode="numeric" maxLength={3} placeholder="0"
               value={months}
               onChange={(e) => setMonths(e.target.value.replace(/[^0-9]/g, ""))} />
      </>
    );
  } else if (need === "partner") {
    const n = (v: string) => v.replace(/[^0-9]/g, "");
    ready = p.year.length === 4 && !!p.month && !!p.day;
    build = () => ({
      partner: {
        year: Number(p.year), month: Number(p.month), day: Number(p.day),
        sex: p.sex, hour_known: false,
      },
    });
    body = (
      <>
        <div className="f3">
          <div><label>년</label>
            <input className="fld" inputMode="numeric" maxLength={4} placeholder="1993"
                   value={p.year} onChange={(e) => setP({ ...p, year: n(e.target.value) })} /></div>
          <div><label>월</label>
            <input className="fld" inputMode="numeric" maxLength={2} placeholder="5"
                   value={p.month} onChange={(e) => setP({ ...p, month: n(e.target.value) })} /></div>
          <div><label>일</label>
            <input className="fld" inputMode="numeric" maxLength={2} placeholder="15"
                   value={p.day} onChange={(e) => setP({ ...p, day: n(e.target.value) })} /></div>
        </div>
        <div className="og c2 mt">
          {([["F", "여인"], ["M", "사내"]] as const).map(([v, l]) => (
            <button key={v} className={`op ${p.sex === v ? "on" : ""}`}
                    style={{ textAlign: "center" }}
                    onClick={() => setP({ ...p, sex: v })}>{l}</button>
          ))}
        </div>
        <p className="sm mt">
          때는 안 물어요 — 모르는 걸 채우지 않아요. 적으신 것은 <b>남기지 않아요.</b>
        </p>
      </>
    );
  } else {
    return null;
  }

  return (
    <CharacterSpeech><div className="ask blk in">
      <div className="lab">{TITLE[need] ?? "한 가지를 더 물어요"}</div>
      <p className="sm">{WHY[need] ?? ""}</p>
      {body}
      <button className="btn mt" disabled={!ready || busy}
              onClick={() => onSubmit(build())}>
        {busy ? "다시 펴는 중입니다" : "이 내용으로 풀이 보기"}
      </button>
      <p className="sm">
        안 적으셔도 돼요. 그 자리 하나만 접히고 나머지는 그대로 있어요.
      </p>
    </div></CharacterSpeech>
  );
}
