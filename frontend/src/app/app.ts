import {staminaEvents, staminaTotal} from './stamina';
import {tiers,factors,seventh,relationTotal,mapCells,baseCells} from './progression';
import { Component, signal, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { DecimalPipe, DatePipe } from '@angular/common';

@Component({selector:'app-root', imports:[FormsModule, DecimalPipe, DatePipe], templateUrl:'./app.html', styleUrl:'./app.scss'})
export class App implements OnInit {
  staminaEvents=staminaEvents; staminaDays=3; staminaBlood=0; staminaGold=true; staminaQuery=''; staminaView='total'; staminaSort='name'; staminaCustom:number|null=null; staminaPacks:Record<string,number>={}; staminaSelected=0; staminaCurrent=0;
  staminaFree(e:typeof staminaEvents[number]){return e.free ?? (this.staminaCustom===null?null:Math.max(0,Math.floor(Number(this.staminaCustom)||0)));}
  staminaBonus(e:typeof staminaEvents[number]){return e.blood[this.staminaBlood]||0;}
  staminaPurchased(e:typeof staminaEvents[number]){return this.staminaGold?e.pack*Math.min(e.limit,Math.max(0,Math.floor(Number(this.staminaPacks[e.name]??e.limit)||0))):0;}
  staminaResult(e:typeof staminaEvents[number]){return staminaTotal(this.staminaFree(e),this.staminaBonus(e),this.staminaPurchased(e),this.staminaDays);}
  staminaRows(){return this.staminaEvents.filter(e=>e.name.toLowerCase().includes(this.staminaQuery.toLowerCase())).sort((a,b)=>this.staminaSort==='total'?(this.staminaResult(b)??-1)-(this.staminaResult(a)??-1):this.staminaSort==='free'?(this.staminaFree(b)??-1)-(this.staminaFree(a)??-1):a.name.localeCompare(b.name));}
  staminaMinutes(){const e=this.staminaEvents[this.staminaSelected];return e.max===null||e.regen===null?null:Math.ceil(Math.max(0,e.max-Math.max(0,Number(this.staminaCurrent)||0))/e.regen)*e.interval;}

  equipmentTiers=tiers; equipmentFactors=factors; equipmentStock=tiers.map(()=>[0,0,0]); equipmentTarget=6; equipmentQuantity=1;
  equipmentResult(){const target=Number(this.equipmentTarget),qty=Math.max(1,Math.floor(Number(this.equipmentQuantity)||1));return ['Badge','Weapon','Armor'].map((name,j)=>{const stock=this.equipmentStock.map(r=>Math.max(0,Math.floor(Number(r[j])||0)));const available=stock.slice(0,target+1).reduce((s,n,i)=>s+n*factors[i],0),required=qty*factors[target];const remaining=stock.slice();if(available>=required){for(let i=0;i<target;i++){const n=Math.floor(remaining[i]/(factors[i+1]/factors[i]));remaining[i]%=factors[i+1]/factors[i];remaining[i+1]+=n;}remaining[target]-=qty;}return {name,available,required,missing:Math.max(0,required-available),possible:Math.floor(available/factors[target]),remaining,ready:available>=required};});}
  loverCharm=10000; loverCompliment=true; loverBloodline=true; loverDecor=0; loverDaily=1; loverSaved=0; loverFour=4; loverSevenStart=1; loverSevenTarget=225; loverInvites=0; loverDeadline=365;
  loverResult(){const c=Math.max(0,Number(this.loverCharm)||0),bonus=(this.loverCompliment?10:0)+(this.loverBloodline?10:0)+Math.max(0,Number(this.loverDecor)||0);const ball=Math.floor(67*c*(c+100)/1000*(1+bonus/100));const start=Math.max(1,Math.min(225,Math.floor(Number(this.loverSevenStart)||1))),end=Math.max(start,Math.min(225,Math.floor(Number(this.loverSevenTarget)||1)));const seven=seventh.slice(start,end).reduce((a,b)=>a+b,0),four=relationTotal*Math.max(0,Math.min(4,Math.floor(Number(this.loverFour)||0))),remaining=Math.max(0,seven+four-Math.max(0,Number(this.loverSaved)||0)),daily=ball*Math.max(0,Number(this.loverDaily)||0),visits=ball?Math.ceil(remaining/ball):null;return {ball,bonus,seven,four,remaining,daily,visits,days:daily?Math.ceil(Math.max(0,remaining-ball*Math.max(0,Number(this.loverInvites)||0))/daily):null,extra:ball?Math.max(0,Math.ceil((remaining-daily*Math.max(0,Number(this.loverDeadline)||0))/ball)):null,buff:end*.2};}
  chessCells=mapCells; chessBases=baseCells; chessTeams=[{name:'Our Alliance',color:'#4089ff'},{name:'Alliance 2',color:'#e64c4c'},{name:'Alliance 3',color:'#f3c442'},{name:'Alliance 4',color:'#a768dd'},{name:'Alliance 5',color:'#ed9145'},{name:'Alliance 6',color:'#37c8a7'}]; chessActive=0; chessMode='paint'; chessOpacity=.45; chessZoom=1; chessOwners:Record<string,number>={}; chessMarks:Record<string,string>={}; chessHistory:string[]=[]; chessDown=false; chessLast=''; chessStatus='';
  chessSnapshot(){return JSON.stringify({owners:this.chessOwners,marks:this.chessMarks,teams:this.chessTeams});}
  chessRestore(raw:string){const d=JSON.parse(raw);this.chessOwners=d.owners||{};this.chessMarks=d.marks||{};if(Array.isArray(d.teams)&&d.teams.length)this.chessTeams=d.teams;}
  chessLoad(){try{const raw=localStorage.getItem('crown-chess-v92');if(raw)this.chessRestore(raw);}catch{}}
  chessSave(){try{localStorage.setItem('crown-chess-v92',this.chessSnapshot());this.chessStatus='Saved in this browser';}catch{this.chessStatus='Could not save';}}
  chessUndo(){const raw=this.chessHistory.pop();if(raw)this.chessRestore(raw);}
  chessPaint(id:string){if(this.chessLast===id)return;this.chessLast=id;if(this.chessMode==='base'&&!this.chessBases.includes(id))return;if(this.chessMode==='paint'&&this.chessBases.includes(id))return;if(this.chessMode==='erase'){delete this.chessOwners[id];delete this.chessMarks[id];}else if(this.chessMode==='paint'||this.chessMode==='base'){this.chessOwners[id]=this.chessActive;}else{this.chessMarks[id]=this.chessMode==='target'?'⚑':'⛨';}}
  chessStart(id:string){this.chessHistory.push(this.chessSnapshot());this.chessDown=true;this.chessLast='';this.chessPaint(id);}
  chessMove(id:string){if(this.chessDown)this.chessPaint(id);}
  chessCount(i:number){return Object.values(this.chessOwners).filter(n=>n===i).length;}
  francisOpen=signal(false); francisHp=signal(100); francisHits=signal(this.francisRead('hits')); francisKos=signal(this.francisRead('kos')); francisImpact=signal(false); francisSound=signal(true);
  private impactTimer?: ReturnType<typeof setTimeout>;
  private reviveTimer?: ReturnType<typeof setTimeout>;
  francisRead(key:string){try{return Math.max(0,Number(localStorage.getItem('francis-'+key))||0);}catch{return 0;}}
  francisSave(){try{localStorage.setItem('francis-hits',String(this.francisHits()));localStorage.setItem('francis-kos',String(this.francisKos()));}catch{}}
  francisPhrase(){return ["Tell my crew I died looking ugly","Not the fish again...","Have mercy!","That fish smells like my breath","You'll regret this!","This is mutiny!","Stop that!","Put that fish down!","How dare you!","Excuse me?!","I'm the captain here!"][this.francisHp()/10];}
  francisAchievements(){return [{name:'Fish Happens',ok:this.francisHits()>=1},{name:'First Knockout',ok:this.francisKos()>=1},{name:'Certified Fish Slapper',ok:this.francisHits()>=100},{name:'Pirate Bully',ok:this.francisHits()>=500},{name:'The Codfather',ok:this.francisHits()>=1000},{name:'Something Smells Fishy',ok:this.francisKos()>=100},{name:'Looking Ugly',ok:this.francisKos()>=250}];}
  slapFrancis(){if(!this.francisHp())return;this.francisHp.update(h=>h-10);this.francisHits.update(h=>h+1);this.francisImpact.set(true);clearTimeout(this.impactTimer);this.impactTimer=setTimeout(()=>this.francisImpact.set(false),220);if(this.francisSound())this.playFrancisSound();if(!this.francisHp()){this.francisKos.update(n=>n+1);this.reviveTimer=setTimeout(()=>this.reviveFrancis(),10000);}this.francisSave();}
  reviveFrancis(){clearTimeout(this.reviveTimer);this.francisHp.set(100);this.francisImpact.set(false);}
  playFrancisSound(){try{const ctx=new AudioContext();const b=ctx.createBuffer(1,Math.floor(ctx.sampleRate*.12),ctx.sampleRate);const d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/(d.length*.16))*.3;const src=ctx.createBufferSource();src.buffer=b;src.connect(ctx.destination);src.onended=()=>{void ctx.close();};src.start();}catch{}}

  personal=signal<any[]>([]); personalAccount='Main'; resource='Edicts'; customResource=''; resourceNote=''; resourceGoal=0; resourceOpening=0; period='month'; txDate=this.localDay(); txAmount=1; txType='income'; txSource='Daily rewards'; txNote=''; offerName=''; offerQty=1; offerPrice=0; offerLimit=1; offerCurrency='Gold'; knightName=''; knightLevel=1; knightTalents=0; knightStrength=0; knightIntellect=0; knightLeadership=0; knightCharisma=0; personalStatus=signal(''); eventStatus=signal(''); eventSaving=signal(false);
  localDay(){const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;}
  async loadPersonal(){try{this.personal.set(await this.api('companion/personal'));this.selectResource();}catch(e){this.personalStatus.set(String(e));}}
  records(kind:string){return this.personal().filter(r=>r.kind===kind&&r.game_account===this.personalAccount);}
  resourceNames(){return [...new Set(['Edicts','Armor',...this.auraTypes.map(a=>this.auraNames[a]),'Gold','Silver','Grain','Talent EXP',...this.records('resource').map(r=>r.payload.name)])];}
  resourceRecord(){return this.records('resource').find(r=>r.payload.name===this.resource);}
  selectResource(){const p=this.resourceRecord()?.payload;this.resourceNote=p?.note??'';this.resourceGoal=p?.goal??0;this.resourceOpening=p?.opening??0;}
  async writePersonal(kind:string,payload:any,id=''){this.personalStatus.set('');try{await this.api('companion/personal'+(id?'/'+id:''),{method:id?'PUT':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({game_account:this.personalAccount,kind,payload})});await this.loadPersonal();this.personalStatus.set('Saved');return true;}catch(e){this.personalStatus.set(String(e));return false;}}
  async removePersonal(r:any){if(!confirm('Delete this record?'))return;try{await this.api('companion/personal/'+r.id,{method:'DELETE'});await this.loadPersonal();}catch(e){this.personalStatus.set(String(e));}}
  async addResource(){const name=this.customResource.trim();if(!name||this.resourceNames().includes(name))return;if(await this.writePersonal('resource',{name,note:'',goal:0,opening:0})){this.resource=name;this.customResource='';this.selectResource();}}
  saveResource(){return this.writePersonal('resource',{name:this.resource,note:this.resourceNote,goal:this.resourceGoal,opening:this.resourceOpening},this.resourceRecord()?.id);}
  saveTransaction(){if(!this.txDate||!Number.isFinite(this.txAmount)||this.txAmount<=0)return;return this.writePersonal('transaction',{resource:this.resource,date:this.txDate,amount:this.txAmount,type:this.txType,source:this.txSource,note:this.txNote});}
  transactions(){const manual=this.records('transaction').filter(r=>r.payload.resource===this.resource);const events=this.events().filter(e=>e.game_account===this.personalAccount).map(e=>({id:e.id,kind:'event',payload:{date:e.date,type:'income',source:'Event',note:e.event_name,amount:this.resource==='Edicts'?e.edicts:this.resource==='Armor'?e.armor:this.auraNames[e.aura_type]===this.resource?e.aura:0}})).filter(e=>e.payload.amount>0);return [...manual,...events].sort((a,b)=>b.payload.date.localeCompare(a.payload.date));}
  total(type:string){return this.transactions().filter(r=>r.payload.type===type).reduce((s,r)=>s+Number(r.payload.amount),0);}
  balance(){return Number(this.resourceRecord()?.payload.opening??0)+this.total('income')-this.total('expense');}
  bucket(day:string,period:string){if(period==='year')return day.slice(0,4);if(period==='month')return day.slice(0,7);if(period==='day')return day;const d=new Date(day+'T00:00:00Z');d.setUTCDate(d.getUTCDate()-((d.getUTCDay()+6)%7));return d.toISOString().slice(0,10);}
  resourceStats(){const map=new Map<string,{name:string,income:number,expense:number}>();for(const r of this.transactions()){const p=r.payload,k=this.bucket(p.date,this.period);const v=map.get(k)??{name:k,income:0,expense:0};if(p.type==='income')v.income+=Number(p.amount);else v.expense+=Number(p.amount);map.set(k,v);}return [...map.values()].sort((a,b)=>b.name.localeCompare(a.name));}
  dailyAverage(){const rows=this.transactions();if(!rows.length)return 0;const days=Math.max(1,Math.floor((Date.parse(this.localDay())-Date.parse(rows[rows.length-1].payload.date))/86400000)+1);return this.total('income')/days;}
  offers(){return this.records('offer').filter(r=>r.payload.resource===this.resource);}
  saveOffer(){if(!this.offerName.trim()||this.offerQty<=0||this.offerPrice<0||this.offerLimit<=0)return;return this.writePersonal('offer',{resource:this.resource,name:this.offerName,qty:this.offerQty,price:this.offerPrice,limit:this.offerLimit,currency:this.offerCurrency});}
  purchased(o:any){return this.records('transaction').filter(r=>r.payload.offer===o.id&&r.payload.date.startsWith(this.localDay().slice(0,7))).length;}
  buyOffer(o:any){if(this.purchased(o)>=o.payload.limit)return;return this.writePersonal('transaction',{resource:this.resource,date:this.localDay(),amount:o.payload.qty,type:'income',source:'Purchase',offer:o.id,currency:o.payload.currency,cost:o.payload.price,note:o.payload.name});}
  potential(currency:string){return this.offers().filter(o=>o.payload.currency===currency).reduce((s,o)=>s+o.payload.qty*o.payload.limit,0);}
  purchaseCost(currency:string){return this.offers().filter(o=>o.payload.currency===currency).reduce((s,o)=>s+o.payload.price*o.payload.limit,0);}
  savePersonalKnight(){if(!this.knightName.trim())return;return this.writePersonal('knight',{name:this.knightName,level:this.knightLevel,talents:this.knightTalents,strength:this.knightStrength,intellect:this.knightIntellect,leadership:this.knightLeadership,charisma:this.knightCharisma});}
  duplicateEvent(e:any){this.editEvent(e);this.editId='';this.eventStatus.set('Copy ready to save');}

  page = signal('Dashboard'); error = signal(''); loading = signal(false);
  rows = signal<any[]>([]); servers = signal<any[]>([]); knights = signal<any[]>([]);
  profile = signal<any>(null); result = signal<any>(null); selected = signal<string[]>([]);
  server = ''; knight = ''; metric = 'total_attributes'; query = ''; comparisonType = 'players';
  fields = ['strength_talents','talent_stars','level','book_bonus','charm'];
  calc: Record<string,number> = {strength_talents:0,talent_stars:0,level:500,book_bonus:0,charm:0};
  dark = signal(true); sortKey = signal('rank'); descending = signal(false); tableQuery = signal('');
  icons: Record<string,string> = {'Dashboard':'▦','Players':'♟','Knights':'♞','Servers':'▤','Alliances':'⚑','Player rankings':'↗','Knight rankings':'♜','Compare':'⇄','Calculators':'＋','Data import':'⇧','Game guide':'◇','Growth planner':'↗'};
  pages = ['Dashboard','Players','Knights','Servers','Alliances','Player rankings','Knight rankings','Compare','Calculators','Data import','Game guide','Growth planner'];
  metrics = ['total_attributes','knight_power','total_talents','attributes_per_talent'];
  metricLabel(m:string){return ({total_attributes:'Total attributes',knight_power:'Knight power',total_talents:'Total talents',attributes_per_talent:'Attributes per talent'} as Record<string,string>)[m] ?? m;}
  profileMetric = 'total_attributes';
  manageName=''; manageServer=''; manageAlliance=''; managePlayer=''; manageKnight=''; managePlayers=signal<any[]>([]); manageAlliances=signal<any[]>([]); managementMessage=signal('');
  async loadManagement(){this.managePlayers.set(await this.api('players'));this.manageAlliances.set(await this.api('alliances'));}
  selectManagedPlayer(){const p=this.managePlayers().find(x=>x.player_id===this.managePlayer);this.manageName=p?.name??'';this.manageServer=p?.server_id??'';this.manageAlliance=p?.alliance_id??'';}
  async saveManagedPlayer(){await this.run(async()=>{const p=await this.api('management/player',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({player_id:this.managePlayer||null,name:this.manageName,server_id:this.manageServer,alliance_id:this.manageAlliance||null})});await this.loadManagement();this.managePlayer=p.player_id;this.managementMessage.set('Player saved');});}
  async saveManagedKnight(){await this.run(async()=>{await this.api('management/knight',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({player_id:this.managePlayer,name:this.manageKnight})});this.managementMessage.set('Knight assigned');});}
  screenshots:File[]=[]; scans=signal<any[]>([]); ownedKnights=signal<any[]>([]);
  chooseScreens(event:Event){this.screenshots=Array.from((event.target as HTMLInputElement).files??[]).slice(0,10);this.scans.set([]);}
  scanFields(s:any):string[]{return s.kind==='players'?['state_power']:['total_attributes','knight_power','total_talents','level','strength_attributes','intellect_attributes','leadership_attributes','charisma_attributes'];}
  async scanScreens(){await this.run(async()=>{this.scans.set([]);for(const file of this.screenshots){try{const r=await this.api('management/screenshot',{method:'POST',body:file,headers:{'Content-Type':'application/octet-stream'}});this.scans.update(a=>[...a,{...r,name:file.name,kind:r.kind==='unknown'?'':r.kind,server:r.identity?.server??'',player:r.identity?.player??'',knight:r.identity?.knight??'',date:new Date().toISOString(),saved:false}]);}catch(e){this.scans.update(a=>[...a,{name:file.name,error:String(e)}]);}}});}
  async saveScan(s:any){await this.run(async()=>{const fields:any={};for(const k of this.scanFields(s)){if(String(s.fields[k]??'').trim())fields[k]=String(s.fields[k]).trim();}const r=await this.api('management/screenshot/confirm',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:s.kind,server:s.server,player:s.player,knight:s.knight,recorded_at:s.date,fields})});s.saved=true;s.message=r.duplicate?'Already saved':'Saved successfully';this.scans.update(a=>[...a]);this.servers.set(await this.api('servers'));await this.loadManagement();});}
  uploadFile:File|null=null; importKind="players"; importResult=signal<any>(null);
  pageIndex=signal(0); pageSize=25; allianceFilter=''; chartHover=signal('');
  groups=[{name:'Overview',pages:['Dashboard','Players','Knights','Servers','Alliances']},{name:'Analytics',pages:['Player rankings','Knight rankings','Compare','Calculators']},{name:'Game tools',pages:['Growth planner','Game guide','Knight equipment','Lover relations','Alliance Chessboard','Event stamina']},{name:'Personal',pages:['My events','Resources','My knights','Vittori & Heirs','Feedback']},{name:'Management',pages:['Data import']}];
  attributeMode='absolute';
  attributeParts(latest:any){return [{name:'Strength',key:'strength_attributes',color:'#e88a40'},{name:'Intellect',key:'intellect_attributes',color:'#7399dc'},{name:'Leadership',key:'leadership_attributes',color:'#59b49b'},{name:'Charisma',key:'charisma_attributes',color:'#b48bdb'}].map(a=>({...a,value:latest?.[a.key] == null ? null : Number(latest[a.key])}));}
  attributeSum(latest:any){return this.attributeParts(latest).reduce((sum,a)=>sum+(a.value??0),0);}
  attributeShare(latest:any,value:number|null){return value==null?0:100*value/Math.max(1,this.attributeSum(latest));}
  attributeRing(latest:any){let offset=0;const parts=this.attributeParts(latest).map(a=>{const start=offset;offset+=this.attributeShare(latest,a.value);return `${a.color} ${start}% ${offset}%`;});return this.attributeSum(latest)>0?'conic-gradient('+parts.join(',')+')':'var(--soft)';}
  completeAttributes(latest:any){return this.attributeParts(latest).every(a=>a.value!==null);}
  encounterMonths=['January','February','March','April','May','June','July','August','September','October','November','December'];
  encounterKnights=['Anthony','Brad','Rose','Plato','Leonidas','Archimedis','Hannibal','Aspasia','Mulan','Thales','Biggus Dickus','Sokrates'];
  mountStages=['Horse / Boar','Bison / Goat','White Rhino','Deer','Elephant','War Bear','Lion','Warg','Tiger'];
  plan={stars:22800,current:400,target:500,aura:170,charm:10000,targetCharm:20000,book:0};
  validPlan(){const p=this.plan;return Object.values(p).every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0)&&p.current>=1&&p.target>=p.current&&p.targetCharm>=p.charm;}
  talentAt(level:number){return this.plan.stars/10*(100+3*(level-1)+(level-1)**2)*(1+this.plan.aura/100);}
  powerAt(level:number){return this.plan.stars*level*20+100*Math.sqrt(this.plan.book);}
  loverAt(charm:number,ballroom:boolean){return (ballroom?67:3)*charm*(charm+100)/1000;}
  planFields=[{key:'stars',label:'Talent stars (strength stars for power)'},{key:'current',label:'Current level'},{key:'target',label:'Target level'},{key:'aura',label:'Illustrative talent bonus uplift (%)'},{key:'book',label:'Strength book bonus'},{key:'charm',label:'Current charm'},{key:'targetCharm',label:'Target charm'}] as const;
  account=signal<any>(null); events=signal<any[]>([]); rewardTable=signal<any>({});
  auth={username:'',email:'',password:''}; registering=false; personalError=signal('');
  auraTypes=['Sword','Helmet','Wax Seal','Crown','Book','Shield'];
  eventForm={event_name:'',event:'king',placement:1,aura_type:'Sword',game_account:'Main',date:new Date().toISOString().slice(0,10)}; editId=''; eventFilter='';
  async loadEvents(){this.personalError.set('');try{this.rewardTable.set(await this.api('companion/rewards'));this.account.set(await this.api('companion/me'));this.events.set(await this.api('companion/events'));this.gameAccounts.set(await this.api('companion/game-accounts'));this.catalog.set(await this.api('companion/catalog'));}catch{this.account.set(null);this.events.set([]);}}
  async authenticate(){this.personalError.set('');try{await this.api('companion/'+(this.registering?'register':'login'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(this.auth)});this.auth.password='';await this.loadEvents();if(this.account())await this.loadPersonal();}catch(e){this.personalError.set(String(e));}}
  async logout(){try{await this.api('companion/logout',{method:'POST'});this.account.set(null);this.events.set([]);this.gameAccounts.set([]);this.eventFilter='';this.editId='';}catch(e){this.personalError.set(String(e));}}
  rewardKeys(){return Object.keys(this.rewardTable());}
  rewardPreview(){return (this.rewardTable()[this.eventForm.event]??[]).find((r:any)=>this.eventForm.placement>=r.min&&this.eventForm.placement<=r.max);}
  gameAccounts=signal<string[]>([]); catalog=signal<Record<string,string>>({}); newGame=''; monthFilter=''; nameFilter=''; auraFilter=''; yearFilter=new Date().getFullYear(); chartMetric='aura';
  auraNames:Record<string,string>={'Sword':'Holy Sword','Helmet':'Helmet of Light','Wax Seal':'Imprint of Thought','Crown':'Crown','Book':'Book of Sages','Shield':'Shield of Glory','None':'None'};
  auraColors:Record<string,string>={'Sword':'#e27c76','Helmet':'#719ee0','Wax Seal':'#b18bdf','Crown':'#e5b94f','Book':'#6ab99a','Shield':'#dd9a65'};
  catalogNames(){return Object.keys(this.catalog());}
  async addGame(){try{await this.api('companion/game-accounts',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:this.newGame})});this.eventForm.game_account=this.newGame.trim();this.newGame='';await this.loadEvents();}catch(e){this.personalError.set(String(e));}}
  baseEvents(){return this.events().filter(e=>(!this.eventFilter||e.game_account===this.eventFilter)&&(!this.nameFilter||e.event_name===this.nameFilter)&&(!this.auraFilter||e.aura_type===this.auraFilter));}
  filteredEvents(){return this.baseEvents().filter(e=>!this.monthFilter||e.date.startsWith(this.monthFilter));}
  inventory(name:string,key:string){return this.events().filter(e=>e.game_account===name).reduce((s,e)=>s+Number(e[key]??0),0);}
  monthly(){return Array.from({length:12},(_,i)=>({name:new Date(2000,i,1).toLocaleString('en',{month:'short'}),value:this.baseEvents().filter(e=>e.date.startsWith(this.yearFilter+'-'+String(i+1).padStart(2,'0'))).reduce((s,e)=>s+Number(e[this.chartMetric]??0),0)}));}
  monthlyMax(){return Math.max(1,...this.monthly().map(m=>m.value));}
  feedback=signal<any[]>([]); feedbackTitle=''; feedbackBody='';
  async loadFeedback(){try{this.feedback.set(await this.api('companion/feedback'));}catch(e){this.personalError.set(String(e));}}
  async postFeedback(){try{await this.api('companion/feedback',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:this.feedbackTitle,body:this.feedbackBody})});this.feedbackTitle='';this.feedbackBody='';await this.loadFeedback();}catch(e){this.personalError.set(String(e));}}
  serverGroups=['1–400','401–800','801–1000','1001–1200','1201–1400','Other']; serverGroupFilter='';
  serverGroup(r:any){const n=Number(String(r.server|| (r.server_id?this.serverName(r.server_id):r.name)||'').match(/^(?:MS-|S-)?(\d+)$/i)?.[1]);return n>=1&&n<=400?this.serverGroups[0]:n>=401&&n<=800?this.serverGroups[1]:n>=801&&n<=1000?this.serverGroups[2]:n>=1001&&n<=1200?this.serverGroups[3]:n>=1201&&n<=1400?this.serverGroups[4]:'Other';}
  mobileMenu=false;
  rewardSum(key:string){return this.filteredEvents().reduce((s,e)=>s+Number(e[key]??0),0);}
  auraSum(type:string){return this.filteredEvents().filter(e=>e.aura_type===type).reduce((s,e)=>s+e.aura,0);}
  async saveEvent(){if(this.eventSaving())return;this.eventSaving.set(true);this.eventStatus.set('Saving…');try{await this.api('companion/events'+(this.editId?'/'+this.editId:''),{method:this.editId?'PUT':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(this.eventForm)});this.editId='';await this.loadEvents();this.eventStatus.set('Event saved');}catch(e){this.eventStatus.set(String(e));}finally{this.eventSaving.set(false);}}
  editEvent(e:any){this.editId=e.id;this.eventForm={event_name:e.event_name||'',event:e.event,placement:e.placement,aura_type:e.aura_type,game_account:e.game_account,date:e.date};}
  async deleteEvent(e:any){if(!confirm('Delete this event?'))return;try{await this.api('companion/events/'+e.id,{method:'DELETE'});await this.loadEvents();}catch(err){this.personalError.set(String(err));}}
  vittori=50; intimacy=100000; heirPercent=96;
  vittoriCosts=[7000,8000,9000,10000,12000,14000,16000,18000,20000,22000,24000,26000,28000,30000,32000,34000,36000,38000,40000,42000,44000,46000,48000,50000,52000,55000,58000,61000,64000,67000,70000,73000,76000,79000,82000,85000,88000,91000];
  vittoriCost(){return this.vittoriCosts[this.vittori-13]??null;}
  vittoriDecor(){return Math.floor((this.vittori-1)/3)+1;}
  vittoriHeir(){return this.vittori<=2?2:Math.ceil((this.vittori-2)/3)*6;}
  vittoriTalent(start:number){return Math.max(0,Math.min(4,Math.floor((this.vittori-start)/12)+1));}
  heirPower(mult:number){return this.intimacy*mult*(1+this.heirPercent/100);}
  private requestId = 0;
  async api(path:string, options?:RequestInit) { const response=await fetch('/api/'+path,options); if(!response.ok) throw new Error('API request failed ('+response.status+'): '+await response.text()); return response.json(); }
  async ngOnInit(){ this.chessLoad(); this.dark.set(localStorage.getItem('crown-theme')!=='light'); try { this.servers.set(await this.api('servers')); this.knights.set(await this.api('knights')); } catch { this.error.set('Backend unavailable. Start FastAPI and check PostgreSQL.'); } await this.navigate('Dashboard'); }
  async run(action:()=>Promise<void>){ const id=++this.requestId; this.loading.set(true); this.error.set(''); try {await action();} catch(e){if(id===this.requestId)this.error.set(String(e));} finally {if(id===this.requestId)this.loading.set(false);} }
  async navigate(page:string){this.mobileMenu=false;this.serverGroupFilter='';this.page.set(page);this.pageIndex.set(0);this.allianceFilter='';this.server='';this.tableQuery.set('');this.sortKey.set('rank');this.descending.set(false);this.profile.set(null);this.result.set(null);this.selected.set([]);await this.refresh();if(['My events','Feedback','Resources','My knights'].includes(page))await this.loadEvents();if(['Resources','My knights'].includes(page)&&this.account())await this.loadPersonal();if(page==='Feedback')await this.loadFeedback();if(page==='Data import')await this.run(()=>this.loadManagement());}
  async refresh(){const page=this.page(); this.rows.set([]); this.pageIndex.set(0); await this.run(async()=>{const p=new URLSearchParams(); if(this.server)p.set('server_id',this.server); if(this.knight)p.set('knight_id',this.knight); p.set('metric',this.metric); let path=''; switch(page){case 'Dashboard':case 'Player rankings':path='rankings/players?'+p;break;case 'Knight rankings':path='rankings/knights?'+p;break;case 'Servers':path='servers';break;case 'Alliances':path='alliances';break;case 'Players':path='players?q='+encodeURIComponent(this.query);break;case 'Knights':path='player-knights';break;case 'Compare':path=this.comparisonType==='players'?'players':'player-knights';break;} if(path){const data=await this.api(path);if(this.page()===page)this.rows.set(data);}});}
  async open(row:any){const owned=row.player_knight_id;this.profileMetric='total_attributes';this.chartHover.set('');this.page.set(owned?'Knight profile':'Player profile');this.profile.set(null);await this.run(async()=>this.profile.set(await this.api(owned?'player-knights/'+owned:'players/'+row.player_id)));}
  toggle(id:string){this.selected.update(ids=>ids.includes(id)?ids.filter(x=>x!==id):[...ids,id].slice(0,20));}
  async compare(){await this.run(async()=>{const p=new URLSearchParams();this.selected().forEach(id=>p.append('ids',id));p.set('metric',this.metric);this.result.set(await this.api('compare/'+this.comparisonType+'?'+p));});}
  async calculate(){await this.run(async()=>this.result.set(await this.api('calculators',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(this.calc)})));}
  serverName(id:string){return this.servers().find(s=>s.server_id===id)?.name ?? id;}
  toggleTheme(){this.dark.update(v=>!v);localStorage.setItem('crown-theme',this.dark()?'dark':'light');}
  sort(key:string){if(this.sortKey()===key)this.descending.update(v=>!v);else{this.sortKey.set(key);this.descending.set(false);}}
  visibleRows(){const q=this.tableQuery().trim().toLowerCase();const key=this.sortKey();return this.rows().filter(r=>(!this.serverGroupFilter||this.serverGroup(r)===this.serverGroupFilter)&&(this.page()!=='Players'||((!this.server||r.server_id===this.server)&&(!this.allianceFilter||r.alliance===this.allianceFilter)))&&[r.name,r.player,r.alliance,r.server,r.tag,r.region].some(v=>String(v??'').toLowerCase().includes(q))).slice().sort((a,b)=>{const x=a[key],y=b[key];if(x==null)return y==null?0:1;if(y==null)return -1;const c=typeof x==='number'&&typeof y==='number'?x-y:String(x).localeCompare(String(y),undefined,{numeric:true});return this.descending()?-c:c;});}
  chooseFile(event:Event){this.uploadFile=(event.target as HTMLInputElement).files?.[0]??null;this.importResult.set(null);}
  async upload(commit:boolean){if(!this.uploadFile)return;const file=this.uploadFile;await this.run(async()=>{const p=new URLSearchParams({filename:file.name,kind:this.importKind,commit:String(commit)});this.importResult.set(await this.api('management/upload?'+p,{method:'POST',body:file,headers:{'Content-Type':'application/octet-stream'}}));});}
  prevPage=(n:number)=>Math.max(0,n-1); nextPage=(n:number)=>n+1;
  pageCount(){return Math.max(1,Math.ceil(this.visibleRows().length/this.pageSize));}
  observedCount(){return this.rows().filter(r=>r.value!=null).length;}
  pagedRows(){const rows=this.visibleRows();const start=Math.min(this.pageIndex(),Math.max(0,Math.ceil(rows.length/this.pageSize)-1))*this.pageSize;return rows.slice(start,start+this.pageSize);}
  allianceTags(){return [...new Set(this.rows().filter(r=>!this.server||r.server_id===this.server).map(r=>r.alliance).filter(Boolean))].sort();}
  exportCsv(){const rows=this.visibleRows();const keys=['rank','name','player','alliance','server','vip_level','value','knight_power','total_talents','total_attributes','tier','recorded_at'];const escape=(v:any)=>{let x=String(v??'');if(/^[=+@\-\t\r]/.test(x))x="'"+x;return '"'+x.replaceAll('"','""')+'"';};const blob=new Blob(['\uFEFF'+[keys.join(','),...rows.map(r=>keys.map(k=>escape(r[k])).join(','))].join('\r\n')],{type:'text/csv;charset=utf-8'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='crownmetrics.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  chartDots(history:any[],field:string){const data=history.filter(h=>h[field]!=null);return this.chartPoints(history,field).split(' ').filter(Boolean).map((p,i)=>({x:p.split(',')[0],y:p.split(',')[1],label:new Date(data[i].recorded_at).toLocaleDateString()+': '+this.format(data[i][field])}));}
  compact(v:number|null|undefined){return v==null?'—':Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:2}).format(v);}
  chartPoints(history:any[],field:string){const data=history.filter(h=>h[field]!=null);if(!data.length)return '';const vals=data.map(h=>Number(h[field]));const min=Math.min(...vals),max=Math.max(...vals);const times=data.map(h=>Date.parse(h.recorded_at));const first=times[0],last=times[times.length-1];return vals.map((v,i)=>`${20+(last===first?0:(times[i]-first)/(last-first)*560)},${150-(max===min?0:(v-min)/(max-min)*125)}`).join(' ');}
  format(v:number|null|undefined){if(v==null)return '—';return Intl.NumberFormat('en-US',{maximumFractionDigits:2}).format(v);}
  bar(value:number, history:any[], field:string){return Math.max(0,value)/Math.max(1,...history.map(x=>x[field]??0))*100;}
}
