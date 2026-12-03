export type ReadingIntent = {chartId: string; lensId: string; concern: string; question: string; title: string; tier: string; tierId?: string; chapterId?: string; includedInSubscription?:boolean; excerpt?:string; deliverable?:string; reflection?:string;mbti?:string; at: number};
const KEY = 'sd.reading-intent';
let unsavedIntent: ReadingIntent | null = null;
let intentCleared = false;
export function clearReadingIntent() {
  intentCleared = true;
  unsavedIntent = null;
  try { sessionStorage.removeItem(KEY); } catch {}
}
export function saveReadingIntent(intent: Omit<ReadingIntent, 'at'>) {
  intentCleared = false;
  const value = {...intent, at: Date.now()};
  try { sessionStorage.setItem(KEY, JSON.stringify(value)); unsavedIntent = null; }
  catch { unsavedIntent = value; }
}
export function loadReadingIntent(chartId: string | null, lensId: string, concern: string): ReadingIntent | null {
  if (intentCleared) return null;
  try {
    const value = unsavedIntent ?? JSON.parse(sessionStorage.getItem(KEY) ?? 'null');
    if (value?.chartId !== chartId || value?.lensId !== lensId || value?.concern !== concern || typeof value.at !== 'number' || !Number.isFinite(value.at) || value.at > Date.now()+60000 || Date.now() - value.at > 24 * 60 * 60 * 1000) return null;
    if (![value.question, value.title, value.tier].every(v => typeof v === 'string' && v.length > 0 && v.length < 400)) return null;
    if ([value.excerpt,value.deliverable].some(v=>v!==undefined&&(typeof v!=='string'||v.length>2000)))return null;
    if(value.reflection!==undefined&&(typeof value.reflection!=='string'||value.reflection.length>400))return null;
    if(value.mbti!==undefined&&(typeof value.mbti!=='string'||!/^[EI][SN][TF][JP]$/.test(value.mbti)))return null;
    return value;
  } catch { return null; }
}
