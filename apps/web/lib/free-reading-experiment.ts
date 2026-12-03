import {readingText} from './reading-journey';
export const FREE_EXPERIMENT_ID=2;
// Archived when the reading changed; never mix the new presentation into arm 2.
export const enrollmentOpen=(now=Date.now())=>now>=Date.parse('2026-10-07T00:00:00Z')&&now<Date.parse('2026-10-12T01:55:00Z');
export function freeReadingVariant(sid:string|null):number {
  if(!sid)return 1; // Unmeasured browsers receive the new presentation.
  let h=2166136261;
  for(const c of 'free-specificity-v1:'+sid)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
  return h%2;
}
/** Extract only the actual accessible natal reading, never a fabricated hook. */
export function specificReading(html:string) {
  const verdict=html.match(/<h2\b[^>]*class=["'][^"']*portrait-verdict[^"']*["'][^>]*>([\s\S]*?)<\/h2>/i)?.[1];
  const lived=html.match(/<div\b[^>]*class=["']portrait-lived["'][^>]*>([\s\S]*?)<\/div>/i)?.[1];
  if(!verdict||!lived)return null;
  // New readings identify their sections explicitly. Editorial reordering
  // must never turn the suggested dialogue into the supposed problem.
  const parts=new Map([...lived.matchAll(/<section\b[^>]*data-reading-part=["']([^"']+)["'][^>]*>([\s\S]*?)<\/section>/gi)].map(x=>[x[1],{
    title:readingText(x[2].match(/<h3\b[^>]*>([\s\S]*?)<\/h3>/i)?.[1]??''),
    paragraphs:[...x[2].matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/gi)].map(p=>readingText(p[1])).filter(Boolean)
  }]));
  if(parts.size){
    const motive=parts.get('motive'),scene=parts.get('scene'),cost=parts.get('cost');
    return motive?.paragraphs.length&&scene?.paragraphs.length&&cost?.paragraphs.length
      ? {verdict:readingText(verdict),motive,scene,cost}:null;
  }
  // Preserve reports generated before explicit section markers were added.
  const sections=[...lived.matchAll(/<h3\b[^>]*>([\s\S]*?)<\/h3>([\s\S]*?)(?=<h3\b|$)/gi)].map(x=>({
    title:readingText(x[1]),paragraphs:[...x[2].matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/gi)].map(p=>readingText(p[1])).filter(Boolean)
  }));
  if(sections.length<4)return null;
  return {verdict:readingText(verdict),motive:sections[0],scene:sections[2],cost:sections[3]};
}
