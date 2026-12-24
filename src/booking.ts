export const services=[
 {id:'cut',name:'Мужская стрижка',price:2200,duration:60},
 {id:'beard',name:'Моделирование бороды',price:1400,duration:45},
 {id:'ritual',name:'Стрижка и борода',price:3200,duration:90},
 {id:'shave',name:'Бритьё шаветтой',price:1800,duration:45}
] as const;
export const masters=[{id:'kirill',name:'Кирилл Волков'},{id:'lev',name:'Лев Данилов'},{id:'mark',name:'Марк Савин'}] as const;
export function dayMsk(now=Date.now(),offset=0){return new Date(now+(offset*24+3)*3600000).toISOString().slice(0,10)}
export function slots(day:string,service:string,master:string,now=Date.now()):string[]{
 const s=services.find(x=>x.id===service),m=masters.findIndex(x=>x.id===master);
 if(!s||m<0||!/^\d{4}-\d{2}-\d{2}$/.test(day)||day<dayMsk(now)||day>dayMsk(now,21))return [];
 const zero=Date.parse(day+'T00:00:00+03:00');if(!Number.isFinite(zero)||dayMsk(zero)!==day)return [];
 const out:string[]=[];for(let i=0,t=600;t+s.duration<=1200;t+=30,i++){
  if((i+m+Number(day.slice(-2)))%5!==0 && zero+t*60000>now+30*60000)out.push(String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0'))
 }return out
}
export function localDate(day:string){return new Intl.DateTimeFormat('ru-RU',{timeZone:'Europe/Moscow',day:'numeric',month:'long',year:'numeric'}).format(new Date(day+'T12:00:00+03:00'))}
export const rub=(n:number)=>n.toLocaleString('ru-RU')+' ₽';
