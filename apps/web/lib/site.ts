/**
 * 이 집의 **정본 주소** — 한 자리.
 *
 * ★ 같은 예비값이 세 곳에 적혀 있었습니다 (2026-09-24).
 *   `app/layout.tsx` · `app/robots.ts` · `app/sitemap.ts` 가 각자
 *   `"https://sajudang-three.vercel.app"` 를 들고 있었고, Vercel 에
 *   `NEXT_PUBLIC_SITE_URL` 이 안 걸려 있어 그 예비값이 그대로 나갔습니다.
 *
 *   그래서 고유 도메인으로 들어온 손님의 페이지가 **정본은 저쪽이라고**
 *   말하고 있었습니다 —
 *
 *       saju.megaload.co.kr 의 canonical → sajudang-three.vercel.app
 *       saju.megaload.co.kr/sitemap.xml  → vercel.app 주소만 나열
 *       robots.txt 의 Host·Sitemap      → vercel.app
 *
 *   검색엔진은 이걸 「이 주소는 사본이오」 로 읽습니다. 소유 확인을 해도
 *   색인은 저쪽으로 갑니다. 주소는 한 자리에서만 정합니다.
 *
 * ★ 환경변수가 이깁니다.
 *   미리보기 배포(vercel.app)에서도 그 주소로 두려면 `NEXT_PUBLIC_SITE_URL`
 *   을 걸면 됩니다. 안 걸면 **고유 도메인**이 정본입니다.
 */
export const SITE =
  (process.env.NEXT_PUBLIC_SITE_URL ?? "https://saju.megaload.co.kr")
    .replace(/\/+$/, "");

/**
 * 검색 결과·공유 카드에 서는 **집 이름** (docs/15 §8).
 *
 * ★ 제목 틀(`%s · 사주당`) · og:site_name · 구조화 데이터가 같은 이름을
 *   말해야 검색엔진이 한 집으로 묶습니다. 아래 `SITE_NAME`(피드 제목)은
 *   아직 옛 이름이오 — 바꿀지는 주인이 정합니다.
 */
export const SITE_BRAND = "사주당";

/** 공유 카드 그림 한 장. 글마다의 그림이 생기기 전까지 같이 씁니다. */
export const OG_IMAGE = { url: "/og.jpg", width: 1200, height: 630, alt: "밤의 사주당" };

/**
 * 화면마다의 `openGraph` 가 깔고 앉는 바탕.
 *
 * ★ Next 의 metadata 는 **얕게** 합칩니다. 아랫자리가 `openGraph` 를 적으면
 *   뿌리의 것이 통째로 갈립니다 — 그래서 제목만 고쳐 적은 다섯 화면과 글
 *   전부에서 og:image · og:site_name · og:locale 이 **빠져 있었습니다.**
 *   그림 없는 링크는 카톡·네이버에서 맨 주소로 뜹니다.
 */
export const OG_BASE = { siteName: SITE_BRAND, locale: "ko_KR", images: [OG_IMAGE] };

/** 트위터(X) 카드 — 이것도 얕게 합쳐져 아랫자리에서 뿌리 제목이 남습니다. */
export function twitterCard(title: string, description: string) {
  return { card: "summary_large_image" as const, title, description, images: [OG_IMAGE.url] };
}

/**
 * 구글 서치 콘솔 소유 확인 문자열 (HTML 태그 방식).
 * 비밀이 아닙니다. Vercel 에 `NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION` 로 겁니다.
 * DNS(도메인 속성)로 확인했으면 비워 둬도 됩니다 — 비면 태그를 안 찍습니다.
 */
export const GOOGLE_SITE_VERIFICATION =
  (process.env.NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION ?? "").trim();

/** 사이트 이름 — 제목 틀과 피드가 같이 씁니다. */
export const SITE_NAME = "성신당 星辰堂";

/** 한 줄 소개. 공유 카드와 피드가 같이 씁니다. */
export const SITE_DESC =
  "사주로 읽는 나의 반복 패턴. 지금의 고민에 맞는 해석과 오늘 해볼 행동을 만나보세요.";

/**
 * 검색엔진에 내놓는 **공개된 자리**.
 *
 * ★ 사이트맵·RSS·화면별 제목이 이 한 벌을 같이 봅니다. 세 곳에 따로
 *   적으면 한 곳만 고치는 날이 옵니다.
 *
 * ★ 여기에 **그 사람 것**은 안 적습니다 — 리포트(`/report/*`) · 공유
 *   링크(`/s/*`) · 내 첩(`/me`) · 결제(`/pay`)는 `robots.ts` 에서
 *   닫아 두었습니다. 닫아 놓고 문 앞에 안내판을 세우지 않습니다.
 */
export interface PublicPage {
  path: string;
  /** 화면 제목. 제목 틀(`%s · 성신당 星辰堂`)에 들어갑니다. */
  title: string;
  /** 검색 결과와 피드에 나가는 한 줄. */
  desc: string;
  /** 사이트맵에 적을 것인가. 손님 입력 없이는 빈 화면인 자리는 뺍니다. */
  inSitemap: boolean;
  changeFrequency: "daily" | "weekly" | "monthly";
  priority: number;
}

export const PUBLIC_PAGES: readonly PublicPage[] = [
  {
    path: "/",
    title: "고민과 선택을 살펴보는 사주 풀이",
    desc: SITE_DESC,
    inSitemap: true,
    changeFrequency: "weekly",
    priority: 1,
  },
  {
    path: "/lobby",
    title: "상담자 20명의 상담자 목록",
    desc: "같은 출생 글자를 상담자 20명이 각자의 눈으로 읽어요. 누구에게 물을지 고르는 자리예요.",
    inSitemap: true,
    changeFrequency: "weekly",
    priority: 0.8,
  },
  {
    path: "/fortune",
    title: "대운·세운·궁합 따로 보기",
    desc: "십 년 단위 흐름과 해마다의 흐름, 궁합과 택일을 따로 펴 보는 자리예요. 무엇을 세어 본 것인지 함께 적어요.",
    inSitemap: true,
    changeFrequency: "weekly",
    priority: 0.6,
  },
  {
    path: "/daily",
    title: "오늘의 사주 해석",
    desc: "오늘 하루에 붙는 두 글자를 이용자 출생 글자와 맞대어 봐요. 좋은 날·나쁜 날을 정하지는 않아요.",
    inSitemap: true,
    changeFrequency: "daily",
    priority: 0.5,
  },
  {
    // 읽을거리 — 검색으로 들어오는 길 (docs/15 §7). 글마다의 주소는
    // 지도·피드가 `lib/journal` 에서 따로 받아 덧붙입니다.
    path: "/journal",
    title: "사주 읽을거리",
    desc: "사주에서 무엇을 세고 어떻게 읽는지 적어 둔 글이에요. 읽다가 궁금해지면 내 사주로 바로 볼 수 있어요.",
    inSitemap: true,
    changeFrequency: "weekly",
    priority: 0.7,
  },
  {
    // 꿈 읽을거리 — 사주와 나뉜 자리 (docs/01 · docs/44). 글은 lib/dream 이 싣습니다.
    path: "/dream",
    title: "꿈 읽을거리",
    desc: "꿈을 기억하고 되짚는 방법을 적어 둔 글이에요. 꿈의 뜻을 정해 주지 않고, 읽는 자리를 함께 봐요.",
    inSitemap: true,
    changeFrequency: "weekly",
    priority: 0.5,
  },
  {
    path: "/legal",
    title: "이용 안내와 개인정보",
    desc: "무엇을 받아 무엇을 남기는지, 무엇을 말하지 않는지 적어 두었어요. 환불과 탈퇴도 여기 있어요.",
    inSitemap: true,
    changeFrequency: "monthly",
    priority: 0.3,
  },
];
