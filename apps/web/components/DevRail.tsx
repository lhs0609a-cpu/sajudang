"use client";

/**
 * 관리자 레일 — 참조 구현체(reference/sajudang.html)의 좌측 레일을 옮긴 것.
 *
 * 전체 화면을 한 자리에서 오가며 플로우를 확인하고 고치는 용도입니다.
 *
 * ★ 켜고 끄기
 *      ?admin=1   켬 (브라우저에 기억됨)
 *      ?admin=0   끔 (레일 머리의 [숨기기] 와 같습니다)
 *
 *   기본값은 빌드가 정합니다 — NEXT_PUBLIC_ADMIN_DEFAULT.
 *   기본은 꺼짐입니다. 검토용 빌드에서만 값을 1로 명시하거나
 *   ?admin=1로 켭니다. 사용자가 직접 정한 선택은 유지합니다.
 *   docs/08 §5 — 좌측 개발 레일은 프로덕션 화면이 아닙니다.
 *
 * ★ 여기서 하는 일은 전부 **화면 확인용**입니다.
 *   계산은 그대로 서버(/v1/chart)가 합니다. 레일이 값을 지어내지 않습니다.
 */
import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { API_BASE, api, ApiError } from "@/lib/api";
import { LENSES } from "@/lib/lenses";
import {
  CONCERNS, SCREEN_GROUPS, seasonOf, useSession,
  type Concern, type Season,
} from "@/lib/store";

const GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"];
const CITIES = ["서울", "인천", "대전", "대구", "부산", "광주", "제주"];
const AXIS4 = [
  "INTJ", "INTP", "ENTJ", "ENTP", "INFJ", "INFP", "ENFJ", "ENFP",
  "ISTJ", "ISFJ", "ESTJ", "ESFJ", "ISTP", "ISFP", "ESTP", "ESFP",
];
const SEASONS: { k: Season; label: string }[] = [
  { k: "spring", label: "봄 벚꽃" },
  { k: "summer", label: "여름 능소화" },
  { k: "autumn", label: "가을 국화" },
  { k: "winter", label: "겨울 매화" },
];

/*
 * 출시 전 기본 켜짐. 출시할 때 Vercel 환경변수에 0 을 넣으면 꺼집니다.
 * 값을 안 주면 켜짐입니다 — 아직 출시 전이기 때문입니다.
 */
const ADMIN_DEFAULT = process.env.NEXT_PUBLIC_ADMIN_DEFAULT === "1";

const EL = { 목: "나무", 화: "불", 토: "흙", 금: "쇠", 수: "물" } as Record<string, string>;

/*
 * 이 화면의 연출 점수 — 여섯 축.
 *
 * ★ 손님이 시킨 것 (2026-09-02 · 09-03, 두 번)
 *
 *   "미드처럼 다음 무조건 보게 만들고, 팩폭하고, 감성적으로 눈물이 핑
 *   돌게 하고, 명확하고, 쉽게 설명하고, 비유로 설명하고, 이런 거 점수로
 *   만들어서 **각 페이지마다 몇 점인지 띄어놓으라고** 했잖아.
 *   **수정해도 점수가 연동되게끔.**"
 *
 * ★ 여태 어디 있었나 — `/admin` 안에만 있었습니다.
 *
 *   화면을 고치는 사람은 그 화면을 **보면서** 고칩니다. 점수를 보려면
 *   다른 주소로 옮겨 가서 표를 찾아 그 줄을 눈으로 짚어야 했습니다.
 *   그러면 안 봅니다. 보는 자리에 있어야 봅니다.
 *
 * ★ 연동 — 지어낸 값이 아닙니다.
 *
 *   서버가 **지금 나가는 글**을 그 자리에서 다시 읽어 셉니다
 *   (`engine/screenscan` 이 화면 파일과 엔진 글을 함께 봅니다).
 *   글을 고치고 새로 고치면 숫자가 따라 움직입니다. 캐시를 안 겁니다.
 */
const AX: [keyof ScreenScore, string, string][] = [
  ["pull", "당김", "다음 화가 보고 싶은가"],
  ["bite", "팩폭", "틀릴 수 있는 말을 하는가"],
  ["heart", "울림", "눈물이 핑 도는가"],
  ["clear", "명확", "무엇을 보고 한 말인지"],
  ["plain", "쉬움", "어려운 말을 푸는가"],
  ["figure", "비유", "그림이 그려지는가"],
  // ★ 앞의 여섯은 무슨 말을 했는지를, 이 둘은 그 말이 화면 폭에
  //    어떻게 앉는지를 봅니다 (engine/typo.py).
  ["measure", "줄길이", "한 줄이 눈에 편한가"],
  ["pace", "읽기속도", "한 번에 얼마나 쏟는가"],
  // ★ 아홉째. 앞의 여덟이 다 좋은데도 무겁게 읽히는 자리를 봅니다 —
  //    a1 은 253자로 가장 짧은데 굵은 글씨가 일곱이었습니다.
  ["mark", "강조", "어디부터 보라고 정해 주는가"],
];

interface ScreenScore {
  id: string; title: string; total: number;
  pull: number; bite: number; heart: number;
  clear: number; plain: number; figure: number;
  measure: number; pace: number; mark: number; secs: number;
  missing: string[];
}

function RailScore({ screen }: { screen: string | null }) {
  const [row, setRow] = useState<ScreenScore | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [n, setN] = useState(0);

  useEffect(() => {
    if (!screen) { setRow(null); return; }
    let alive = true;
    let key = "";
    let tok = "";
    try {
      key = localStorage.getItem("sd.adminkey") ?? "";
      /*
       * ★ 주인 자리에서 아이디로 들어왔으면 그 쪽지를 그대로 씁니다.
       *
       *   레일은 열쇠(FUNNEL_KEY)만 보고 있었습니다. 그런데 사람은
       *   이제 아이디·비밀번호로 들어옵니다 — 로그인해 두고도 레일에는
       *   「점수를 못 가져왔소」 가 떴습니다. 문이 둘이면 두 문을 다
       *   봐야 합니다 (keyguard.require_admin).
       */
      tok = localStorage.getItem("sd.admintoken") ?? "";
    } catch { /* */ }
    /*
     * ★ 개발에서는 열쇠 없이도 점수가 뜹니다.
     *
     *   영업 정보 문은 열쇠 뒤에 있어야 맞습니다(keyguard). 그런데 그
     *   문에 **연출 점수도 같이** 있어서, 화면을 고치는 사람이 점수를
     *   보려면 먼저 열쇠부터 넣어야 했습니다. 로컬 API 일 때만
     *   dev.ps1 api 가 다는 임시 열쇠를 씁니다.
     *   배포본은 API 주소가 로컬이 아니라 이 줄이 안 닿습니다.
     */
    if (!key && !tok && /^https?:\/\/(localhost|127\.0\.0\.1)/.test(API_BASE)) {
      key = "dev";
    }
    if (!key && !tok) { setErr("관리자에서 들어와 주세요"); return; }
    setErr(null);
    const h: Record<string, string> = {};
    if (tok) h["x-admin-token"] = tok;
    if (key) h["x-funnel-key"] = key;
    fetch(`${API_BASE}/v1/admin/screens`, { headers: h })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d) => {
        if (!alive) return;
        /*
         * ★ 배포본은 화면 소스가 없어 못 잽니다. 그때 숫자를 그리면
         *   반쪽 점수가 멀쩡한 점수처럼 보입니다 (screenscan.has_source).
         */
        if (d.summary && d.summary.has_source === false) {
          setRow(null);
          setErr("이 서버는 못 재요 (로컬에서 보세요)");
          return;
        }
        const got = (d.screens as ScreenScore[]).find((x) => x.id === screen);
        setRow(got ?? null);
        if (!got) setErr("이 화면은 아직 안 재요");
      })
      /*
       * ★ 「못 가져왔소」 한 줄은 무엇을 해야 할지 안 알려 줍니다.
       *   서버가 안 떠 있는 것인지 문이 안 열린 것인지 갈라 적습니다.
       */
      .catch((e) => alive && setErr(
        String(e.message) === "401" ? "문이 안 열려요 — 관리자에서 들어와 주세요"
          : String(e.message) === "503" ? "주인 문이 아직 안 걸렸어요"
          : "API 가 안 떠 있어요 (.\\dev.ps1 api)"));
    return () => { alive = false; };
  }, [screen, n]);

  if (!screen) return null;
  return (
    <>
      <span className="gh">
        연출 점수 · {screen}
        <button className="lnk rescore" onClick={() => setN(n + 1)}>다시</button>
      </span>
      {err === "열쇠" ? (
        <p className="sm">
          검사 결과는 <Link href="/admin">관리자 화면</Link>에서 로그인한 뒤 볼 수 있어요.
        </p>
      ) : !row ? (
        <p className="sm">{err ?? "재는 중…"}</p>
      ) : (
        <>
          <div className="rsc">
            {AX.map(([k, label, why]) => {
              const v = row[k] as number;
              return (
                <div key={k} className={v >= 80 ? "ok" : v >= 60 ? "mid" : "bad"}
                     title={why}>
                  <b>{v}</b><span>{label}</span>
                </div>
              );
            })}
            <div className={"tot " + (row.total >= 80 ? "ok"
              : row.total >= 60 ? "mid" : "bad")}>
              <b>{row.total}</b><span>합</span>
            </div>
          </div>
          {/* 점수만 보이면 무엇을 고칠지 모릅니다. 모자란 것을 그대로 냅니다. */}
          {row.missing.length > 0 && (
            <ul className="rmiss">
              {row.missing.slice(0, 6).map((m) => <li key={m}>{m}</li>)}
            </ul>
          )}
        </>
      )}
    </>
  );
}

export default function DevRail() {
  const s = useSession();
  const router = useRouter();
  const path = usePathname();
  const params = useSearchParams();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [open, setOpen] = useState(true);
  const [search, setSearch] = useState("");
  const [hash, setHash] = useState("");

  useEffect(() => {
    const sync = () => setHash(window.location.hash);
    sync();
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, [path, params]);

  useEffect(() => {
    document.body.classList.toggle("has-rail-closed", s.admin && !open);
    return () => document.body.classList.remove("has-rail-closed");
  }, [s.admin, open]);

  const afterNavigate = () => {
    if (window.matchMedia("(max-width: 900px)").matches) setOpen(false);
  };
  const go = (href: string) => { setHash(new URL(href, window.location.origin).hash); router.push(href); afterNavigate(); };
  const leaveAdmin = () => {
    s.set({ admin: false, adminSet: true });
    const next = new URLSearchParams(params.toString());
    next.delete("admin");
    router.replace(path + (next.size ? `?${next}` : "") + window.location.hash);
  };

  /*
   * 켜고 끄는 규칙 — 사람이 정한 것이 빌드 기본값을 이깁니다.
   *   ?admin=1 / ?admin=0  → 사람이 정했다고 기억(adminSet)
   *   정한 적이 없으면      → 빌드 기본값(ADMIN_DEFAULT)
   * 이 순서가 아니면 ?admin=0 으로 끈 레일이 다음 방문에 도로 켜집니다.
   */
  useEffect(() => {
    const v = params.get("admin");
    if (v === "1") { s.set({ admin: true, adminSet: true }); setOpen(true); return; }
    if (v === "0") { s.set({ admin: false, adminSet: true }); return; }
    if (!s.adminSet && s.admin !== ADMIN_DEFAULT) s.set({ admin: ADMIN_DEFAULT });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params, s.adminSet]);

  if (!s.admin) return null;

  const here = (href: string) => {
    const [address, anchor = ""] = href.split("#");
    if ((anchor ? `#${anchor}` : "") !== hash) return false;
    const [p, q] = address.split("?");
    if (p !== path) return false;
    if (!q) return true;
    const [k, v] = q.split("=");
    const defaults: Record<string, string> = { "/": "a1", "/lobby": "b1", "/pay": "d1", "/me": "f2" };
    return (params.get(k) ?? defaults[path] ?? "c1") === v;
  };

  /*
   * 화면 32개를 **한 줄로** 편 것. 그룹은 사람이 찾기 좋으라고 나눈
   * 것이고, 흐름을 지나가려면 순서가 필요합니다.
   */
  const FLAT = SCREEN_GROUPS.flatMap((g) => g.items);
  const navAt = FLAT.findIndex((it) => here(it.href));
  const visibleGroups = SCREEN_GROUPS.map((group) => ({
    ...group,
    items: group.items.filter((item) =>
      `${item.id} ${item.name} ${group.label}`.toLowerCase().includes(search.trim().toLowerCase())),
  })).filter((group) => group.items.length);


  const recalc = async () => {
    // 날짜를 지역 변수로 빼서 타입을 좁힙니다 (store 는 number | null).
    const { year, month, day } = s;
    if (year === null || month === null || day === null) {
      setErr("년·월·일을 다 적어야 계산해요.");
      return;
    }
    setBusy(true);
    setErr(null);
    try {
      const r = await api.chart({
        year, month, day,
        hour: s.hourKnown ? s.hour : null,
        minute: s.hourKnown ? s.minute : null,
        hour_known: s.hourKnown, sex: s.sex, birth_city: s.city,
      });
      s.set({ chartId: r.chart_id, features: r.features });
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : "계산 실패");
    } finally {
      setBusy(false);
    }
  };

  const f = s.features;

  return (
    <aside aria-label="관리자 페이지 레일" className={"rail" + (open ? " open" : " closed")}
      onKeyDown={(event) => { if (event.key === "Escape") setOpen(false); }}>
      <button className="railtog" onClick={() => setOpen(!open)}
              aria-expanded={open} aria-controls="admin-rail-content"
              title={open ? "레일 접기" : "레일 펴기"}>
        {open ? "◀" : "화면 목록"}
      </button>

      {open && (
        <div className="railin" id="admin-rail-content">
          <h1>星辰堂</h1>
          <div className="v">
            관리자 · 전체 플로우
            <button
              className="railoff"
              onClick={leaveAdmin}
              title="레일을 꺼요. 다시 켜려면 주소 끝에 ?admin=1">
              숨기기
            </button>
          </div>
          <div className="rail-review-shortcuts" aria-label="풀이 검토 바로가기">
            <b>무료 풀이 · 20명 · 대운</b>
            <button onClick={() => go('/pay?step=d0')}>고민의 무료 상세 풀이</button>
            <button onClick={() => go('/lobby?tab=b2')}>상담자 20명 보기</button>
            <button onClick={() => go('/pay?step=d0#free-period')}>현재·다음 대운 보기</button>
          </div>

          <nav aria-label="유저 화면 전체 이동">
            <span className="gh">유저 화면 · {FLAT.length}개</span>
            <div className="nav">
              <button disabled={navAt <= 0} onClick={() => go(FLAT[navAt - 1].href)}>← 이전</button>
              <b>{navAt < 0 ? "페이지 선택" : `${navAt + 1} / ${FLAT.length}`}</b>
              <button disabled={navAt < 0 || navAt >= FLAT.length - 1}
                onClick={() => go(FLAT[navAt + 1].href)}>다음 →</button>
            </div>
            <p className="rail-current" aria-live="polite">{navAt < 0 ? "확인할 화면을 선택하세요" : FLAT[navAt].name}</p>
            <input className="rail-search" type="search" value={search} aria-label="유저 화면 검색"
              placeholder="화면 이름 · 번호 검색" onChange={(event) => setSearch(event.target.value)} />
            <div className="rail-pages">
              {visibleGroups.map((group) => {
                return <div key={group.group}>
                  <span className="gh">{group.group} · {group.label}</span>
                  {group.items.map((item) => <Link key={item.id} href={item.href} prefetch={false}
                    onClick={() => { setHash(new URL(item.href, window.location.origin).hash); afterNavigate(); }} aria-current={here(item.href) ? "page" : undefined}
                    className={here(item.href) ? "on" : ""}><b>{item.id}</b> {item.name}</Link>)}
                </div>;
              })}
              {!visibleGroups.length &&
                <p role="status">일치하는 화면이 없습니다.</p>}
            </div>
          </nav>
          <details className="rail-tools">
            <summary>미리보기 설정 · 연출 점수</summary>
            <p className="sm">해석 화면은 생년월일 입력 후 다시 계산하면 확인할 수 있습니다.</p>
          <RailScore screen={s.screen} />

          {/* ── 생년월일시 ── */}
          <span className="gh">생년월일시</span>
          <div className="inrow">
            <input value={s.year ?? ""} placeholder="년"
                   onChange={(e) => s.set({ year: +e.target.value || null })} />
            <input value={s.month ?? ""} placeholder="월"
                   onChange={(e) => s.set({ month: +e.target.value || null })} />
            <input value={s.day ?? ""} placeholder="일"
                   onChange={(e) => s.set({ day: +e.target.value || null })} />
          </div>
          <div className="inrow">
            <input value={s.hour ?? ""} placeholder="시"
                   onChange={(e) => s.set({ hour: +e.target.value || 0, hourKnown: true })} />
            <input value={s.minute} placeholder="분"
                   onChange={(e) => s.set({ minute: +e.target.value || 0 })} />
            <select value={s.sex} onChange={(e) => s.set({ sex: e.target.value as "F" | "M" })}>
              <option value="F">여</option>
              <option value="M">남</option>
            </select>
          </div>
          <div className="inrow">
            <select value={s.city} onChange={(e) => s.set({ city: e.target.value })}>
              {CITIES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            <button
              className={"tg" + (s.hourKnown ? "" : " on")}
              onClick={() => s.set({ hourKnown: !s.hourKnown, features: null, chartId: null })}
              title="가장 잘 깨지는 조합 — docs/08 §6"
            >
              {s.hourKnown ? "시각 있음" : "시각 미상"}
            </button>
          </div>
          <button className="mini" onClick={() => void recalc()} disabled={busy}>
            {busy ? "계산 중…" : "다시 계산"}
          </button>
          {err && <div className="fx" style={{ color: "var(--ember)" }}>{err}</div>}

          {/* ── 현재 값 ── */}
          <div className="fx">
            {f ? (
              <>
                <div>{f.pillars.map((p) => p.gz).join(" ")}{f.hour_known ? "" : " ◇◇"}</div>
                <div>일간 <b>{f.day_gan}</b> · {f.strength}({f.strength_score})</div>
                <div>용신 <b>{EL[f.yongsin]}</b> · 흐름 <b>{f.flow}</b> · 없는 것 <b>{EL[f.weak_el]}</b></div>
                <div>주도십신 <b>{f.top_ten_god}</b>{f.top_ten_god_tied ? " (동률)" : ""}</div>
                <div>대운 {f.forward ? "순행" : "역행"} {f.daeun?.[0]?.start_age}수
                  {f.daeun_started ? "" : " · 진입 전"}</div>
                <div>신살 {f.sinsal?.map((x) => x.name).join(" ") || "없음"}</div>
              </>
            ) : (
              <div>계산한 사주 없음 — 다시 계산을 눌러 주세요</div>
            )}
          </div>

          {/* ── 고민 ── */}
          <span className="gh">고민</span>
          <div className="gg c3">
            {CONCERNS.map((c) => (
              <button key={c.id} className={s.concern === c.id ? "on" : ""}
                      onClick={() => s.set({ concern: c.id as Concern })}>
                {c.label}
              </button>
            ))}
          </div>

          {/* ── 성향 4글자 ── */}
          <span className="gh">성향 4글자 (2.5단)</span>
          <div className="gg c4">
            <button className={s.axis4 === null ? "on" : ""}
                    onClick={() => s.set({ axis4: null })}>없음</button>
            {AXIS4.map((t) => (
              <button key={t} className={s.axis4 === t ? "on" : ""}
                      style={{ fontFamily: "var(--mono)", fontSize: 9 }}
                      onClick={() => s.set({ axis4: t })}>{t}</button>
            ))}
          </div>

          {/* ── 계절 ── */}
          <span className="gh">계절 (진입 서사)</span>
          <div className="gg c2">
            <button className={s.seasonOverride === null ? "on" : ""}
                    onClick={() => s.set({ seasonOverride: null })}>
              자동 · {seasonOf()}
            </button>
            {SEASONS.map((x) => (
              <button key={x.k} className={s.seasonOverride === x.k ? "on" : ""}
                      onClick={() => s.set({ seasonOverride: x.k })}>{x.label}</button>
            ))}
          </div>

          {/* ── 일간 테마색 ── */}
          <span className="gh">일간 색 (테마 확인)</span>
          <div className="gg c5">
            <button className={s.ilganOverride === null ? "on" : ""}
                    onClick={() => s.set({ ilganOverride: null })}>자동</button>
            {GAN.map((g) => (
              <button key={g} className={s.ilganOverride === g ? "on" : ""}
                      style={{ fontFamily: "var(--serif)" }}
                      onClick={() => s.set({ ilganOverride: g })}>{g}</button>
            ))}
          </div>

          {/* ── 캐릭터 ── */}
          <span className="gh">캐릭터 (렌즈)</span>
          <select className="fld sel" value={s.cur}
                  onChange={(e) => s.set({ cur: e.target.value })}>
            {LENSES.map((l) => (
              <option key={l.id} value={l.id}>
                {l.name}{l.released ? "" : " (미출시)"}
              </option>
            ))}
          </select>

          {/* ── 상태 ── */}
          <span className="gh">상태</span>
          <div className="fx">
            <div>읽음 {s.read.length} · 거절 {s.skipped.length} · 인장 {s.seals.length}</div>
            <div>티어 {s.tier} · 다른 상담자에게 이어 보기 {s.relayUsed} · 방문 {s.visits}</div>
          </div>
          <button className="mini gh2" onClick={() => { s.reset(); router.push("/"); }}>
            세션 초기화
          </button>
          </details>
          {/*
            ★ 유저 모드 — 레일을 끄면 손님이 보는 그대로가 됩니다.
              전에는 "?admin=1 로 다시" 라고만 적혀 있었는데, 그건 주소를
              손으로 고치라는 말입니다. 돌아오는 길을 **버튼으로** 둡니다.
          */}
          <div className="nav">
            <button onClick={leaveAdmin}>
              유저 모드로
            </button>
            <b>관리자</b>
            <button onClick={() => router.push("/admin")}>관리자 ↗</button>
          </div>
        </div>
      )}
    </aside>
  );
}
