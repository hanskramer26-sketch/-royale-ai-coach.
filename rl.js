/* Experimental tabular Q-learning in an abstract lane duel, not the real game. */
(() => {
"use strict";
const key="royaleRL02";
let model={q:{},episodes:0,wins:0};
try {const saved=JSON.parse(localStorage.getItem(key));if(saved&&saved.q&&Number.isFinite(saved.episodes))model=saved;}catch{}
const actions=["Warten","Verteidigen","Angreifen"];
const costs=[0,3,4];
function state(s){return [Math.floor(s.e/3),Math.floor(s.o/3),s.threat,Math.sign(s.hp-s.enemy)].join(":");}
function values(s){return model.q[state(s)] ||= [0,0,0];}
function legal(s){return [0,1,2].filter(a=>costs[a]<=s.e);}
function pick(s,epsilon){const l=legal(s),q=values(s);return Math.random()<epsilon?l[Math.floor(Math.random()*l.length)]:l.reduce((a,b)=>q[b]>q[a]?b:a);}
function episode(){
let s={e:5,o:5,hp:20,enemy:20,threat:0},done=false;
for(let t=0;t<40&&!done;t++){
const q=values(s),a=pick(s,Math.max(.08,.35-model.episodes/10000));
const n={...s,e:s.e-costs[a]};let reward=0;
if(s.threat){const damage=a===1?0:3;n.hp-=damage;reward-=damage;}
if(a===1&&!s.threat)reward-=1;
if(a===2){const defended=n.o>=3&&Math.random()<.65;if(defended)n.o-=3;else{n.enemy-=3;reward+=3;}}
n.threat=n.o>=4&&Math.random()<.45?1:0;if(n.threat)n.o-=4;
n.e=Math.min(10,n.e+2);n.o=Math.min(10,n.o+2);
done=n.hp<=0||n.enemy<=0||t===39;
if(done)reward+=n.enemy<n.hp?10:n.enemy>n.hp?-10:0;
q[a]+=.15*(reward+(done?0:.9*Math.max(...legal(n).map(i=>values(n)[i])))-q[a]);s=n;
}
model.episodes++;if(s.enemy<s.hp)model.wins++;
}
const $=id=>document.getElementById(id);
function show(){ $("rl-count").textContent=model.episodes;$("rl-wins").textContent=model.episodes?(100*model.wins/model.episodes).toFixed(1)+" %":"–";$("rl-states").textContent=Object.keys(model.q).length;}
$("rl-train").onclick=()=>{for(let i=0;i<500;i++)episode();try{localStorage.setItem(key,JSON.stringify(model));$("rl-status").textContent="Lernstand gespeichert.";}catch{$("rl-status").textContent="Speicherung fehlgeschlagen.";}show();};
$("rl-reset").onclick=()=>{if(!confirm("Lernstand löschen?"))return;model={q:{},episodes:0,wins:0};localStorage.removeItem(key);show();};
$("rl-advice").onclick=()=>{const s={e:Number($("myelixir").value),o:Number($("oppelixir").value),threat:$("rl-threat").checked?1:0,hp:20,enemy:20};const q=model.q[state(s)];$("rl-output").textContent=q?"Modellentscheidung: "+actions[pick(s,0)]:"Für diesen Zustand fehlen Trainingsdaten.";};
show();
})();