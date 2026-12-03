"use client";

/**
 * /admin — 주인 화면.
 *
 * ★ 왜 주소를 갈랐나
 *
 *   전에는 손님 화면 주소 뒤에 `?admin=1` 만 붙이면 레일이 열렸습니다.
 *   그건 잠금이 아니라 **가림**입니다 — 아무나 붙일 수 있고, 실수로
 *   그 주소를 공유하면 그대로 열립니다.
 *
 *   이제 주인 화면은 `/admin` 한 자리입니다. 매출·이탈은 영업 정보라
 *   퍼널과 **같은 열쇠**(FUNNEL_KEY) 뒤에 둡니다. 열쇠는 이 기기에만
 *   남고 서버로는 머리표로만 갑니다.
 *
 * ★ 손님 화면은 깨끗합니다
 *
 *   유저 모드로 넘기면 레일이 사라지고 손님이 보는 그대로가 됩니다.
 *   되돌아오는 길은 이 화면 주소를 아는 사람에게만 있습니다.
 */
import { Fragment, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { SCREEN_GROUPS, useSession } from "@/lib/store";
import AssetBoard from "@/components/AssetBoard";

import ExperimentPanel from '@/components/ExperimentPanel';
import RefundReviews from '@/components/RefundReviews';
import QualityDashboard from '@/components/QualityDashboard';
import ContentReview from '@/components/ContentReview';
import { API_BASE as BASE } from '@/lib/api';
const KEY = "sd.adminkey";
const TOK = "sd.admintoken";
/*
 * ★ 손님처럼 보기.
 *
 *   주인으로 들어와 있으면 값으로 잠긴 자리가 다 열립니다
 *   (services/api/adminview.py). 그러면 주인은 **무료 구간이 어떻게
 *   보이는지**를 못 봅니다 — 손님이 나가는 자리가 거기인데요.
 *   이 자리를 켜면 `lib/api.ts` 가 머리표에 `x-admin-view: guest` 를
 *   실어, 같은 쪽지를 들고도 손님과 같은 것만 받습니다.
 */
const GUEST = "sd.adminguest";

type Overview = {
  at: string;
  sales: {
    orders_all: number; paid: number; paid_today: number; refunded: number;
    refunded_amount: number; pending: number; pending_amount: number;
    avg_order: number | null;
    revenue: number; revenue_today: number; close_rate: number | null;
    by_tier: Record<string, number>; by_lens: Record<string, number>;
  };
  /*
   * 지금 오류 현황. 주인이 가장 먼저 묻는 것은 「뭐 터진 거 없소?」 입니다.
   * (services/api/routers/admin._trouble)
   */
  trouble?: {
    gate: string; enabled: boolean; live: boolean;
    pay_start: number | null; pay_fail: number | null;
    fail_rate: number | null;
    stale_pending: { order_id: string; amount: number; tier: string | null;
                     lens_id: string | null; age_min: number | null }[];
    stale_pending_all: number;
    canceled: { order_id: string; amount: number; tier: string | null;
                pg_status: string | null }[];
    canceled_all: number;
  };
  live: { sessions_seen: number; active_15m: number };
  funnel: {
    version?: number;
    qa_browsers?: number;
    comparisons?: {dimension:string;value:number;visitors:number;mature:number;buyers:number;first_reading:number;conversion:number|null}[];
    journey_events?: {name:string;stage:number|null;n:number|null;browsers:number;mature_browsers:number}[];
    sessions?: number;
    immature_sessions?: number;
    context_missing?: number;
    goal?: {target_percent:number;visitors:number;buyers:number;conversion:number|null;additional_buyers_needed:number};
    segments?: {dimension:string;label:string;visitors:number;mature:number;buyers:number;conversion:number|null}[];
    inline_offers?: {position:number;viewers:number;clickers:number;observed_clickers:number;click_rate:number|null}[];
    steps?: { screen: string; label: string; sessions: number;
              from_prev: number | null; from_top: number | null;
              lost: number | null }[];
    hook?: { stage: string; shown: number; answered: number;
             yes_rate: number | null }[];
  };
  house: Record<string, unknown>;
};

/*
 * 연출 점수 — 화면마다 「화면 문구 자동 검사」.
 *
 * ★ 서버가 **실제로 나가는 글을 그 자리에서 재서** 냅니다.
 *   지어낸 숫자가 아니라, 문장을 고치면 바로 움직이는 값입니다.
 *   (engine/dramaturgy.py · engine/screenscan.py)
 */
type ScreenScore = {
  id: string; title: string; kind: string; chars: number;
  /* 여섯 축 — 손님이 이름 붙인 그대로입니다.
     당김 다음 화가 보고 싶은가 · 팩폭 틀릴 수 있는 말인가 ·
     울림 눈물이 핑 도는가 · 명확 무엇을 보고 한 말인지 ·
     쉬움 어려운 말을 푸는가 · 비유 그림이 그려지는가 */
  pull: number; bite: number; heart: number;
  clear: number; plain: number; figure: number;
  /* 글이 **앉은 모양** — 앞의 여섯 축은 무슨 말을 했는지를 보고,
     이 둘은 그 말이 화면 폭에 어떻게 앉는지를 봅니다.
     줄길이   한 줄이 열넉~서른넉 자에 드는가 · 벽처럼 선 문단이 없는가
     읽기속도 이 종류의 화면치고 오래 잡지 않는가 · 숨 쉴 자리가 있는가
     (engine/typo.py — tools/widow.py 와 같은 자) */
  measure: number; pace: number; secs: number;
  /* 강조 — 어디부터 보라고 정해 주는가.
     다 굵으면 아무것도 안 굵고, 하나도 안 굵으면 어디부터 볼지가 없습니다.
     화면이 **제 손으로 쓴 글**에서만 셉니다 — 엔진이 박는 나이·센 수는
     장식이 아니라 근거 값이라 안 셉니다 (engine/dramaturgy.MARK_*) */
  mark: number;
  total: number;
  actout: string[]; missing: string[];
};
/*
 * 값값 점수 — 치른 값이 아깝지 않은가 (services/api/engine/worth.py).
 *
 * ★ 여섯 축을 무게 지어 100점으로 냅니다. 화면은 **숫자를 짓지 않고**
 *   서버가 준 것을 그대로 그립니다 — 두 군데서 세면 어긋납니다.
 */
type WorthPart = { k: string; v: string; s: number };
type WorthAxis = {
  key: string; name: string; ask: string; weight: number;
  score: number; parts?: WorthPart[]; why?: string; source?: string;
};
type Worth = {
  at: string;
  total: number;
  /** 돈 번 느낌 · 안 아깝다 · 돈값은 한다 · 아깝다 · 못 판다 */
  grade: string;
  say: string;
  weakest: { key: string; name: string; score: number }[];
  axes: WorthAxis[];
};

type Drama = {
  at: string;
  summary: {
    screens: number;
    /*
     * ★ 화면 소스를 읽을 수 있었는가.
     *
     *   연출 점수는 화면 글이 코드에 박혀 있어서 `apps/web/**\/page.tsx`
     *   를 **소스째 읽어서** 셉니다. 그런데 배포 이미지(Dockerfile)에는
     *   `seed/` 와 `services/api/` 만 들어갑니다 — `apps/web` 이 없습니다.
     *
     *   그러면 27화면이 6화면으로 줄고 **숫자는 그럴듯하게 나옵니다.**
     *   그게 제일 나쁩니다. 서버는 이 깃발로 그 사실을 말하고 있었는데
     *   화면이 한 번도 안 읽었습니다 — 배포본 관리자 화면에 63점이
     *   아무 표시 없이 떠 있었습니다.
     *
     *   틀린 숫자를 내느니 **못 잰다고 말합니다.**
     *   (services/api/engine/screenscan.has_source)
     */
    has_source: boolean;
    /** source 소스째 · snapshot 찍어 둔 글(배포본) · none 못 잼 */
    source?: "source" | "snapshot" | "none";
    snapshot_at?: string | null;
    pull?: number; bite?: number; heart?: number;
    clear?: number; plain?: number; figure?: number;
    measure?: number; pace?: number; secs?: number;
    mark?: number;
    total?: number;
    weakest?: { id: string; title: string; total: number }[];
  };
  screens: ScreenScore[];
};

const won = (n: number) => n.toLocaleString("ko-KR") + "원";

/**
 * 문지기에게 내미는 것 — 쪽지든 열쇠든, 있는 것만 싣습니다.
 * 서버는 둘 중 하나만 맞으면 엽니다 (keyguard.require_admin).
 */
function head(k?: string, t?: string): Record<string, string> {
  const h: Record<string, string> = {};
  if (t) h["x-admin-token"] = t;
  if (k) h["x-funnel-key"] = k;
  return h;
}

export default function AdminPage() {
  const router = useRouter();
  const s = useSession();
  const [key, setKey] = useState("");
  const [typed, setTyped] = useState("");
  /*
   * ── 주인 문 ─────────────────────────────────────────
   *
   * ★ 문이 둘입니다 (services/api/keyguard.require_admin)
   *
   *     사람 문   아이디 · 비밀번호  →  쪽지(x-admin-token)
   *     기계 문   FUNNEL_KEY         →  도구가 씁니다
   *
   *   난수 스물네 자를 사람이 외워서 칠 수는 없습니다. 그렇다고
   *   도구에 아이디·비밀번호를 심을 수도 없습니다. 쓰는 쪽이 다르니
   *   문을 둘로 내되 지키는 자리는 서버 한 곳입니다.
   *
   * ★ 비밀번호는 **로그인 한 번**에만 오갑니다. 그 뒤로는 쪽지만
   *   오가고, 브라우저에도 쪽지만 남습니다.
   */
  const [token, setToken] = useState("");
  const [gate, setGate] = useState<{ login: boolean; key: boolean } | null>(null);
  /* 손님처럼 볼 것인가. 끄면 값으로 잠긴 자리가 다 열립니다. */
  const [guest, setGuest] = useState(false);
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [logging, setLogging] = useState(false);
  const [data, setData] = useState<Overview | null>(null);
  const [drama, setDrama] = useState<Drama | null>(null);
  /* 값값 점수 — 치른 값이 아깝지 않은가 (engine/worth.py). */
  const [worth, setWorth] = useState<Worth | null>(null);
  const [openRow, setOpenRow] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  /*
   * ── 실시간 ────────────────────────────────────────────
   *
   * ★ 손님이 시킨 것 (2026-09-03)
   *
   *   "사주당 연출감사표는 항상 관리자페이지에서 실시간으로 연동되어
   *   있는 점수표 볼 수 있게해줘. 수정하면 또 수정한거 파악해서
   *   점수가 매번 실시간으로 연동되어야해."
   *
   * ★ 전에는 **처음 한 번**만 받아 왔습니다.
   *
   *   글을 고치고 화면으로 돌아와도 옛 점수가 그대로 떠 있었습니다.
   *   그러면 도구를 안 믿게 됩니다 — 고쳤는데 안 움직이니까요.
   *   서버는 캐시를 안 거는데(`screens` 가 매번 다시 읽습니다) 화면이
   *   안 물어봤을 뿐입니다.
   *
   * ★ 보고 있을 때만 묻습니다.
   *
   *   탭이 뒤로 가면 멈추고, 돌아오면 곧바로 한 번 묻습니다.
   *   안 보는 화면에 5초마다 요청을 쏘는 건 서버를 괴롭히는 것입니다.
   */
  const [live, setLive] = useState(true);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    try {
      setKey(localStorage.getItem(KEY) ?? "");
      setToken(localStorage.getItem(TOK) ?? "");
      setGuest(localStorage.getItem(GUEST) === "1");
    } catch { /* 막힌 브라우저 */ }
  }, []);

  /* 문이 어떤 꼴인지 먼저 묻습니다 — 열쇠 칸을 그릴지, 로그인 칸을
     그릴지 화면이 정해야 합니다. 이 자리는 열쇠 없이 물어볼 수
     있고, 걸렸는지 아닌지만 답합니다 (아이디는 안 흘립니다). */
  useEffect(() => {
    /*
     * ★ 서버가 아직 옛것이면 이 자리가 404 입니다.
     *
     *   그때 `null` 로 두면 화면은 로그인 칸을 그리고, 손님(주인)은
     *   아이디를 넣어 봐야 또 404 를 만납니다. **없는 문을 그리는
     *   것**이라 열쇠 칸으로 물러섭니다 — 옛 서버에서도 열쇠는 됩니다.
     */
    fetch(BASE + "/v1/admin/gate")
      .then((r) => {
        if (r.status === 404) return {login:false,key:true};
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then(setGate)
      .catch(() => setErr("관리자 로그인 설정을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."));
  }, []);

  const load = useCallback(async (k: string, t: string, quiet = false) => {
    if (!k && !t) return;
    // 되풀이해 묻는 자리에서는 「세는 중이오…」 를 안 띄웁니다.
    // 5초마다 글자가 바뀌면 읽고 있는 표가 흔들립니다.
    if (!quiet) setBusy(true);
    setErr(null);
    try {
      const r = await fetch(BASE + "/v1/admin/overview",
                            { headers: head(k, t) });
      if (r.status === 401) {
        // 쪽지가 삭았을 수 있소. 지우고 로그인 칸으로 돌려보냅니다.
        if (t) { try { localStorage.removeItem(TOK); } catch { /* */ } setToken(""); }
        throw new Error("관리자 인증을 확인해 주세요. 다시 로그인해 주세요.");
      }
      if (r.status === 503) throw new Error("관리자 로그인 설정이 아직 준비되지 않았어요.");
      if (!r.ok) throw new Error("가져오지 못했어요 (" + r.status + ")");
      setData(await r.json());
      /*
       * ★ 연출 점수는 **매출과 함께** 받아 옵니다.
       *
       *   손님이 "항상 연동해서 점수 보여줘" 라 했습니다. 따로 누르게
       *   해 두면 안 누르고, 안 누르면 없는 것과 같습니다.
       *   실패해도 매출 화면은 안 막습니다 — 점수는 곁다리입니다.
       */
      try {
        const d = await fetch(BASE + "/v1/admin/screens",
                              { headers: head(k, t) });
        setDrama(d.ok ? await d.json() : null);
      } catch {
        setDrama(null);
      }
      /*
       * ★ 값값 점수도 같은 자리에서 받습니다.
       *   "항상 연동해서 점수 보여줘" — 따로 누르게 해 두면 안 누르고,
       *   안 누르면 없는 것과 같습니다. 실패해도 매출 화면은 안 막습니다.
       */
      try {
        const w = await fetch(BASE + "/v1/admin/worth",
                              { headers: head(k, t) });
        setWorth(w.ok ? await w.json() : null);
      } catch {
        setWorth(null);
      }
    } catch (e) {
      setErr(e instanceof Error ? e.message : "가져오지 못했어요.");
      // ★ 되풀이해 묻다 한 번 실패했다고 표를 지우지 않소.
      //   서버를 다시 띄우는 몇 초 동안 화면이 비면, 보던 자리를
      //   잃습니다. 이미 받아 둔 것은 그대로 두고 오류만 적습니다.
      if (!quiet) setData(null);
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => { void load(key, token); }, [key, token, load]);

  /* 실시간 — 보고 있을 때만, 5초마다. */
  useEffect(() => {
    if ((!key && !token) || !live) return;
    const t = window.setInterval(() => {
      if (document.visibilityState === "visible") setTick((n) => n + 1);
    }, 5000);
    const wake = () => {
      if (document.visibilityState === "visible") setTick((n) => n + 1);
    };
    document.addEventListener("visibilitychange", wake);
    window.addEventListener("focus", wake);
    return () => {
      window.clearInterval(t);
      document.removeEventListener("visibilitychange", wake);
      window.removeEventListener("focus", wake);
    };
  }, [key, token, live]);

  useEffect(() => {
    if (tick > 0) void load(key, token, true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tick]);

  /* ── 문 앞 ──────────────────────────────────────────── */
  const signIn = async () => {
    setLogging(true);
    setErr(null);
    try {
      const r = await fetch(BASE + "/v1/admin/login", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ email, password: pw }),
      });
      const got = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(got.detail ?? "들어가지 못했어요.");
      // ★ 비밀번호는 여기서 버립니다. 브라우저에도 안 남깁니다.
      setPw("");
      try { localStorage.setItem(TOK, got.token); } catch { /* */ }
      setToken(got.token);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "들어가지 못했어요.");
    } finally {
      setLogging(false);
    }
  };

  if ((!key && !token) || (err && !data)) {
    return (
      <main className="adm">
        <h1>사주당 · 관리자</h1>
        <p className="sm">
          매출과 이탈은 영업 정보라 로그인이 필요해요. 로그인 정보는 이 기기에만
          남아요.
        </p>
        {err && <p className="admerr">{err}</p>}

        {/*
          ★ 사람 문 — 아이디와 비밀번호.
            비밀번호는 로그인 한 번에만 오가고, 서버에도 해시만
            있습니다 (services/api/adminauth.py).
        */}
        {gate?.login !== false && (
          <>
            <label htmlFor="admin-email">아이디 (이메일)</label>
            <input id="admin-email" className="fld" type="email" autoComplete="username"
                   placeholder="아이디 (이메일)"
                   value={email} onChange={(e) => setEmail(e.target.value)} />
            <label htmlFor="admin-password">비밀번호</label>
            <input id="admin-password" className="fld mt" type="password"
                   autoComplete="current-password" placeholder="비밀번호"
                   value={pw} onChange={(e) => setPw(e.target.value)}
                   onKeyDown={(e) => { if (e.key === "Enter") void signIn(); }} />
            <button className="btn mt" disabled={logging || !email || !pw}
                    onClick={() => void signIn()}>
              {logging ? "여는 중이에요" : "들어갈게요"}
            </button>
          </>
        )}

        {/*
          ★ 기계 문 — 도구가 쓰는 열쇠. 사람은 안 씁니다.
            아이디 문이 아직 안 걸린 집에서는 이쪽이 유일한 길이라
            접어 두되 없애지는 않소.
        */}
        <details className="admalt" open={gate?.login === false}>
          <summary>관리자 도구 키로 로그인</summary>
          <label htmlFor="admin-tool-key">관리자 도구 키</label>
          <input id="admin-tool-key" className="fld mt" type="password" placeholder="FUNNEL_KEY"
                 value={typed} onChange={(e) => setTyped(e.target.value)}
                 onKeyDown={(e) => {
                   if (e.key === "Enter") {
                     try { localStorage.setItem(KEY, typed); } catch { /* */ }
                     setKey(typed);
                   }
                 }} />
          <button className="btn gh mt" onClick={() => {
            try { localStorage.setItem(KEY, typed); } catch { /* */ }
            setKey(typed);
          }}>
            연다
          </button>
        </details>

        {gate && !gate.login && !gate.key && (
          <p className="admbad">
            관리자 로그인 설정이 없어요.
            {" "}<code>.\dev.ps1 admin-pass</code> 로 아이디를 만들어 주세요.
          </p>
        )}
        <Link className="admlink" href="/">이용자 화면으로</Link>
      </main>
    );
  }

  const flat = SCREEN_GROUPS.flatMap((g) => g.items);
  const sales = data?.sales;
  const trouble = data?.trouble;
  const steps = data?.funnel?.steps ?? [];
  const worst = steps.length
    ? steps.reduce((a, b) =>
        ((b.lost ?? 0) > (a.lost ?? 0) ? b : a))
    : null;

  return (
    <main className="adm">
      <div className="admtop">
        <h1>사주당 · 관리자</h1>
        <div className="admmode">
          <span className="on">관리자</span>
          {/*
            ★ 항해 관제탑 — 제품이 어디까지 준비되었는가 (SHIP OS §17).
              현황판은 **오늘 가게가 어떤가**를 보고, 관제탑은
              **무엇이 아직 안 됐는가**를 봅니다. 다른 물음입니다.
          */}
          <Link className="admlink" href="/admin/tower">기능 준비 현황</Link>
          <a className="admlink" href="#quality-dashboard">자동 검사와 미확인 항목</a>
          <button onClick={() => {
            s.set({ admin: true, adminSet: true });
            router.push("/?step=a1");
          }}>유저 화면 전체 보기</button>
          {/*
            ★ 유저 모드 — 레일을 끄고 손님이 보는 그대로 넘어갑니다.
              돌아오는 길은 이 주소(/admin)를 아는 사람에게만 있습니다.
          */}
          <button onClick={() => {
            s.set({ admin: false, adminSet: true });
            router.push("/");
          }}>
            유저 모드로
          </button>
          {/*
            ★ 잠긴 자리를 열어 두는가.

              주인으로 들어와 있으면 값으로 잠긴 자리가 다 열립니다 —
              파는 물건을 제 카드로 긁어 보지 않고 볼 수 있어야 하니까요.
              여는 근거는 화면이 아니라 **서버에서 맞은 쪽지**입니다
              (services/api/adminview.py).

              다만 무료 구간이 어떻게 보이는지도 봐야 하므로 끄는 길을
              같은 자리에 둡니다. 브레이크(릴레이 2명 · 하루 결제 2건)는
              이것과 무관하게 그대로 돕니다.
          */}
          <button onClick={() => {
            const next = !guest;
            setGuest(next);
            try {
              if (next) localStorage.setItem(GUEST, "1");
              else localStorage.removeItem(GUEST);
            } catch { /* 막힌 브라우저 */ }
          }}>
            {guest ? "잠긴 자리 다 열기" : "일반 이용자로 보기"}
          </button>
        </div>
      </div>

      <p className="sm">
        {guest
          ? "지금은 일반 이용자로 보고 있어요 — 유료 풀이는 잠긴 대로 보여요."
          : "관리자로 들어와 있는 동안은 유료 풀이가 다 열려요. 손님에게는 그대로 잠겨 있어요."}
      </p>

      <p className="sm">
        {busy ? "세는 중이에요…" : data ? `기준 ${data.at}` : ""}
        {" · "}
        {/*
          ★ 실시간인지 아닌지를 화면이 말해야 합니다. 안 적어 두면
            보고 있는 숫자가 방금 것인지 아까 것인지 모릅니다.
        */}
        <button className="lnk" onClick={() => setLive((v) => !v)}>
          {live ? "실시간 · 5초마다 (멈추기)" : "멈춤 (실시간으로)"}
        </button>
        {" · "}
        <button className="lnk" onClick={() => void load(key, token)}>지금 상태 새로고침</button>
        {" · "}
        <button className="lnk" onClick={() => {
          // 쪽지는 서버에서도 지웁니다 — 브라우저에서만 지우면
          // 그 쪽지는 하루 동안 살아 있습니다.
          if (token) {
            void fetch(BASE + "/v1/admin/logout",
                       { method: "POST", headers: head("", token) });
          }
          try {
            localStorage.removeItem(KEY);
            localStorage.removeItem(TOK);
          } catch { /* */ }
          setKey("");
          setToken("");
          setData(null);
        }}>나가기</button>
      </p>

      <ContentReview accessKey={key} token={token} />
      {/* ── 값값 ─────────────────────────────────────────
          ★ 「돈」 위에 둡니다. 매출은 어제 일이고 이건 **지금 파는
            물건의 상태**라, 주인이 열자마자 봐야 하는 것이 이쪽입니다. */}
      {worth && (
        <section>
          <h2>자동 문장 검사 · v2</h2>
          <p className="sm">문장 중복·내용을 가져온 곳 표기·분량을 검사하는 내부 확인할 수치예요. 실제 고객 만족도, 사주 정확도, 결제율을 뜻하지 않아요.</p>
          <p className="sm">문장 표본: 고정 계산한 사주 6개 × 고민 6개, 월하 렌즈. 가격·분량 축은 같은 계산한 사주의 유료 캐릭터를 비교해요. 전체 사용자나 모든 해석의 품질을 대표하지 않아요.</p>
          <div className="worthtop">
            <div className={"worthbig g" + Math.min(4, Math.floor(worth.total / 20))}>
              <b>{worth.total}</b><span>/ 100</span>
            </div>
            <div className="worthsay">
              <p className="grade">문구 규칙 검사 {worth.total}점</p>
              <p className="sm">점수보다 조건에 맞는 해석과 실제 사용자 평가를 함께 확인해 주세요.</p>
              {worth.weakest.length > 0 && (
                <p className="sm">
                  먼저 확인할 항목 —{" "}
                  {worth.weakest.map((w) => `${w.name}(${w.score})`).join(" · ")}
                </p>
              )}
            </div>
          </div>
          <table className="tbl worthtbl">
            <thead>
              <tr><th>축</th><th className="n">점</th><th className="n">무게</th>
                  <th>무엇을 보는가</th></tr>
            </thead>
            <tbody>
              {worth.axes.map((a) => (
                <Fragment key={a.key}>
                  <tr className={a.score < 60 ? "weak" : undefined}>
                    <td><b>{a.name}</b></td>
                    <td className="n">{a.score}</td>
                    <td className="n">{a.weight}</td>
                    <td className="sm">{a.ask}</td>
                  </tr>
                  {(a.parts ?? []).map((pt) => (
                    <tr className="sub" key={a.key + pt.k}>
                      <td />
                      <td className="n sm">{pt.s}</td>
                      <td className="n sm">{pt.v}</td>
                      <td className="sm">{pt.k}</td>
                    </tr>
                  ))}
                  {a.why && (
                    <tr className="sub"><td /><td colSpan={3} className="sm">{a.why}</td></tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
          <p className="sm">
            표본 여섯 사람 × 고민 여섯을 <b>그 자리에서 진짜로 돌려</b> 잰
            값이에요. 지어낸 숫자가 아니니, 풀이 문장 모음을 고치면 여기가 바로 달라져요.
            잰 때 {worth.at.replace("T", " ")}.
          </p>
        </section>
      )}

      {/* ── 돈 ───────────────────────────────────────── */}
      <section>
        <h2>돈</h2>
        <div className="kpi">
          <div><b>{sales ? won(sales.revenue) : "—"}</b><span>총 매출</span></div>
          <div><b>{sales ? won(sales.revenue_today) : "—"}</b><span>오늘</span></div>
          <div><b>{sales?.paid ?? "—"}</b><span>결제 완료 건</span></div>
          <div><b>{sales?.paid_today ?? "—"}</b><span>오늘 결제 완료 건</span></div>
          {/* ★ 없는 값은 0원으로 적지 않습니다. 결제 완료 건이 없으면
              평균도 없습니다 — 시주를 열두 시로 채우지 않는 것과 같소. */}
          <div><b>{sales?.avg_order == null ? "—" : won(sales.avg_order)}</b>
               <span>건당 평균</span></div>
          <div><b>{sales?.close_rate == null ? "—" : sales.close_rate + "%"}</b>
               <span>주문 → 결제</span></div>
          <div><b>{sales?.pending ?? "—"}</b><span>값만 매기고 안 결제 완료 건</span></div>
          <div><b>{sales?.refunded ?? "—"}</b><span>환불</span></div>
        </div>
        {/*
          ★ 여기가 **늘 0원**이었습니다 (2026-09-03).

            주문에 적는 상태는 우리 말(`pending`/`paid`/`canceled`)인데,
            매출 셈이 토스의 말(`{"DONE"}`)과 견주고 있었습니다. 두
            어휘가 한 번도 안 겹쳐서 19,900원을 치러도 총 매출 0원이
            떴습니다. `payments.ORDER_*` 로 갈랐고
            `tests/test_admin_sales.py` 가 지킵니다.
        */}
        {sales && Object.keys(sales.by_tier).length > 0 && (
          <table className="admt">
            <tbody>
              {Object.entries(sales.by_tier).map(([k, v]) => (
                <tr key={k}><td>{k}</td><td className="n">{v}건</td></tr>
              ))}
            </tbody>
          </table>
        )}
        {sales && sales.paid === 0 && (
          <p className="sm">
            아직 결제 완료 건이 없어요. 실거래를 한 번도 안 돌려 봤다면
            4,900원짜리로 한 번 해 보세요 — 결제 · 리포트 · 환불까지.
          </p>
        )}
      </section>

      {/* ── 오류 현황 ────────────────────────────────── */}
      {/*
        ★ 주인이 화면을 열고 가장 먼저 묻는 것은 「지금 뭐 터진 거
          없소?」 입니다. 그런데 여기엔 매출과 이탈만 있었고 **막힌
          자리를 볼 데가 없었습니다.** 매출 위에 두지 않고 바로
          아래에 둡니다 — 돈보다 먼저 볼 것은 아니지만, 돈을 보고
          이상하면 곧바로 여기를 봐야 하니까요.
      */}
      <section>
        <h2>오류 현황</h2>
        {!trouble ? (
          <p className="sm">서버가 아직 이 자리를 안 내줘요.</p>
        ) : (
          <>
            <p className={trouble.enabled ? "sm" : "admbad"}>
              <b>결제 서비스 상태</b> — {trouble.gate}
            </p>
            <div className="kpi">
              <div><b>{trouble.pay_start ?? "—"}</b><span>결제창까지 간 수</span></div>
              <div><b>{trouble.pay_fail ?? "—"}</b><span>실패 수</span></div>
              <div><b>{trouble.fail_rate == null ? "—" : trouble.fail_rate + "%"}</b>
                   <span>실패 비율</span></div>
              <div><b>{trouble.stale_pending_all}</b><span>안 치른 주문</span></div>
              <div><b>{trouble.canceled_all}</b><span>취소된 주문</span></div>
            </div>

            {trouble.fail_rate != null && trouble.fail_rate >= 10 && (
              <p className="admbad">
                <b>결제가 {trouble.fail_rate}% 깨지고 있어요.</b> 열에 하나가
                넘으면 손님 탓이 아니에요 — PG 키 · 승인 주소(successUrl) ·
                금액 불일치를 먼저 보세요.
              </p>
            )}

            {trouble.stale_pending.length > 0 && (
              <>
                <p className="sm">
                  값만 매겨 놓고 안 치른 주문. 결제창에서 물러선 자리예요 —
                  오래 묵은 것부터 보여요.
                </p>
                <table className="admt">
                  <thead>
                    <tr><th>주문</th><th>상품</th><th className="n">값</th>
                        <th className="n">지난 시간</th></tr>
                  </thead>
                  <tbody>
                    {trouble.stale_pending.map((o) => (
                      <tr key={o.order_id}>
                        <td className="mono">{o.order_id}</td>
                        <td>{o.tier ?? "—"} · {o.lens_id ?? "—"}</td>
                        <td className="n">{won(o.amount)}</td>
                        <td className="n">
                          {o.age_min == null ? "몰라요"
                            : o.age_min < 60 ? `${o.age_min}분`
                            : `${Math.floor(o.age_min / 60)}시간`}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </>
            )}

            {trouble.canceled.length > 0 && (
              <>
                <p className="sm">취소된 주문 — 환불하거나 PG 에서 취소된 것.</p>
                <table className="admt">
                  <tbody>
                    {trouble.canceled.map((o) => (
                      <tr key={o.order_id}>
                        <td className="mono">{o.order_id}</td>
                        <td>{o.tier ?? "—"}</td>
                        <td className="n">{won(o.amount)}</td>
                        <td className="n">{o.pg_status ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </>
            )}

            {trouble.stale_pending_all === 0 && trouble.canceled_all === 0
              && (trouble.pay_fail ?? 0) === 0 && (
              <p className="sm">오류 현황가 없어요.</p>
            )}
          </>
        )}
      </section>

      {/* ── 사람 ─────────────────────────────────────── */}
      <section>
        <h2>사람</h2>
        <div className="kpi">
          <div><b>{data?.live.active_15m ?? "—"}</b><span>최근 15분 이용 기록</span></div>
          <div><b>{data?.funnel?.sessions ?? "—"}</b><span>입장 브라우저</span></div>
        </div>
      </section>

      {/* ── 연출 점수 ────────────────────────────────── */}
      <section>
        <h2>화면 문구 자동 검사</h2>
        {!drama ? (
          /*
            ★ 「못 가져왔소」 한 줄은 **네트워크 실패**로 읽힙니다.
              실제로는 열쇠가 틀렸거나 서버가 그 자를 안 들고 있는
              것이라, 무엇을 해야 하는지까지 적소.
          */
          <p className="sm">
            검사 결과를 불러오지 못했어요. 관리자 인증과 서버 연결을 확인해 주세요.
            문제가 계속되면 서버의 검사 기록을 확인해 주세요.
          </p>
        ) : drama.summary.source === "none" || !drama.summary.has_source ? (
          /*
            ★ 여기가 **가장 나쁜 자리**였습니다.

              배포본(fly)에는 `apps/web` 이 없어서 27화면 중 엔진이
              짓는 6화면만 잡힙니다. 그런데 화면은 그걸 그대로 그려
              「합 63」 이라고 띄웠습니다. 반쪽짜리 숫자가 멀쩡한
              점수처럼 보이면, 그걸 보고 고칠 자리를 정합니다.

              서버는 `has_source` 로 이미 말하고 있었습니다.
              화면이 안 읽고 있었을 뿐입니다.
          */
          <div className="admbad">
            <p>
              <b>이 서버에서는 연출 점수를 못 재요.</b>
            </p>
            <p className="sm">
              점수는 화면 글을 <b>소스째 읽어서</b> 세요. 배포
              이미지에는 <code>apps/web</code> 이 안 들어가서, 스물일곱
              화면 중 엔진이 짓는 {drama.summary.screens}개만 잡혀요.
              반쪽으로 낸 숫자는 멀쩡한 점수처럼 보여 더 나쁘니
              안 드려요.
            </p>
            <p className="sm">
              로컬에서 보세요 — <code>.\dev.ps1 api</code> 로 띄우고
              관리자 인증 키를 넣거나, <code>.\dev.ps1 drama --why</code> 를
              돌리면 같은 숫자가 나와요.
            </p>
          </div>
        ) : (
          <>
            {/*
              ★ 배포본은 소스가 없어 **찍어 둔 글**(seed/screen_text.json)
                로 잽니다. 숫자는 같되 낡을 수 있으니, 언제 찍은 것인지를
                숫자 위에 적소. 그래야 「고쳤는데 안 움직인다」 를
                버그가 아니라 「다시 찍어야 한다」 로 읽습니다.
            */}
            {drama.summary.source === "snapshot" && (
              <p className="sm">
                이 서버에는 화면 소스가 없어 <b>찍어 둔 글</b>로 확인했어요
                {drama.summary.snapshot_at
                  ? ` (${drama.summary.snapshot_at.replace("T", " ")} 에 찍음)`
                  : ""}.
                글을 고쳤으면 <code>.\dev.ps1 drama</code> 를 돌려 다시 찍고
                배포하세요.
              </p>
            )}
            <div className="kpi">
              <div><b>{drama.summary.pull}</b><span>당김</span></div>
              <div><b>{drama.summary.bite}</b><span>팩폭</span></div>
              <div><b>{drama.summary.heart}</b><span>울림</span></div>
              <div><b>{drama.summary.clear}</b><span>명확</span></div>
              <div><b>{drama.summary.plain}</b><span>쉬움</span></div>
              <div><b>{drama.summary.figure}</b><span>비유</span></div>
              <div><b>{drama.summary.measure}</b><span>줄길이</span></div>
              <div><b>{drama.summary.pace}</b><span>읽기속도</span></div>
              <div><b>{drama.summary.mark}</b><span>강조</span></div>
              <div><b>{drama.summary.total}</b><span>합 (화면 {drama.summary.screens})</span></div>
            </div>
            {(drama.summary.pull ?? 100) < 60 && (
              <p className="admbad">
                <b>당김이 {drama.summary.pull}점.</b> 다음 화면에서 무엇을 볼 수 있는지 안내하는 문구를 확인합니다. 이 점수는 실제 사용자가 다음 화면으로 이동한 비율이 아닙니다.
              </p>
            )}
            {/*
              ★ 표는 **낮은 것부터**. 좋은 것부터 보여 주면 고칠 자리가
                아래로 밀려 안 봅니다.
            */}
            <table className="admt drama">
              <thead>
                <tr>
                  <th>화면</th><th className="n">당김</th><th className="n">팩폭</th>
                  <th className="n">울림</th><th className="n">명확</th>
                  <th className="n">쉬움</th><th className="n">비유</th>
                  <th className="n">줄길이</th><th className="n">읽기속도</th>
                  <th className="n">강조</th>
                  <th className="n">합계</th><th>다음 화면 안내</th>
                </tr>
              </thead>
              <tbody>
                {[...drama.screens].sort((a, b) => a.total - b.total).map((r) => (
                  <tr key={r.id}
                      className={"clk " + (r.total < 50 ? "bad"
                                 : r.total < 65 ? "mid" : "good")}
                      onClick={() => setOpenRow(openRow === r.id ? null : r.id)}>
                    <td>
                      <b>{r.id}</b> {r.title}
                      {openRow === r.id && r.missing.length > 0 && (
                        <ul className="lack">
                          {r.missing.map((m, i) => <li key={i}>{m}</li>)}
                        </ul>
                      )}
                      {openRow === r.id && r.missing.length === 0 && (
                        <p className="sm">이 자동 검사에서 찾은 항목은 없어요. 내용이 정확한지는 별도 확인이 필요해요.</p>
                      )}
                    </td>
                    <td className="n">{r.pull}</td>
                    <td className="n">{r.bite}</td>
                    <td className="n">{r.heart}</td>
                    <td className="n">{r.clear}</td>
                    <td className="n">{r.plain}</td>
                    <td className="n">{r.figure}</td>
                    <td className="n">{r.measure}</td>
                    {/* 읽는 데 걸리는 시간을 함께 냅니다 — 점수만으로는
                        「길다」 가 얼마나 긴지 모릅니다. */}
                    <td className="n" title={`읽는 데 약 ${Math.round(r.secs / 60)}분`}>
                      {r.pace}
                    </td>
                    <td className="n">{r.mark}</td>
                    <td className="n"><b>{r.total}</b></td>
                    <td className="sm">{r.actout.join(" · ") || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="sm">
              줄을 누르면 <b>자동 검사에서 찾은 항목</b>이 나와요.
              문구와 화면 구조를 검사한 숫자예요. 고민에 맞는 풀이인지,
              설명이 정확한지, 읽기 쉬운지는 이 점수만으로 확인할 수 없어요.
              저장된 문구로 검사한 경우에는 위에 표시된 저장 시점을 확인해 주세요.
            </p>
          </>
        )}
      </section>

      {/* ── 어디서 나가는가 ──────────────────────────── */}
      <QualityDashboard accessKey={key} token={token} />
      <ExperimentPanel accessKey={key} token={token} />
      <RefundReviews accessKey={key} token={token} />
      <section>
        <h2>어디서 나가는가 · 진입 동선 v{data?.funnel?.version ?? 3}</h2>
        {data?.funnel?.goal && <div className="conversion-card">
          <h3>구매율 목표 {data.funnel.goal.target_percent}% · 1만 유입당 500구매</h3>
          <p>{data.funnel.goal.conversion === null ? "7일 관찰이 끝난 방문이 아직 없어요." : `관찰 완료 ${data.funnel.goal.visitors.toLocaleString()}개 · 서버 승인 ${data.funnel.goal.buyers.toLocaleString()}개 · 실제 전환 ${data.funnel.goal.conversion}%`}</p>
          {data.funnel.goal.conversion !== null && <p className="sm">이 관찰 집단에서 목표까지 {data.funnel.goal.additional_buyers_needed.toLocaleString()}개 구매가 더 필요해요. 미래 구매율 예측이나 달성 보장은 아니에요.</p>}
          <p className="sm">중간 화면의 기록이 없어도 서버에서 결제가 확인되면 구매 수에 포함합니다. 따라서 아래 단계별 이동 기록과 구매 수가 다를 수 있어요. 같은 사람이라도 다른 기기로 접속하면 따로 셉니다.</p>
        </div>}
        <p className="sm">7일 관찰 미완료 {data?.funnel?.immature_sessions ?? 0}개 · 유입 분류 미수집 {data?.funnel?.context_missing ?? 0}개. QA 방문은 제외하며, 미도달만으로 이탈 이유를 단정하지 않아요.</p>
        <p className="sm">QA로 표시되어 집계에서 제외한 브라우저 {data?.funnel?.qa_browsers ?? 0}개. 표시 전의 과거 자동 방문 여부는 확인할 수 없어요.</p>
        {!!data?.funnel?.comparisons?.length && <details className="conversion-details"><summary>질문 시점·배포 버전별 비교</summary><div style={{overflowX:'auto'}}><table className="admt"><thead><tr><th>구분</th><th>입장</th><th>첫 풀이</th><th>7일 완료</th><th>서버 승인</th><th>전환</th></tr></thead><tbody>{data.funnel.comparisons.map(row=><tr key={`${row.dimension}:${row.value}`}><td>{row.dimension==='release'?`배포 ${row.value}`:row.value===0?'상황 질문 먼저':'첫 풀이 먼저'}</td><td>{row.visitors}</td><td>{row.first_reading}</td><td>{row.mature}</td><td>{row.buyers}</td><td>{row.conversion===null?'관찰 중':`${row.conversion}%`}</td></tr>)}</tbody></table></div><p className="sm">신규 배정이 기록된 브라우저만 비교해요. 질문은 두 흐름 모두 건너뛸 수 있어요. 표본이 적을 때는 비교를 보류하세요.</p></details>}
        {!!data?.funnel?.journey_events?.length && <details className="conversion-details"><summary>추가 질문·가격 확인·결제 중단 구분</summary>
          <div style={{overflowX:'auto'}}><table className="admt"><thead><tr><th>확인된 행동</th><th>브라우저</th><th>7일 관찰 완료</th></tr></thead><tbody>{data.funnel.journey_events.map(row=>{
            const labels:Record<string,string>={situation_answer:`추가 질문 ${row.stage}번 응답`,situation_complete:'추가 질문 제출',situation_skip:'추가 질문 건너뛰기',price_click:'가격 보기 클릭',price_view:'가격 화면 표시',pay_start:'결제 버튼 클릭',checkout_request:row.n===2?'카드 등록 모듈에 요청':'결제 모듈에 요청',pay_cancel:'사용자가 결제 진행 취소',pay_fail:'결제 연결·승인 실패',payment_approved:'서버 승인 완료'};
            const blocked:Record<number,string>={2:'결제 서비스 설정 미완료',3:'현재 판매 불가',4:'결제 가능 상태 조회 실패',5:'주문 준비 실패',6:'정기결제 준비 실패'};
            labels.situation_view='상황 질문 표시';
            labels.checkout_stage=`${({1:'주문 준비',2:'결제 모듈 연결',4:'서버 승인 확인',5:'구매 권한 확인'} as Record<number,string>)[row.stage??0]??'결제'} · ${row.n===0?'시작':row.n===2?'완료':'실패'}`;
            labels.pay_fail=({1:'결제창 연결 실패',2:'카드 등록 연결 실패',3:'결제창 실패 반환',4:'카드 등록 실패 반환',5:'주문 승인 확인 실패',6:'구독 승인 확인 실패'} as Record<number,string>)[row.stage??0]??'기존 결제 실패 (단계 미수집)';
            return <tr key={`${row.name}:${row.stage}:${row.n}`}><td>{row.name==='checkout_blocked'?(blocked[row.n??0]??'결제 진행 차단'):labels[row.name]??row.name}</td><td>{row.browsers}</td><td>{row.mature_browsers}</td></tr>;
          })}</tbody></table></div><p className="sm">이번 동선으로 들어온 브라우저의 7일 안 행동이에요. 같은 브라우저가 여러 줄에 포함될 수 있으니 합산하지 마세요. 모듈 요청은 결제창 표시나 결제 성공을 뜻하지 않아요.</p>
        </details>}
        {!!data?.funnel?.segments?.length && <details className="conversion-details"><summary>기기·유입·재방문별 7일 결제 전환</summary><div style={{overflowX:"auto"}}><table className="admt"><thead><tr><th>구분</th><th>입장</th><th>관찰 완료</th><th>서버 승인</th><th>전환</th></tr></thead><tbody>{data.funnel.segments.map(row => <tr key={row.dimension+row.label}><td>{row.label}</td><td>{row.visitors}</td><td>{row.mature}</td><td>{row.buyers}</td><td>{row.conversion === null ? "관찰 중" : `${row.conversion}%`}</td></tr>)}</tbody></table></div><p className="sm">전환은 관찰 기간이 끝난 브라우저만 분모로 삼아요. 세 분류의 방문 수를 서로 더하지 마세요. 추천 내용을 가져온 곳은 브라우저가 알려준 범위에서만 구분해요.</p></details>}
          {!!data?.funnel?.inline_offers?.length && <details className="conversion-details"><summary>무료 본문 중간 질문 · 노출과 가격 확인</summary><div style={{overflowX:'auto'}}><table className="admt"><thead><tr><th>위치</th><th>읽은 브라우저</th><th>가격 확인</th><th>노출 후 클릭률</th></tr></thead><tbody>{data.funnel.inline_offers.map(row => <tr key={row.position}><td>{row.position}번째</td><td>{row.viewers}</td><td>{row.clickers}</td><td>{row.click_rate === null ? '수집 중' : `${row.click_rate}%`}</td></tr>)}</tbody></table></div><p className="sm">최근 30일, 카드의 절반 이상이 1초 보이면 노출로 세요. 반복 노출·클릭은 브라우저별로 한 번만 세며, 클릭률은 노출이 확인된 브라우저 기준이에요. 실제 결제율과는 달라요.</p></details>}
          <p className="sm">최근 30일 동안 새 첫 화면에 들어온 브라우저가 7일 안에 이동하고 결제한 기록을 셉니다. 실제 사람 수는 아니에요. 아직 7일이 지나지 않은 방문도 포함하며, 중간 화면으로 바로 들어온 기록과 이전 화면 구성의 기록은 제외합니다.</p>
        {steps.length === 0 ? (
          <p className="sm">
            아직 쌓인 게 없어요. 이용 기록 수집은 `/v1/events` 로 들어와요.
          </p>
        ) : (
          <>
            {worst && (worst.lost ?? 0) > 0 && (
              <p className="admbad">
                다음 단계 도달이 가장 적은 곳 — <b>{worst.label}</b> 에서<br/>{worst.lost}개 브라우저가 다음 단계에 닿지 않았어요.
              </p>
            )}
            <table className="admt">
              <tbody>
                {steps.map((st) => (
                  <tr key={st.screen}
                      className={worst && st.screen === worst.screen ? "bad" : ""}>
                    <td>{st.screen}</td>
                    <td>{st.label}</td>
                    <td className="n">{st.sessions}</td>
                    <td className="n">
                      {st.from_prev == null ? "—" : st.from_prev + "%"}
                    </td>
                    <td className="n">{st.lost ? "−" + st.lost : ""}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </section>

      {/* ── 훅 ───────────────────────────────────────── */}
      {data?.funnel?.hook && data.funnel.hook.length > 0 && (
        <section>
          <h2>훅 — 초반이 어디서 끊기는가</h2>
          <table className="admt">
            <tbody>
              {data.funnel.hook.map((h) => (
                <tr key={h.stage}>
                  <td>{h.stage}단</td>
                  <td className="n">{h.shown}</td>
                  <td className="n">{h.answered}</td>
                  <td className="n">
                    {h.yes_rate == null ? "—" : h.yes_rate + "%"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="sm">보인 수 · 답한 수 · 그래요 비율</p>
        </section>
      )}

      {/* ── 화면 훑기 ────────────────────────────────── */}
      <section>
        <h2>화면 훑기 · {flat.length}개</h2>
        <p className="sm">
          누르면 그 화면으로 가요. 화면 안에서는 상단 레일의
          <b> ← 이전 / 다음 → </b>으로 순서대로 넘길 수 있어요.
        </p>
        {SCREEN_GROUPS.map((g) => (
          <div key={g.group} className="admgrp">
            <div className="admgh">{g.group} · {g.label}</div>
            <div className="admscr">
              {g.items.map((it) => (
                <Link key={it.id} href={it.href}
                      onClick={() => s.set({ admin: true, adminSet: true })}>
                  <b>{it.id}</b> {it.name}
                </Link>
              ))}
            </div>
          </div>
        ))}
      </section>

      {/* ── 집 ───────────────────────────────────────── */}
      <section>
        <h2>집</h2>
        <table className="admt">
          <tbody>
            {Object.entries(data?.house ?? {}).map(([k, v]) => (
              <tr key={k}>
                <td>{k}</td>
                <td className="n">
                  {typeof v === "object" && v !== null
                    ? Object.entries(v as Record<string, unknown>)
                        .map(([a, b]) => `${a}=${b}`).join(" · ")
                    : String(v)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* ★ 에셋 현황 — 무엇이 아직 없는가.
          장면·캐릭터·신살 인물은 파일이 있으면 쓰고 없으면 자리표시로
          버팁니다. 좋은 구조인데, 그 대가로 **없는 것이 화면에서 티가
          안 납니다.** 여기서 한눈에 봅니다. */}
      <AssetBoard />
    </main>
  );
}
