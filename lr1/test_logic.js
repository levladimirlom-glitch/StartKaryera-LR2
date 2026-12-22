const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync(require("node:path").join(__dirname,"prototype.html"),"utf8");
const data=html.match(/<script id="catalog-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1].split("const form=")[0];
const context=vm.createContext({document:{getElementById:()=>({textContent:data})}});
vm.runInContext(code,context);
const ids=f=>JSON.parse(vm.runInContext("JSON.stringify(search("+JSON.stringify(f)+").map(v=>v.id))",context));
const cases=[
 ["Опубликованные вакансии",{},[1,2,3,4]],
 ["Поиск без регистра",{q:"PYTHON"},[1]],
 ["Без опыта",{experience:"Без опыта"},[1,2,3]],
 ["Совместные критерии",{employment:"Стажировка",format:"Удалённо",experience:"Без опыта"},[1]],
 ["Нет совпадений",{q:"несуществующая должность"},[]],
 ["Пробельный запрос",{q:"   "},[1,2,3,4]]
];
for(const [name,filters,expected] of cases){assert.deepEqual(ids(filters),expected);console.log("PASS — "+name)}
console.log("6/6 PASS");
