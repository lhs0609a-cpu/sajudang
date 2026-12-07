/** @screen j1 */
import JournalList from "@/components/JournalList";
import { journalPage, journalPageCount, journalPosts } from "@/lib/journal";

/**
 * 읽을거리 목록 첫 쪽 — 검색으로 들어온 사람이 다른 글로 건너가는 자리.
 * 서버에서 굽습니다. 둘째 쪽부터는 `/journal/p/[n]` 이오.
 */
export default function JournalIndex() {
  return <JournalList posts={journalPage(1)} page={1} pages={journalPageCount()} total={journalPosts().length} />;
}
