function login(){
fetch("/login",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({
username:u.value,
password:p.value
})
})
.then(r=>r.json())
.then(data=>{
    if(data.error){
        alert("❌ " + data.error);
    } else {
        alert("✅ " + data.message);
    }
});
}

function register(){
fetch("/register",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({
username:u.value,
password:p.value
})
})
.then(r=>r.json())
.then(data=>{
    if(data.error){
        alert("❌ " + data.error);
    } else {
        alert("✅ " + data.message);
    }
});
}

function show(id){
document.querySelectorAll(".section").forEach(s=>s.classList.remove("show"))
document.getElementById(id).classList.add("show")
if(id==="products") load()
if(id==="analytics") stats()
}

function add(){
fetch("/add",{method:"POST",headers:{"Content-Type":"application/json"},
body:JSON.stringify({
name:name.value,
buying_price:buying.value,
selling_price:selling.value,
stock:stock.value
})})
.then(r=>r.json())
.then(()=>{
load()
stats()
})
}

function load(){
fetch("/products").then(r=>r.json()).then(d=>{
list.innerHTML=d.map(p=>`
<div class="card">
${p.name}<br>${p.stock}
</div>`).join("")
})
}

function stats(){
fetch("/analytics").then(r=>r.json()).then(d=>{
stats.innerHTML=`
Investment: ${d.investment}<br>
Revenue: ${d.revenue}<br>
Profit: ${d.profit}`
})
}