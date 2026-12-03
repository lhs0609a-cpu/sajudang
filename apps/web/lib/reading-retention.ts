import {track,READING_RELEASE} from './track';
import {useSession} from './store';
export {READING_RELEASE,readingOpen} from './track';
type Name='reading_open'|'reading_value'|'reading_choice'|'reading_feedback'|'reading_request'|'reading_price';
export function readingEvent(name:Name,screen:'a7'|'d0'|'d1',stage:number,yes?:number,ms?:number){
 if(typeof window==='undefined'||(screen!=='a7'&&window.location.pathname!=='/pay'))return;
 if(useSession.getState().cur!=='pungun')return;
 track(name,screen,{n:READING_RELEASE,stage,yes,ms});
}
