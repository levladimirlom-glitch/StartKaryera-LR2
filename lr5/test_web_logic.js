"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname, "prototype.html"), "utf8");
const data = JSON.parse(html.match(/<script id="catalog-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const script = html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
// Execute the original functions in an isolated context with a copy of the embedded JSON.
const logic = script.slice(0, script.indexOf("const form="));
function run(modify, expression) {
  const copy = JSON.parse(JSON.stringify(data));
  modify(copy.vacancies[0]);
  const context = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(copy)})}});
  vm.runInContext(logic, context);
  return vm.runInContext(expression, context);
}
const tests = [
  ["JS-01", 0, true], ["JS-02", 1, false], ["JS-03", null, false],
  ["JS-04", "0", false], ["JS-05", false, false]
].map(([id, value, expected]) => {
  const actual = run(v => v.experience_years = value,
    'search({experience:"Без опыта"}).some(v=>v.id===1)');
  return {id, value, expected, actual, status: actual===expected?"PASS":"FAIL"};
});
let actual, controlled = false;
try {
  const result = run(v => v.title = null, 'search({q:"python"})');
  controlled = result?.error === "DATA_ERROR";
  actual = controlled ? result : "NO_ERROR";
} catch (e) {
  controlled = e.code === "DATA_ERROR";
  actual = controlled ? e.code : e.name + ": " + e.message;
}
tests.push({id:"JS-06", value:"title=null; q=python", expected:"Управляемая ошибка данных без необработанного исключения", actual, status:controlled?"PASS":"FAIL"});
const searchCases = [[{"q": "Python ТехСтарт"}, [1]], [{"q": "ТехСтарт PYTHON"}, [1]], [{"q": "  Python\t  ТехСтарт  "}, [1]], [{"q": "Python отсутствует"}, []], [{"q": "Python ТехСтарт", "direction": "Аналитика"}, []], [{"q": "Python ТехСтарт", "experience": "Без опыта"}, [1]], [{"q": "Учебная компания"}, []], [{"q": "анализ ДатаЛаб", "experience": "Без опыта"}, []]];
searchCases.forEach(([filters,expected],i)=>{
  const actual = JSON.parse(JSON.stringify(run(()=>{}, "search("+JSON.stringify(filters)+").map(v=>v.id)")));
  tests.push({id:"JS-"+String(i+7).padStart(2,"0"),filters,expected,actual,status:JSON.stringify(actual)===JSON.stringify(expected)?"PASS":"FAIL"});
});
console.log(JSON.stringify(tests,null,2));
process.exitCode = tests.some(x=>x.status==="FAIL")?1:0;
