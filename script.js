async function api(url, options={}) {
  const res = await fetch(url, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong");
  return data;
}
async function loadQueues() {
  try {
    const queues = await api("/api/queues");
    document.getElementById("openCount").textContent = queues.filter(q=>q.open).length;
    document.getElementById("waitingCount").textContent = queues.reduce((s,q)=>s+q.waiting,0);
    document.getElementById("averageWait").textContent = queues.length ? Math.round(queues.reduce((s,q)=>s+q.wait,0)/queues.length)+" min" : "0 min";
    document.getElementById("cards").innerHTML = queues.map(q=>`
      <article class="queue-card"><div class="queue-top"><h3>${q.name}</h3><span class="status ${q.open?'':'closed'}">${q.open?'OPEN':'CLOSED'}</span></div>
      <div class="wait">${q.wait} <small>min estimated</small></div><div class="queue-meta">${q.waiting} people waiting · ${q.rate} served/min</div>
      <button ${q.open?'':'disabled'} onclick="joinQueue(${q.id})">${q.open?'＋ Join queue':'Counter closed'}</button></article>`).join("");
    document.getElementById("adminControls").innerHTML = queues.map(q=>`<button onclick="toggleCounter(${q.id})">${q.open?'Close':'Open'} ${q.name}</button><button onclick="serveNext(${q.id})">Serve next ${q.name}</button>`).join("");
    const rec = await api("/api/recommend");
    document.getElementById("recommendation").textContent = rec ? `${rec.name} is suggested, with ${rec.waiting} people waiting. Estimated wait: ${Math.round(rec.waiting/rec.rate*3)} minutes.` : "No counters are currently open.";
  } catch(e) { document.getElementById("cards").textContent = e.message; }
}
async function joinQueue(id){try{const r=await api("/api/join",{method:"POST",body:JSON.stringify({counter_id:id})});alert("Your token number is "+r.token);loadQueues()}catch(e){alert(e.message)}}
async function serveNext(id){await api("/api/serve",{method:"POST",body:JSON.stringify({counter_id:id})});loadQueues()}
async function toggleCounter(id){await api("/api/toggle",{method:"POST",body:JSON.stringify({counter_id:id})});loadQueues()}
loadQueues();
setInterval(loadQueues,10000);
