"use client";

/**
 * 에셋 프롬프트 모달 — 장면·신살 인물을 클릭하면 뜬다.
 *
 * 참조 구현체의 showScn() 을 옮긴 것입니다. 프롬프트 원문은
 * reference/sajudang.html 에서 그대로 뽑아 public/asset-prompts.json 에
 * 넣었습니다. 손으로 옮기면 어긋나므로 추출해서 씁니다.
 *
 * 제작 순서 (docs/10 §1)
 *   ① 제미나이로 시작 이미지 1장
 *   ② 힉스필드 업로드 → 모션 프롬프트 + 프리셋
 *   ③ webm(VP9) + mp4(H.264) + poster.jpg
 *   ④ /scene/{id}/ 또는 /sinsal/{key}/ 에 배치
 *
 * ★ 영상 앵커(ANIMBASE)가 빠지면 3초 안에 얼굴이 사진처럼 변합니다.
 *   모션 프롬프트에 이미 붙어 있으니 통째로 복사하세요.
 */
import {
  Bundle, PromptEntry, dirOf, entryOf, imagePrompt, loadPrompts,
} from "@/lib/prompts";
export type { PromptEntry };
import { useEffect, useState } from "react";
import { seasonOf, useSession } from "@/lib/store";

const SEASON_KO: Record<string, string> = {
  spring: "봄 · 벚꽃", summer: "여름 · 능소화",
  autumn: "가을 · 국화", winter: "겨울 · 매화",
};

const PRESET_COLOR: Record<string, string> = {
  "Dolly In": "var(--gold)",
  "Dolly Right": "var(--gold)",
  Static: "var(--teal)",
};

function Block({ n, label, text, dir }: {
  n: string; label: string; text: string; dir?: string;
}) {
  const [copied, setCopied] = useState(false);
  return (
    <>
      <div className="pl">
        <span>{n} {label}</span>
        <button onClick={() => {
          void navigator.clipboard?.writeText(text);
          setCopied(true);
          setTimeout(() => setCopied(false), 1600);
        }}>
          {copied ? "복사했어요" : "복사"}
        </button>
      </div>
      {dir && <div className="pdir">{dir}</div>}
      <pre>{text}</pre>
    </>
  );
}

export default function PromptModal({
  kind, id, onClose,
}: {
  kind: "scene" | "figure" | "char";
  id: string;
  onClose: () => void;
}) {
  const [data, setData] = useState<Bundle | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const override = useSession((st) => st.seasonOverride);
  const season = override ?? seasonOf();

  useEffect(() => {
    let alive = true;
    loadPrompts()
      .then((d) => { if (alive) setData(d); })
      .catch(() => { if (alive) setErr("프롬프트를 불러오지 못했어요."); });
    return () => { alive = false; };
  }, []);

  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", esc);
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", esc);
      document.body.style.overflow = "";
    };
  }, [onClose]);

  const e = entryOf(data, kind, id) ?? null;

  /*
   * 계절을 타는 장면(대문)이라도 **만드는 것은 한 장**입니다.
   * 그래서 폴더는 기본 폴더를 알려 줍니다. 계절 폴더는 나중에 계절판을
   * 넣고 싶어졌을 때만 쓰는 자리이고, 넣으면 앱이 그걸 먼저 씁니다.
   * 지금 보고 있는 계절의 그림을 보여 주니 레일에서 계절을 바꿔 가며
   * 마음에 드는 한 장을 고르면 됩니다.
   */
  const seasonal = kind === "scene" && !!e?.seasonal;
  const image = seasonal ? (e?.seasons?.[season] ?? e?.image) : e?.image;
  /*
   * ★ 복사되는 글에 **공통 규칙을 붙여서** 냅니다.
   *
   *   전에는 규칙이 어디에도 없었습니다 — 쉰여덟 장 중 워터마크를
   *   막는 줄이 **하나도** 없었고, 가장자리를 비우라는 줄은 여섯
   *   장에만 있었습니다. 그림을 맡기는 사람은 카드 하나를 복사해
   *   붙일 뿐이니, 규칙은 그 복사되는 글 안에 있어야 합니다.
   *
   *   장면마다 다른 몫(무채색·루프 이음새·글 얹히는 자리)은 그
   *   장면일 때만 붙습니다.
   */
  const fullImage = imagePrompt(data, kind, id, season);
  const dir = dirOf(kind, id);

  return (
    <div className="pmod on" onClick={onClose}>
      <div className="pmodin" onClick={(ev) => ev.stopPropagation()}>
        <button className="x" onClick={onClose}>닫기 ✕</button>

        {err && <p className="sm">{err}</p>}
        {!data && !err && <p className="sm">프롬프트를 펴는 중이에요…</p>}

        {e && (
          <>
            <h3>{e.title}</h3>
            <div className="m1">
              {dir} · 힉스필드 단일 파이프라인
              {e.who ? " · " + e.who : ""}
            </div>

            <div className="sp">
              <span style={{ color: PRESET_COLOR[e.preset] ?? "var(--teal)",
                             borderColor: "currentColor" }}>
                {e.preset}
              </span>
              {/*
                ★ 시키는 비율은 `ratio` 가 아니라 `spec[0]` 이오.

                  `ratio` 는 2026-09-01 부터 **보여 주는 상자**입니다
                  (manifest.SceneSpec.box 주석). 장면 원본은 전부 9:16
                  인데 여기서 상자를 찍는 바람에, 이 창은 hall 을 보면서
                  「16:9」 라고 시키고 있었습니다. 발주서가 틀린 비율을
                  가리키면 그린 사람이 그 비율로 그립니다 — 시트(
                  tools/prompt_sheet.js)는 이미 고쳤는데 창만 남았습니다.
              */}
              <span>{e.spec?.[0] ?? e.ratio}</span>
              <span>{e.duration}</span>
              {e.loop && <span style={{ color: "var(--teal)" }}>seamless loop</span>}
              {e.tint && <span style={{ color: "var(--lav)" }}>무채색 · 앱에서 착색</span>}
              {e.still && <span style={{ color: "var(--rose)" }}>PNG 병행</span>}
            </div>

            <div className="hint" style={{ borderColor: "var(--teal)" }}>
              <b>제작 순서</b><br />
              {kind === "figure" ? (
                <>
                  ① 제미나이로 그림 1장 (3:4 세로)<br />
                  ② <b>{dir}</b> 에 <code>figure.png</code> 로 넣으면 코드
                  수정 없이 교체돼요<br />
                  <span style={{ opacity: .7 }}>
                    인물은 움직이지 않아요 — 글 옆에 서 있는 초상이라
                    스물여섯이 한꺼번에 움직이면 글을 못 읽어요.
                  </span>
                </>
              ) : (
                <>
                  ① 제미나이로 시작 이미지 1장<br />
                  ② 힉스필드 업로드 → 아래 ② 프롬프트 + 프리셋 <b>{e.preset}</b><br />
                  ③ webm(VP9) + mp4(H.264) + poster.jpg<br />
                  ④ <b>{dir}</b> 에 배치하면 코드 수정 없이 교체돼요
                </>
              )}
            </div>

            {seasonal && (
              <div className="hint" style={{ borderColor: "var(--teal)" }}>
                <b>한 장이면 돼요.</b> 이 그림이 사계절 내내 나와요.<br />
                지금 보이는 것은 <b>{SEASON_KO[season] ?? season}</b> 이고,
                레일에서 계절을 바꾸면 다른 꽃으로 갈아 보실 수 있어요.
                마음에 드는 걸로 한 장만 골라 주세요.<br />
                <span style={{ opacity: 0.7 }}>
                  나중에 계절마다 다르게 하고 싶어지면
                  <code> /scene/{id}/{"{계절}"}/ </code>
                  에 넣기만 하면 그때부터 그게 우선해요.
                </span>
              </div>
            )}
            {/*
              ★ 이 그림이 그 화면에서 어떻게 걸리는지 **먼저** 말합니다.
                원본은 9:16 인데 인라인은 4:3 으로 잘라 쓰므로 세로의
                42%만 보입니다. 그리기 전에 알아야 하는 것입니다.
            */}
            {e.use && (
              <div className="hint" style={{ borderColor: "var(--teal)" }}>
                <b>이 화면에서 이렇게 걸려요</b><br />
                <span dangerouslySetInnerHTML={{
                  __html: e.use.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>") }} />
              </div>
            )}
            {fullImage && (
              <Block
                n="①"
                label={seasonal
                  ? `시작 이미지 · 제미나이 · ${SEASON_KO[season] ?? season}`
                  : "시작 이미지 · 제미나이"}
                text={fullImage}
                dir="공통 촬영 규칙이 붙어 있어요. 통째로 복사하세요 — 빼면 글자·워터마크가 섞여 나와요." />
            )}
            {/*
              ★ 신살 인물은 **그림 한 장**이면 됩니다 (2026-09-03).

                장면은 배경이라 움직여야 화면이 삽니다. 그런데 신살
                인물은 글 옆에 서 있는 초상이라, 스물여섯 자리에서
                동시에 움직이면 글을 읽을 수가 없습니다. 손님이
                「애니메이션은 필요 없다」 고 못박았습니다.

                프롬프트를 지우지는 않습니다 — 나중에 쓸 수 있게 묶음에
                그대로 두고, **주문서에서만 감춥니다.**
            */}
            {/*
              ★ 표정 둘 — 같은 사람, 눈과 입만 바꾼 것.
                훅 0단은 아픈 데를 짚는 자리이고 만류 문구는 달래는
                자리인데, 얼굴 한 장으로 둘 다 하면 둘 다 힘을 잃습니다.
            */}
            {kind === "char" && e.moods && Object.entries(e.moods).map(
              ([k, m]) => (
                <Block key={k} n="①" label={`표정 · ${m.ko} 얼굴 · 제미나이`}
                       text={m.image}
                       dir={`위 ① 과 같은 사람이에요. 머리·옷·빛은 그대로 두고 눈과 입만 바꿔 주세요. ${m.file} 로 두세요.`} />
              ))}
            {e.motion && kind !== "figure" && (
              <Block n="②" label="모션 · 힉스필드" text={e.motion}
                     dir="영상 앵커가 붙어 있어요. 통째로 복사하세요 — 빼면 3초 안에 얼굴이 사진처럼 변해요." />
            )}
            {/* ★ 첫 대면 인사 — 코드에는 자리가 있는데 명령어가 없었습니다. */}
            {kind === "char" && e.greet && (
              <Block n="③" label="첫 대면 인사 · 힉스필드" text={e.greet}
                     dir="한 번만 돌아요. 끝이 ① 그림과 같아야 도는 초상으로 넘어갈 때 안 튀어요. greet.webm · greet.mp4 · greet.webp 로 두세요." />
            )}
            {e.tint && data && (
              <Block n="③" label="착색 · CSS" text={data.TINT} />
            )}

            {e.note && (
              <div className="hint"
                   dangerouslySetInnerHTML={{ __html: e.note }} />
            )}
            {e.hint && (
              <div className="hint" style={{ borderColor: "var(--gold)" }}
                   dangerouslySetInnerHTML={{ __html: e.hint }} />
            )}
          </>
        )}
      </div>
    </div>
  );
}
