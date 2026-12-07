import DreamList from "@/components/DreamList";
import { dreamPage, dreamPageCount, dreamPosts } from "@/lib/dream";

/** 꿈 글 목록 첫 쪽. 서버에서 굽습니다. 둘째 쪽부터는 `/dream/p/[n]` 이오. */
export default function DreamIndex() {
  return <DreamList posts={dreamPage(1)} page={1} pages={dreamPageCount()} total={dreamPosts().length} />;
}
