import type { Metadata, Viewport } from "next";
import "./globals.css";
import "../styles/reading-priority.css";
import "../styles/reading-recovery.css";
import "../styles/quiet-layout.css";
import "../styles/salon-pages.css";
import "../styles/writing-fields.css";
import SiteMenu from "@/components/SiteMenu";
import WebVitals from '@/components/WebVitals';

/*
 * ★ 공유되는 링크가 **카드로 서야** 합니다.
 *
 *   이 집의 성장 루프는 공유입니다 — 분석지 한 장을 받아 건네는 것.
 *   그런데 미리보기가 붙어 있던 곳은 공유 화면(`/s/[token]`) 하나뿐이고,
 *   정작 가장 많이 도는 주소인 **첫 화면에는 og 가 한 줄도** 없었습니다.
 *   제목 없는 맨 주소로 뜨는 링크는 눌리지 않습니다.
 *
 * ★ metadataBase 가 없으면 상대 주소가 깨집니다.
 *   og:image 는 절대 주소라야 크롤러가 받아 갑니다.
 */
// ★ 주소·이름·한 줄은 `lib/site.ts` 한 자리에서 받습니다 (2026-09-24).
//   여기와 robots · sitemap 이 각자 예비값을 들고 있어서, 환경변수가
//   안 걸린 배포에서 고유 도메인이 제 주소를 사본이라 말했습니다.
import { GOOGLE_SITE_VERIFICATION, SITE, SITE_BRAND, SITE_DESC } from "@/lib/site";

/*
 * 이 집이 무엇인지 기계가 읽는 말 (docs/15 §8).
 * 검색엔진이 결과에 **집 이름**을 달 때 여기를 봅니다 — 주소만 뜨지 않게.
 * 없는 것은 안 적습니다: 찾기 칸이 없으니 SearchAction 도 없소.
 */
const SITE_LD = {
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "WebSite", "@id": `${SITE}/#website`, url: `${SITE}/`,
      name: SITE_BRAND, description: SITE_DESC, inLanguage: "ko",
      publisher: { "@id": `${SITE}/#org` } },
    { "@type": "Organization", "@id": `${SITE}/#org`, name: SITE_BRAND, url: `${SITE}/` },
  ],
};

const OG_DESC = SITE_DESC;

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  // ★ 첫 화면 제목에 한 줄을 붙입니다 (2026-09-24). 이름만 있으면 검색
  //   결과에서 무엇을 하는 집인지 안 보이고, 피드의 첫 항목 제목과도
  //   어긋납니다 (lib/site.PUBLIC_PAGES 의 첫 줄).
  title: { default: "사주당 — 고민과 선택을 살펴보는 사주 풀이",
           template: "%s · 사주당" },
  description: OG_DESC,
  applicationName: "사주당",
  alternates: {
    canonical: "/",
    // 크롤러와 피드 읽는 프로그램이 찾아갈 자리 (app/rss.xml)
    types: { "application/rss+xml": `${SITE}/rss.xml` },
  },
  openGraph: {
    type: "website",
    siteName: "사주당",
    locale: "ko_KR",
    url: "/",
    title: "사주당 — 계산한 내용과 해석의 이유를 함께 보는 사주",
    description: OG_DESC,
    images: [{ url: "/og.jpg", width: 1200, height: 630,
               alt: "밤의 사주당" }],
  },
  twitter: {
    card: "summary_large_image",
    title: "사주당 — 계산한 내용과 해석의 이유를 함께 보는 사주",
    description: OG_DESC,
    images: ["/og.jpg"],
  },
  robots: { index: true, follow: true },
  /*
   * 검색엔진 소유 확인 — 네이버 서치어드바이저 (2026-09-24).
   *
   * ★ `<head>` 에 손으로 태그를 박지 않습니다. App Router 는 이 표를 보고
   *   `<meta name="naver-site-verification" content="…">` 를 찍습니다.
   *   손으로 박으면 layout 과 메타가 두 벌이 되어, 다음에 고치는 사람이
   *   한쪽만 고칩니다.
   *
   * ★ 이 값은 **네이버가 준 확인 문자열**이라 비밀이 아닙니다. 확인이
   *   끝나도 지우지 마시오 — 지우면 소유 확인이 풀립니다.
   */
  verification: {
    // 구글 서치 콘솔 — 값이 없으면 태그를 안 찍습니다 (lib/site).
    ...(GOOGLE_SITE_VERIFICATION ? { google: GOOGLE_SITE_VERIFICATION } : {}),
    other: {
      "naver-site-verification": "ec83b596f60365be0bfc51d163e49c134d7f6c6d",
    },
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#141614",
};

import MemberSync from '@/components/MemberSync';
import InvitationArrival from '@/components/InvitationArrival';

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    /*
     * ★ spellCheck={false} — 글 밑에 빨간 물결이 그어지던 것.
     *
     *   우리 CSS 에도 문장 뱅크에도 밑줄을 긋는 것이 없습니다(뱅크는
     *   <b> 만 씁니다). 브라우저와 맞춤법 검사 확장이 그린 것입니다.
     *   「엄살」 「아낀다」 처럼 사전에 없는 말이 밑줄을 답니다.
     *
     *   손님에게는 그게 **오탈자로 보입니다.** 근거 대는 집인데 글이
     *   틀린 것처럼 보이면 안 됩니다. 읽기만 하는 글이라 검사가 필요
     *   없으므로 통째로 끕니다. (확장 프로그램은 이걸 무시할 수도
     *   있습니다 — 그건 손님 브라우저 쪽입니다.)
     *
     *   translate="no" 도 같이 답니다. 자동 번역이 켜지면 하오체가
     *   뭉개지고 명리 용어가 엉뚱하게 바뀝니다.
     */
    <html lang="ko" translate="no">
      {/*
       * ★ 글꼴을 여기서 받아 옵니다.
       *
       *   tokens.css 는 이름만 적어 뒀고 받아 오는 자리가 없었습니다.
       *   그래서 본문이 시스템 고정폭으로 그려졌습니다 — 사주 보는
       *   집인데 터미널처럼 보였습니다.
       *
       *   next/font 대신 <link> 를 씁니다. 구글의 css2 는 한글을
       *   unicode-range 로 백여 조각으로 쪼개 **쓰는 조각만** 내려
       *   보냅니다. 한글 글꼴은 통째로 받으면 수 MB 라, CJK 에서는
       *   이 쪽이 훨씬 가볍습니다.
       *
       *   display=swap — 글꼴을 기다리며 글을 감추지 않습니다.
       *   첫 화면이 비어 보이는 것보다 잠깐 대체 글꼴로 보이는 게
       *   낫습니다.
       */}
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          rel="stylesheet"
          href={
            "https://fonts.googleapis.com/css2" +
            "?family=Noto+Serif+KR:wght@400;600;700" +
            "&family=Noto+Sans+KR:wght@400;500;700" +
            "&display=swap"
          }
        />
      </head>
      <body className="quiet-site" spellCheck={false}><script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(SITE_LD).replace(/</g, "\\u003c") }} /><SiteMenu/><MemberSync/><InvitationArrival/>{children}<a className="cast-shortcut" href="/?step=a5#entry-counselor">상담자 20명 선택</a><WebVitals/></body>
    </html>
  );
}
