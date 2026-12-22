const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync(require("node:path").join(__dirname,"prototype.html"),"utf8");
const data=html.match(/<script id="catalog-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1].split("const form=")[0];
const context=vm.createContext({document:{getElementById:()=>({textContent:data})}});
vm.runInContext(code,context);
const ids=f=>JSON.parse(vm.runInContext("JSON.stringify(search("+JSON.stringify(f)+").map(v=>v.id))",context));
const cases=[
 ["TC-11, явно «Без опыта»",{experience:"Без опыта"},[1,3]],
 ["TC-12, числовой 0",{q:"тестировщик",experience:"Без опыта"},[3]],
 ["TC-13, неизвестный опыт",{direction:"Аналитика",experience:"Без опыта"},[]],
 ["TC-14, любой уровень",{experience:"Любой уровень"},[1,2,3,4]],
 ["TC-15, дополнительные условия",{format:"Офис",experience:"Без опыта"},[]],
 ["Комбинация критериев",{direction:"Разработка ПО",employment:"Стажировка",format:"Удалённо",experience:"Без опыта"},[1,3]],
 ["Поиск без регистра",{q:"PYTHON"},[1]],
 ["Пустая выдача",{q:"несуществующая должность"},[]]
];
for(const [name,filters,expected] of cases){assert.deepEqual(ids(filters),expected);console.log("PASS — "+name)}
assert.equal(vm.runInContext('acceptsExperience("0","Без опыта")',context),false);
assert.equal(vm.runInContext('acceptsExperience(false,"Без опыта")',context),false);
console.log("PASS — строгие типы 0");console.log("9/9 PASS");
