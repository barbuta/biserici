(function(){
var root=document.documentElement.getAttribute("data-root")||"";
var M=["ianuarie","februarie","martie","aprilie","mai","iunie","iulie","august","septembrie","octombrie","noiembrie","decembrie"];
var W=["duminică","luni","marți","miercuri","joi","vineri","sâmbătă"];
function fold(s){return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9 ]+/g," ").replace(/\s+/g," ").trim()}
function today(){try{return new Intl.DateTimeFormat("en-CA",{timeZone:"Europe/Bucharest"}).format(new Date())}catch(x){return new Date().toISOString().slice(0,10)}}
// Today's page of the calendar.
var az=document.getElementById("azi");
if(az){fetch(root+"assets/zile.json").then(function(r){return r.json()}).then(function(z){
  var k=today(),d=z[k];if(!d)return;
  var p=k.split("-"),dt=new Date(Date.UTC(+p[0],+p[1]-1,+p[2]));
  az.querySelector("[data-day]").textContent=+p[2];
  az.querySelector("[data-month]").textContent=M[+p[1]-1];
  az.querySelector("[data-year]").textContent=p[0];
  az.querySelector("[data-wd]").textContent=W[dt.getUTCDay()].charAt(0).toUpperCase()+W[dt.getUTCDay()].slice(1);
  az.querySelector("[data-feast]").textContent=d[1];
  var c=az.querySelector("[data-cross]");c.className="cross rank-"+d[0];
  var m=az.querySelector("[data-meta]");m.textContent="";
  [d[2],d[3]?d[3]+(d[3]==1?" biserică își ține hramul azi":" biserici își țin hramul azi"):""].forEach(function(t){if(!t)return;var s=document.createElement("span");s.className="tag";s.textContent=t;m.appendChild(s)});
  az.querySelector("[data-more]").href=root+"calendar/"+k+"/";
}).catch(function(){})}
// Find a locality.
var q=document.getElementById("q");
if(q){var idx=null,out=document.getElementById("rez"),st=document.getElementById("rez-st");
  function load(){if(idx)return Promise.resolve(idx);return fetch(root+"assets/localitati.json").then(function(r){return r.json()}).then(function(j){idx=j;return j})}
  function show(){var t=fold(q.value);out.textContent="";if(t.length<2){st.textContent="";return}
    load().then(function(L){var res=[];for(var i=0;i<L.length&&res.length<8;i++){if(L[i][4].indexOf(t)===0)res.push(L[i])}
      for(var j=0;j<L.length&&res.length<8;j++){if(L[j][4].indexOf(t)>0&&res.indexOf(L[j])<0)res.push(L[j])}
      st.textContent=res.length?"":"Nu am găsit nicio localitate cu acest nume. Încearcă fără diacritice sau alege județul din lista de mai jos.";
      res.forEach(function(r){var li=document.createElement("li"),a=document.createElement("a"),s=document.createElement("span");
        a.href=root+r[2];a.textContent=r[0];s.textContent=r[1]+" · "+r[3]+(r[3]==1?" lăcaș":" lăcașuri");a.appendChild(s);li.appendChild(a);out.appendChild(li)})})}
  q.addEventListener("input",show);q.addEventListener("focus",load);
  document.getElementById("find").addEventListener("submit",function(ev){ev.preventDefault();var a=out.querySelector("a");if(a)location.href=a.href})}
// On Android the place button opens the app (or Google Play).
var o=document.getElementById("open");
if(o&&/Android/i.test(navigator.userAgent)&&o.dataset.intent)o.href=o.dataset.intent;
})();
