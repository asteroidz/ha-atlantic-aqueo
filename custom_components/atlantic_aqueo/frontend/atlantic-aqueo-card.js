/** Atlantic Aquéo · standalone Lovelace card */
const TAG = "atlantic-aqueo-card";
const modes = {manual:"Manuel",eco_plus:"Éco+",program:"Programme"};
const page = `
<style>
:host{display:block;container-type:inline-size}
*{box-sizing:border-box}
ha-card{display:block;--fg:var(--primary-text-color,#102941);--soft:var(--secondary-text-color,#536b81);--accent:light-dark(#007b79,#62e3cf);--line:var(--divider-color,#dce6ee);--well:color-mix(in srgb,var(--fg) 6%,transparent);color:var(--fg);background:var(--ha-card-background,var(--card-background-color,#fff));font:14px var(--primary-font-family,system-ui),sans-serif;padding:clamp(13px,5cqw,25px);border-radius:24px;overflow:hidden}
header,.brand,.row,.tiles,.tabs,button,.stat{display:flex;align-items:center;justify-content:space-between;gap:8px}
strong{font-size:clamp(14px,4cqw,19px);letter-spacing:-.4px}
small{display:block;color:var(--soft);font-size:12px;margin:3px 0}
.logo{display:grid;place-items:center;background:#102e49;color:#61ecd9;width:39px;height:39px;border-radius:13px}
ha-icon{--mdc-icon-size:19px;color:var(--accent)}
.logo ha-icon{color:inherit;--mdc-icon-size:26px}
.chip{display:flex;align-items:center;gap:5px;font-weight:600;font-size:12px;color:var(--accent);border-radius:22px;padding:7px 10px;background:color-mix(in srgb,currentColor 11%,transparent)}
.chip:before{content:'';background:currentColor;width:7px;height:7px;border-radius:50%}
.hot .chip,#boost[aria-pressed=true]{color:light-dark(#ac4517,#ffb77f);background:color-mix(in srgb,currentColor 15%,transparent)}
.hero{display:grid;grid-template-columns:52% 48%;align-items:center;padding:16px 0}
svg{display:block;width:100%;max-height:270px;fill:var(--fg)}
.info{padding-left:6%}.label{text-transform:uppercase;letter-spacing:1px;color:var(--soft);font-size:10px;font-weight:700}
.big{font-size:clamp(40px,14cqw,68px);font-weight:680;line-height:1.19;letter-spacing:-2px}
.big span{font-size:.52em;color:var(--accent);margin-left:4px}
.track{background:var(--line);height:7px;border-radius:8px;margin:9px 0 15px;overflow:hidden}
#fill{height:100%;background:linear-gradient(90deg,#159ecc,#12c6ac);border-radius:8px;transition:width .4s}
.stat{justify-content:start;gap:7px;margin:10px 0;color:var(--soft);font-size:13px}
.stat b,details b{color:var(--fg)}
.tiles{padding:16px 0;border-block:1px solid var(--line);gap:0}
.tiles div{text-align:center;flex:1;border-right:1px solid var(--line)}
.tiles div:last-child{border:0}.tiles b{font-size:clamp(14px,4cqw,18px);letter-spacing:-.35px}
.row{margin:14px 0 9px;font-weight:600;font-size:13px}
button{color:inherit;background:transparent;border:0;font:inherit;cursor:pointer;font-weight:600;min-height:40px;border-radius:11px;padding:7px 12px;justify-content:center}
button:hover:enabled{color:var(--accent)}button:disabled{cursor:default;opacity:.55}
button[aria-pressed=true]{opacity:1}.tabs,#boost{background:var(--well)}
.tabs{padding:4px;gap:2px;border-radius:14px}
.tabs button{padding:4px 0;flex:1;font-size:13px}
.tabs [aria-pressed=true]{color:var(--accent);background:var(--card-background-color,#fff);box-shadow:0 1px 5px #0e32451c}
details,#note{margin-top:12px;color:var(--soft);font-size:13px}
summary{cursor:pointer;line-height:28px}details .row{font-weight:400}
#note:empty{display:none}
#steam{display:none}.hot #steam{display:block}.hot #steam circle{animation:bubble 3s ease-in infinite;opacity:0}.hot #steam circle:nth-child(2n){animation-delay:-1s}.hot #steam circle:nth-child(3n){animation-delay:-2s}@keyframes bubble{0%{opacity:0;transform:translateY(0)}30%{opacity:.8}100%{opacity:0;transform:translateY(-148px)}}
@container(max-width:370px){.stat{font-size:12px;gap:4px}.stat ha-icon{display:none}.chip{font-size:11px;padding:6px}.logo{width:32px;height:32px}.tabs button{font-size:12px}.info{padding-left:2%}.brand{gap:5px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}

#planning{border-top:1px solid var(--line);padding-top:10px}
#period{font-size:13px;font-weight:650;color:var(--accent);margin-top:8px}
#grid{display:grid;grid-template-columns:30px repeat(7,1fr);gap:4px;height:176px;margin:36px 0 16px;position:relative;font-size:11px}
.column,.axis{position:relative}
.column{background:repeating-linear-gradient(to bottom,var(--well) 0 calc(25% - 1px),var(--line) calc(25% - 1px) 25%);border-radius:5px;text-align:center}
.column b{position:absolute;top:-23px;left:0;right:0;font-weight:500}
.today{outline:2px solid var(--accent)}.today b{color:var(--accent);font-weight:bold}
.block{position:absolute;left:0;right:0;background:#60a9e3;border-radius:4px}
.today .block{background:var(--accent)}
.axis span{position:absolute;transform:translateY(-50%)}
.now{position:absolute;left:32px;right:0;height:2px;background:#fb794a}
.now:before{content:"";position:absolute;top:-3px;left:-3px;width:8px;height:8px;border-radius:50%;background:inherit}
.missing{line-height:176px}
.history{cursor:pointer;touch-action:manipulation;border-radius:8px}
.history:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media(hover:hover){.history:hover{background:var(--well);color:var(--accent)}g.history:hover text{fill:var(--accent)}}
.stat.history{min-height:32px;margin:2px 0}
details .history{min-height:34px;margin:2px 0}
#modeHistory.history{padding:10px 0}
#dayForm{margin:10px 0;padding:10px;min-width:0;border:none;border-radius:14px;background:var(--well)}
#dayForm select{font:inherit;padding:9px 3px;color:var(--fg);border:1px solid var(--line);border-radius:8px;min-width:0;width:100%;background:var(--card-background-color,#fff)}
.slot{display:grid;grid-template-columns:1fr 1fr 36px;gap:6px;margin:6px 0}
.slot button{font-size:22px}
#saveDay,#editDay{width:100%;background:var(--accent);color:var(--card-background-color,#fff);margin-top:8px}
#planning [hidden]{display:none}
#validation,#resultDay{font-size:13px;margin:6px 0}
#dayForm .row{margin:4px 0}
.row[hidden]{display:none}
#hours,#dest,#presets{display:grid;grid-template-columns:repeat(6,1fr);gap:4px;margin:9px 0}
#dest{grid-template-columns:repeat(7,1fr)}
#presets{grid-template-columns:repeat(3,1fr)}
#dayForm :is(#hours,#dest,#presets) button{padding:4px 0;min-width:0;font-size:12px;min-height:34px}
#dayForm button[aria-pressed=true]{background:var(--accent);color:var(--card-background-color,#fff)}
#hours button[aria-pressed=mixed]{box-shadow:inset 0 -4px var(--accent)}
</style>
<ha-card>
<header><div class="brand"><div class="logo"><ha-icon icon="mdi:water-boiler"></ha-icon></div><div><strong id="title"></strong><small id="room"></small></div></div><div class="chip" id="status"></div></header>
<div class="hero">
<svg viewBox="0 0 202 240" role="group" aria-label="Températures des sondes haute, centrale et basse">
<defs>
<linearGradient id="steel"><stop stop-color="#98aec1"/><stop offset=".18" stop-color="#f6fbff"/><stop offset=".55" stop-color="#e4ecf1"/><stop offset=".88" stop-color="#b6c8d6"/><stop offset="1" stop-color="#8ba3b7"/></linearGradient>
<linearGradient id="heat" x2="0" y2="1"><stop id="s0"/><stop id="s1" offset=".5"/><stop id="s2" offset="1"/></linearGradient>
<linearGradient id="shine"><stop stop-color="#02304b" stop-opacity=".18"/><stop offset=".22" stop-color="white" stop-opacity=".22"/><stop offset=".68" stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="#18314b" stop-opacity=".21"/></linearGradient>
<clipPath id="window"><rect x="17" y="21" width="100" height="183" rx="33"/></clipPath></defs>
<ellipse cx="67" cy="229" rx="55" ry="5" fill="#597c96" opacity=".14"/>
<path d="M45 209v16M88 209v16" stroke="#7993a9" stroke-width="10"/><path d="M45 217v4" stroke="#f47550" stroke-width="13"/><path d="M88 217v4" stroke="#239ce4" stroke-width="13"/>
<rect x="7" y="10" width="120" height="204" rx="42" fill="url(#steel)" stroke="#97afbf"/>
<g clip-path="url(#window)"><rect x="17" y="21" width="100" height="183" fill="url(#heat)"/>
<g fill="white" opacity=".15"><path d="M15 74q23-7 50 0t55-1v135H15Z"/><path d="M15 144q23 7 50 0t55 1v65H15Z"/></g>
<rect x="17" y="21" width="100" height="183" fill="url(#shine)"/>
<g id="steam" fill="#fff"><circle cx="42" cy="182" r="3"/><circle cx="51" cy="193" r="4"/><circle cx="85" cy="182" r="2"/><circle cx="76" cy="188" r="3"/><circle cx="65" cy="179" r="2"/></g>
<path d="M29 54v89" stroke="white" stroke-width="3" opacity=".35"/>
<path d="M47 196v-18q0-9 7-9t7 9v5q0 7 6 7t6-7v-5q0-9 7-9t7 9v18" stroke="#fff" stroke-width="3" fill="none" opacity=".85"/></g>
<g stroke="currentColor" opacity=".45"><path d="M98 54h39M98 112h39M98 170h39"/></g>
<g fill="#20354c" stroke="white" stroke-width="2"><circle cx="98" cy="54" r="4"/><circle cx="98" cy="112" r="4"/><circle cx="98" cy="170" r="4"/></g>
<g font-size="12" font-weight="650"><g id="probe0"><rect x="89" y="31" width="113" height="46" fill="transparent"/><text id="t0" x="143" y="58"/></g><g id="probe1"><rect x="89" y="89" width="113" height="46" fill="transparent"/><text id="t1" x="143" y="116"/></g><g id="probe2"><rect x="89" y="147" width="113" height="46" fill="transparent"/><text id="t2" x="143" y="174"/></g></g></svg>
<div class="info"><div id="reserveHistory"><div class="label">Eau chaude</div><div class="big"><b id="pct"></b><span>%</span></div><div class="track"><div id="fill"></div></div></div>
<div class="stat"><ha-icon icon="mdi:shower-head"></ha-icon><b id="showers"></b></div>
<div class="stat"><ha-icon icon="mdi:water-outline"></ha-icon><span><b id="litres"></b> à 40 °C</span></div>
<div class="stat"><ha-icon icon="mdi:clock-outline"></ha-icon><span id="eta"></span></div></div></div>
<div class="tiles"><div><small>Moyenne</small><b id="avg"></b></div><div><small>Consigne</small><b id="target"></b></div><div><small>Puissance</small><b id="power"></b></div></div>
<div class="row"><span id="modeHistory">Mode de chauffe</span><button id="boost"><ha-icon icon="mdi:rocket-launch-outline"></ha-icon><span id="blabel">Boost</span></button></div>
<div class="tabs"><button id="manual">Manuel</button><button id="eco_plus">Éco+</button><button id="program">Programme</button></div>
<small id="percent"></small>
<div id="note" role="status"></div>
<details id="planning" hidden><summary>Plages personnalisées</summary>
<div id="period"></div><div id="grid"></div><div id="today"></div><small id="zone"></small>
<button id="editDay" hidden>Modifier les plages</button>
<fieldset id="dayForm" hidden>
<label>Jour modèle<select id="weekday"></select></label>
<small>Début → fin · par pas de 15 min</small>
<details><summary>Modifier heure par heure</summary><small>Touche une heure pour la remplir ou la vider. Trait coloré = heure partielle.</small><div id="hours"></div></details>
<div id="slots"></div><div id="validation" role="status"></div>
<div class="row"><button id="addSlot">+ Plage</button><button id="cancelDay">Annuler</button></div>
<small>Appliquer aux jours sélectionnés</small><div id="dest"></div><div id="presets"></div>
<button id="saveDay">Enregistrer</button>
</fieldset><div id="resultDay" role="status"></div></details>
<details><summary>Énergie et mesures</summary>
<div class="row">Historique de la consigne <b id="targetHistory"></b></div>
<div class="row">Électricité du jour <b id="daily"></b></div>
<div class="row">Chauffe du jour <b id="minutes"></b></div>
<div class="row" hidden>Coût estimé du jour <b id="cost"></b></div>
<div class="row">Électricité cumulée estimée <b id="energy"></b></div>
<div class="row">Chaleur stockée estimée <b id="stored"></b></div>
<div class="row">Arrivée d’eau froide <b id="cold"></b></div>
<div class="row">Moyenne Atlantic <b id="average"></b></div>
<div class="row">Capacité à 40 °C <b id="capacity"></b></div></details>
</ha-card>`;
const fmt=(n,d=0,u="")=>n==null?"—":n.toLocaleString("fr-FR",{minimumFractionDigits:d,maximumFractionDigits:d})+u;
class AqueoEditor extends HTMLElement {
  setConfig(config){this.config=config;this.draw()}
  set hass(hass){this.h=hass;this.draw()}
  draw(){
    if(!this.h||!this.config)return;
    const ids=Object.keys(this.h.states).filter(k=>k.startsWith("water_heater.")&&this.h.states[k].attributes.aqueo_entities);
    const signature=JSON.stringify([ids,this.config]);
    if(this.signature===signature)return;
    this.signature=signature;
    const label=document.createElement("label"),select=document.createElement("select");
    label.textContent="Chauffe-eau Aquéo";
    select.style.cssText="display:block;width:100%;margin:12px 0;padding:12px;border-radius:8px;color:var(--primary-text-color);background:var(--card-background-color)";
    select.add(new Option(ids.length?"Choisir un ballon":"Aucun Aquéo disponible",""));
    for(const id of ids)select.add(new Option(this.h.states[id].attributes.friendly_name+" · "+id,id));
    select.value=this.config.entity;
    select.onchange=()=>{
      if(!select.value)return;
      this.config={...this.config,entity:select.value};
      this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this.config},bubbles:true,composed:true}));
    };
    const price=document.createElement("input"),rate=document.createElement("label");
    rate.textContent="Tarif fixe en €/kWh (facultatif)";
    Object.assign(price,{type:"number",min:"0",step:"any",value:this.config.price_kwh??""});
    price.style.cssText=select.style.cssText;
    price.onchange=()=>{
      if(!price.reportValidity())return;
      this.config={...this.config};
      if(price.value==="")delete this.config.price_kwh;
      else this.config.price_kwh=price.valueAsNumber;
      this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this.config},bubbles:true,composed:true}));
    };
    rate.append(price);label.append(select);this.replaceChildren(label,rate);
  }
}
if(!customElements.get(TAG+"-editor"))customElements.define(TAG+"-editor",AqueoEditor);
class AqueoCard extends HTMLElement {
  static getConfigElement(){return document.createElement(TAG+"-editor")}
  static getStubConfig(hass){
    return {entity:Object.keys(hass.states).find(k=>k.startsWith("water_heater.")&&hass.states[k].attributes.aqueo_entities)||"water_heater.a_remplacer"};
  }
  constructor(){
    super();
    this.attachShadow({mode:"open"}).innerHTML=page;
    this.$=k=>this.shadowRoot.getElementById(k);
    const keys={
      avg:"probe_mean",target:"tank",targetHistory:"target",daily:"daily_energy",minutes:"daily_minutes",power:"power",
      probe0:"top",probe1:"middle",probe2:"bottom",
      reserveHistory:"reserve",showers:"showers",litres:"v40",eta:"remaining",
      energy:"estimated_energy",stored:"stored",cold:"cold",average:"average",
      capacity:"v40_max",status:"heating",modeHistory:"mode"
    };
    this.historyTargets=Object.entries(keys).map(([id,key])=>{
      const el=this.$(id);
      const node=el.tagName==="B"||id==="eta"?el.parentElement:el;
      const open=()=>{
        const entityId=this.historyId(key);
        if(entityId)this.dispatchEvent(new CustomEvent("hass-more-info",{
          bubbles:true,composed:true,detail:{entityId}
        }));
      };
      node.addEventListener("click",open);
      node.addEventListener("keydown",event=>{
        if((event.key==="Enter"||event.key===" ")&&!event.repeat&&this.historyId(key)){
          event.preventDefault();open();
        }
      });
      return {node,key};
    });
    this.setupSchedule();
    for(const key of [...Object.keys(modes),"boost"])this.$(key).onclick=()=>this.action(key);
  }
  getCardSize(){return 10}
  setConfig(config){
    if(!config.entity?.startsWith("water_heater."))throw Error("Choisis une entité water_heater de l’intégration Atlantic Aquéo.");
    this.closeDay();this.config=config;
    this.render();
  }
  setupSchedule(){
    const el=this.$;
    const names=["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"];
    names.forEach((v,i)=>el("weekday").add(new Option(v,i)));
    el("editDay").onclick=()=>{el("weekday").value=this.currentDay;this.loadDay()};
    el("weekday").onchange=()=>this.loadDay();
    el("cancelDay").onclick=()=>this.closeDay();
    el("addSlot").onclick=()=>{
      this.draft.push([0,0]);this.drawSlots();
    };
    const button=(parent,text,fn)=>{
      const b=document.createElement("button");
      b.textContent=text;b.onclick=fn;el(parent).append(b);return b;
    };
    names.forEach((name,i)=>{
      const b=button("dest",name.slice(0,2),()=>{
        if(this.selected.has(i))this.selected.delete(i);else this.selected.add(i);
        this.checkDay();
      });
      b.title=name;
    });
    for(const [text,days] of [["Lun–Ven",[0,1,2,3,4]],["Week-end",[5,6]],["7 jours",[0,1,2,3,4,5,6]]]){
      button("presets",text,()=>{this.selected=new Set(days);this.checkDay()});
    }
    for(let i=0;i<24;i++){
      const start=i*60,end=start+60;
      const b=button("hours",i+"h",()=>{
        const filled=b.getAttribute("aria-pressed")==="true";
        const ranges=[];
        for(let t=0;t<1440;t+=15){
          if(t>=start&&t<end?filled:!this.draft.some(([x,y])=>x<=t&&t<y))continue;
          if(ranges.at(-1)?.[1]===t)ranges.at(-1)[1]+=15;
          else ranges.push([t,t+15]);
        }
        this.draft=ranges;this.drawSlots();
      });
    }
    el("saveDay").onclick=async()=>{
      if(!this.checkDay()||this.saving)return;
      const entity_id=this.config.entity,queue=this.queue,week=this.snapshot;
      const slots=this.draft.map(pair=>pair.slice()).sort((a,b)=>a[0]-b[0]);
      const done=[];
      this.saving=true;this.checkDay();
      try{
        for(const day of queue){
          el("resultDay").textContent="Vérification · "+names[day];
          await this.h.callService("atlantic_aqueo","set_day_schedule",{entity_id,day:day+1,slots,expected:week[day]});
          done.push(names[day]);
        }
        el("resultDay").textContent="Confirmé · "+done.join(", ");
      }catch{
        el("resultDay").textContent="Arrêt · Vérifie "+names[queue[done.length]]+" dans Cozytouch. Déjà confirmé · "+(done.join(", ")||"aucun jour");
      }finally{this.saving=false;this.closeDay()}
    };
  }
  closeDay(){
    this.draft=null;
    this.$("dayForm").hidden=true;
    this.$("editDay").hidden=!this.canEdit;
  }
  loadDay(){
    const i=Number(this.$("weekday").value);
    const raw=this.sourceDays[i];
    this.$("resultDay").textContent="";
    this.$("editDay").hidden=true;this.$("dayForm").hidden=false;
    this.snapshot=structuredClone(this.sourceDays);
    this.selected=new Set([i]);
    this.expected=raw;
    this.draft=(raw||[]).map(pair=>pair.slice());
    this.drawSlots();
  }
  drawSlots(){
    const list=this.$("slots");list.replaceChildren();
    this.draft.forEach((pair,i)=>{
      const row=document.createElement("div");row.className="slot";
      for(let j=0;j<2;j++){
        const select=document.createElement("select");
        select.setAttribute("aria-label",(j?"Fin ":"Début ")+(i+1));
        if(j)select.add(new Option("Fin…","0"));
        for(let n=j*15;n<=1425+j*15;n+=15){
          const t=String(Math.floor(n/60)).padStart(2,"0")+":"+String(n%60).padStart(2,"0");
          select.add(new Option(t,n));
        }
        select.value=pair[j];
        select.onchange=()=>{pair[j]=Number(select.value);this.checkDay()};
        row.append(select);
      }
      const del=document.createElement("button");del.textContent="×";
      del.setAttribute("aria-label","Supprimer la plage "+(i+1));
      del.onclick=()=>{this.draft.splice(i,1);this.drawSlots()};
      row.append(del);list.append(row);
    });
    this.checkDay();
  }
  checkDay(){
    if(!this.draft)return false;
    const sorted=this.draft.slice().sort((a,b)=>a[0]-b[0]);
    const total=sorted.reduce((t,[s,e])=>t+e-s,0);
    const duration=m=>Math.floor(m/60)+" h "+String(m%60).padStart(2,"0");
    const error=sorted.length>3?"Trois plages maximum":!this.expected?"Journée indisponible":sorted.some(([s,e])=>e<=s||s%15||e%15)?"La fin doit suivre le début. Coupe à minuit si nécessaire.":sorted.some(([s],i)=>i&&s<sorted[i-1][1])?"Les plages se chevauchent.":total<480?"Il manque "+duration(480-total)+" pour atteindre 8 h.":"";
    this.$("validation").textContent=error||duration(total)+" sur la journée · minimum 8 h";
    this.$("validation").style.color=error?"var(--orange, #df6934)":"var(--accent)";
    this.$("dayForm").disabled=!!this.saving;
    this.$("addSlot").disabled=!this.expected||sorted.length>=3;
    Array.from(this.$("hours").children).forEach((b,i)=>{
      const n=sorted.reduce((sum,[x,y])=>sum+Math.max(0,Math.min(y,i*60+60)-Math.max(x,i*60)),0);
      b.setAttribute("aria-pressed",n===60?"true":n?"mixed":"false");
      b.disabled=!this.expected||sorted.some(([x,y])=>y<=x);
    });
    Array.from(this.$("dest").children).forEach((b,i)=>b.setAttribute("aria-pressed",this.selected.has(i)));
    this.queue=[...this.selected].filter(i=>JSON.stringify(sorted)!==JSON.stringify(this.snapshot[i]));
    const missing=this.queue.some(i=>!this.snapshot[i]);
    this.$("saveDay").textContent=missing?"Jour indisponible":this.queue.length?"Enregistrer · "+this.queue.length+" j":"Aucune modification";
    const ok=this.canEdit&&!error&&!this.saving&&!missing&&this.queue.length>0;
    this.$("saveDay").disabled=!ok;
    return ok;
  }
  connectedCallback(){
    clearInterval(this.tick);
    this.tick=setInterval(()=>this.week(),15000);
    this.week();
  }
  disconnectedCallback(){clearInterval(this.tick);clearTimeout(this.timer)}
  week(now=Date.now()){
    if(!this.h||!this.config)return;
    const entity=this.h.states[this.config.entity],a=entity?.attributes;
    const days=a?.weekly_slots, panel=this.$("planning");
    const valid=Array.isArray(days)&&days.length===7&&entity.state!=="unavailable";
    this.canEdit=valid&&a.schedule_editable===true&&a.aqueo_control===true&&a.schedule_mode==="custom";
    this.sourceDays=days;
    if(!this.canEdit&&!this.saving)this.closeDay();
    this.$("editDay").hidden=!this.canEdit||!!this.draft;
    if(!valid){panel.hidden=true;this.weekKey=null;return}
    panel.hidden=false;
    const zone=this.h.config?.time_zone||"UTC";
    const key=JSON.stringify([days,a.schedule_mode,zone,Math.floor(now/60000)]);
    if(this.weekKey===key)return;
    this.weekKey=key;
    const clock=new Intl.DateTimeFormat("en-GB",{timeZone:zone,weekday:"short",hour:"2-digit",minute:"2-digit",hourCycle:"h23"});
    const local=ms=>{
      const v=Object.fromEntries(clock.formatToParts(ms).map(p=>[p.type,p.value]));
      return [["Mon","Tue","Wed","Thu","Fri","Sat","Sun"].indexOf(v.weekday),60*Number(v.hour)+Number(v.minute)];
    };
    const [day,minute]=local(now);
    this.currentDay=day;
    const names=["Lun","Mar","Mer","Jeu","Ven","Sam","Dim"];
    const two=n=>String(n).padStart(2,"0"),time=m=>two(Math.floor(m/60))+":"+two(m%60);
    const active=(d,m)=>days[d]?.some(([s,e])=>s<=m&&m<e);
    const layout=this.$("grid");layout.replaceChildren();
    const add=(parent,tag,cls,label="")=>{
      const el=document.createElement(tag);el.className=cls;el.textContent=label;parent.append(el);return el;
    };
    const axis=add(layout,"div","axis");
    for(let i=0;i<=24;i+=6)add(axis,"span","",two(i)+"h").style.top=i/24*100+"%";
    const describe=d=>days[d]?.map(([s,e])=>time(s)+" – "+time(e)).join(" · ")??"Données indisponibles";
    days.forEach((slots,d)=>{
      const col=add(layout,"div","column"+(day===d?" today":""));
      col.title=names[d]+" · "+(describe(d)||"Aucune plage");
      col.setAttribute("aria-label",col.title);
      add(col,"b","",names[d]);
      if(!slots)add(col,"span","missing","?");
      else for(const [s,e] of slots){
        const block=add(col,"div","block");
        block.style.top=s/14.4+"%";block.style.height=(e-s)/14.4+"%";
      }
    });
    add(layout,"div","now").style.top=minute/14.4+"%";
    const on=active(day,minute);
    let status=({continuous:"Chauffe autorisée en permanence",off_peak:"Gestion par heures creuses",unknown:"Mode horaire inconnu"})[a.schedule_mode]||"Planning incomplet";
    if(a.schedule_mode==="custom"&&on!==undefined){
      status=on?"Dans la plage":"Hors plage";
      // Walk actual elapsed minutes, including the repeated or skipped local hour.
      const base=Math.floor(now/60000);
      for(let n=1;n<=8*1440;n++){
        const [d,m]=local((base+n)*60000),next=active(d,m);
        if(next===undefined)break;
        if(next!==on){
          status+=(on?" · Fin ":" · Début ")+(day!==d||n>=1440?names[d]+" ":"")+time(m)+" (dans "+Math.floor(n/60)+" h "+two(n%60)+")";
          break;
        }
      }
    }
    this.$("period").textContent=status;
    this.$("today").textContent="Aujourd’hui · "+(describe(day)||"Aucune plage");
    this.$("zone").textContent=(a.schedule_mode==="custom"?"Plages autorisées":"Plages mémorisées")+" · "+zone;
  }
  set hass(h){this.h=h;this.render()}
  historyId(key){
    if(key==="tank")return this.h.states[this.config.entity]?this.config.entity:null;
    const id=this.links?.[key];
    if(!id||!this.h.states[id]||!/^(binary_)?sensor[.]/.test(id))return null;
    const reg=this.h.entities,device=reg?.[this.config.entity]?.device_id;
    return device&&reg[id]?.device_id&&device!==reg[id].device_id?null:id;
  }
  updateHistory(){
    for(const {node,key} of this.historyTargets){
      const id=this.historyId(key);
      node.classList.toggle("history",!!id);
      if(!id){
        for(const name of ["role","tabindex","aria-label","title"])node.removeAttribute(name);
        continue;
      }
      const label=key==="tank"?"Ouvrir la fiche Ballon":"Voir l’historique · "+(this.h.states[id].attributes.friendly_name||id);
      node.setAttribute("role","button");
      node.setAttribute("tabindex","0");
      node.setAttribute("title",label);
      node.setAttribute("aria-label",label+" · "+node.textContent);
    }
  }
  entity(key){
    const id=this.links[key], data=this.h.states[id];
    if(!id||!data||["unknown","unavailable",""].includes(data.state))return null;
    const registry=this.h.entities;
    if(registry?.[id]?.device_id && registry[this.config.entity]?.device_id &&
       registry[id].device_id!==registry[this.config.entity].device_id)return null;
    return data;
  }
  render(){
    if(!this.h||!this.config)return;
    this.week();
    const h=this.h,id=this.config.entity,tank=h.states[id],a=tank?.attributes||{};
    const ready=!!a.aqueo_entities&&tank.state!=="unavailable";
    this.links=ready?a.aqueo_entities:{};
    const val=k=>this.entity(k)?.state;
    const num=k=>{const n=parseFloat(val(k));return Number.isFinite(n)?n:null};
    const measure=(k,d=1)=>fmt(num(k),d," "+(this.entity(k)?.attributes.unit_of_measurement||"°C"));
    const put=(k,v)=>{if(this.$(k).textContent!==v)this.$(k).textContent=v};
    const card=this.shadowRoot.querySelector("ha-card");
    card.style.colorScheme=h.themes?.darkMode?"dark":"light";
    const area=h.entities?.[id]?.area_id||h.devices?.[h.entities?.[id]?.device_id]?.area_id;
    put("title",this.config.name||"Atlantic Aquéo");
    put("room",[this.config.room??h.areas?.[area]?.name,"200 L"].filter(Boolean).join(" · "));
    const heat=val("heating"),hot=heat==="on",mins=num("remaining");
    card.classList.toggle("hot",hot);
    put("status",hot?"En chauffe":heat==="off"?"En veille":"Indisponible");
    for(const [i,k] of ["top","middle","bottom"].entries()){
      const n=num(k),t=this.entity(k)?.attributes.unit_of_measurement==="°F"?(n-32)/1.8:n;
      this.$("s"+i).setAttribute("stop-color",n===null?"#9aaebf":"hsl("+Math.max(12,Math.min(210,203-(t-29)*5.35))+" 87% 60%)");
      put("t"+i,measure(k));
    }
    const reserve=num("reserve"),count=num("showers");
    put("pct",fmt(reserve));this.$("fill").style.width=(reserve??0)+"%";
    put("showers",fmt(count)+(count>1?" douches":" douche"));
    put("litres",measure("v40",0));put("capacity",measure("v40_max",0));
    put("eta",!heat?"Durée inconnue":!hot?"Chauffe arrêtée":mins==null?"En chauffe":"≈ "+Math.floor(mins/60)+" h "+String(Math.round(mins%60)).padStart(2,"0"));
    for(const [k,v,d] of [["avg","probe_mean",1],["cold","cold",1],["average","average",1],["target","target",1],["power","power",0],["stored","stored",2],["energy","estimated_energy",2]])put(k,measure(v,d));
    const control=ready&&a.aqueo_control===true&&!this.busy;
    const boost=val("boost")??val("boosting");
    put("blabel",boost==="on"?"Boost actif":"Boost");
    this.$("boost").setAttribute("aria-pressed",boost==="on");
    this.$("boost").disabled=!control||!["on","off"].includes(val("boost"))||!this.links.boost?.startsWith("switch.");
    const current=val("mode")||tank?.state;
    for(const key of Object.keys(modes)){
      this.$(key).setAttribute("aria-pressed",current===key);
      this.$(key).disabled=!control||current===key||!(a.supported_features&2)||!a.operation_list?.includes(key);
    }
    put("percent",ready&&tank.state==="manual"&&Number.isFinite(a.requested_percent)?"Demande Cozytouch · "+fmt(a.requested_percent)+" %":"");
    put("targetHistory",measure("target"));
    put("daily",measure("daily_energy",3));
    put("minutes",measure("daily_minutes",0));
    const rate=this.config.price_kwh,kwh=num("daily_energy");
    this.$("cost").parentElement.hidden=!(Number.isFinite(rate)&&rate>=0);
    put("cost",fmt(kwh===null?null:kwh*rate,2," €"));
    this.updateHistory();
    put("note",!ready?"Vérifie le ballon et la version de l’intégration.":!a.aqueo_control?"Lecture seule · Pilotage désactivé":this.message||"");
  }
  async action(key){
    if(this.busy||this.$(key).disabled)return;
    const id=this.config.entity,target=this.links.boost,active=this.entity("boost")?.state==="on";
    this.busy=true;this.message="Commande en cours…";this.render();
    try{
      if(key==="boost")await this.h.callService("switch",active?"turn_off":"turn_on",{entity_id:target});
      else await this.h.callService("water_heater","set_operation_mode",{entity_id:id,operation_mode:key});
      this.message="Commande envoyée · Actualisation en cours";
    }catch{this.message="Commande non confirmée. Vérifie Cozytouch."}
    finally{this.busy=false;this.render();clearTimeout(this.timer);this.timer=setTimeout(()=>{this.message="";this.render()},8000)}
  }
}
if(!customElements.get(TAG)){
  customElements.define(TAG,AqueoCard);
  window.customCards=window.customCards||[];
  window.customCards.push({type:TAG,name:"Atlantic Aquéo",description:"Réserve, températures et pilotage du ballon 200 L",preview:true});
}
