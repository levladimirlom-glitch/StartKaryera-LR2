"""Воспроизводимый набор ЛР5; запуск из корня: python -m lr5.run_tests."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from lr5.catalog import CatalogError, CatalogService, JsonRepository, RequirementFilter

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "lr5" / "catalog.json"
service = CatalogService(JsonRepository(DATA))
# expected: IDs and count, code for error, or boolean for unit tests.
def search(filters):
    try:
        r = service.search(filters)
        return {"count": r["count"], "ids": [v["id"] for v in r["items"]]}
    except CatalogError as e:
        return e.code

def ids(*values):
    return {"count": len(values), "ids": list(values)}

def experience(value):
    v = copy.deepcopy(JsonRepository(DATA).all()[0])
    v["experience_years"] = value
    return RequirementFilter.matches(v, {"experience": "Без опыта"})

def cli(*args):
    p = subprocess.run([sys.executable, "-m", "lr5.cli", *args],
                       cwd=BASE, capture_output=True, text=True, encoding="utf-8")
    try:
        body = json.loads(p.stdout)
        if "error" in body:
            return {"exit": p.returncode, "error": body["error"]}
        return {"exit": p.returncode, "count": body["count"],
                "ids": [v["id"] for v in body["items"]]}
    except (ValueError, KeyError):
        return {"exit": p.returncode,
                "stderr_last": p.stderr.strip().splitlines()[-1] if p.stderr else ""}

def damaged():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    data["vacancies"][0]["title"] = None
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "damaged.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return cli("--data", str(path), "search", "--q", "python")

# ID, type, requirement, action/data, expected, actual function.
CASES = [
 ("TC-01","Позитивный","ФТ-01","search({})",ids(1,2,3,4),lambda:search({})),
 ("TC-02","Позитивный","ФТ-02","q=PYTHON",ids(1),lambda:search({"q":"PYTHON"})),
 ("TC-03","Позитивный","ФТ-02","q=даталаб",ids(2),lambda:search({"q":"даталаб"})),
 ("TC-04","Позитивный","ФТ-03","direction=Аналитика",ids(2),lambda:search({"direction":"Аналитика"})),
 ("TC-05","Позитивный","ФТ-04,05,07","employment=Стажировка; format=Удалённо",ids(1,3),lambda:search({"employment":"Стажировка","format":"Удалённо"})),
 ("TC-06","Позитивный","ФТ-06,07","experience=Без опыта; direction=Разработка ПО",ids(1,3),lambda:search({"experience":"Без опыта","direction":"Разработка ПО"})),
 ("TC-07","Граничный","ФТ-02","q=строка из пробелов",ids(1,2,3,4),lambda:search({"q":"   "})),
 ("TC-08","Граничный","ФТ-06","experience_years=0 (int)",True,lambda:experience(0)),
 ("TC-09","Граничный","ФТ-06","experience_years=1",False,lambda:experience(1)),
 ("TC-10","Граничный","ФТ-06","experience_years=null",False,lambda:experience(None)),
 ("TC-11","Граничный","ФТ-06","experience_years='0' (str)",False,lambda:experience("0")),
 ("TC-12","Граничный","ФТ-06","experience_years=False (bool)",False,lambda:experience(False)),
 ("TC-13","Граничный","ФТ-07,10","direction=Аналитика; experience=Без опыта",ids(),lambda:search({"direction":"Аналитика","experience":"Без опыта"})),
 ("TC-14","Негативный","Контракт API","experience=Любой стаж","INVALID_FILTER",lambda:search({"experience":"Любой стаж"})),
 ("TC-15","Негативный","Контракт API","salary=100","INVALID_FILTER",lambda:search({"salary":"100"})),
 ("TC-16","Негативный","Контракт API","q=42 (int)","INVALID_FILTER",lambda:search({"q":42})),
 ("TC-17","Негативный","ФТ-01,08","CLI get 5",{"exit":2,"error":"NOT_FOUND"},lambda:cli("get","5")),
 ("TC-18","Граничный","ФТ-10","CLI search --q НЕТ_СОВПАДЕНИЙ",{"exit":0,**ids()},lambda:cli("search","--q","НЕТ_СОВПАДЕНИЙ")),
 ("TC-19","Негативный","Контракт API","CLI search --experience Любой стаж",{"exit":2,"error":"INVALID_FILTER"},lambda:cli("search","--experience","Любой стаж")),
 ("TC-20","Негативный","Контракт DATA_ERROR","CLI search --q python; title=null",{"exit":3,"error":"DATA_ERROR"},damaged),
 ("TC-21", "Позитивный", "ФТ-02,07", "{'q': 'Python ТехСтарт'}", ids(1), lambda:search({'q': 'Python ТехСтарт'})),
 ("TC-22", "Позитивный", "ФТ-02,07", "{'q': 'ТехСтарт PYTHON'}", ids(1), lambda:search({'q': 'ТехСтарт PYTHON'})),
 ("TC-23", "Граничный", "ФТ-02,07", "{'q': '  Python\\t  ТехСтарт  '}", ids(1), lambda:search({'q': '  Python\t  ТехСтарт  '})),
 ("TC-24", "Негативный", "ФТ-02,07", "{'q': 'Python отсутствует'}", ids(), lambda:search({'q': 'Python отсутствует'})),
 ("TC-25", "Негативный", "ФТ-02,07", "{'q': 'Python ТехСтарт', 'direction': 'Аналитика'}", ids(), lambda:search({'q': 'Python ТехСтарт', 'direction': 'Аналитика'})),
 ("TC-26", "Позитивный", "ФТ-02,07", "{'q': 'Python ТехСтарт', 'experience': 'Без опыта'}", ids(1), lambda:search({'q': 'Python ТехСтарт', 'experience': 'Без опыта'})),
 ("TC-27", "Негативный", "ФТ-02,07", "{'q': 'Учебная компания'}", ids(), lambda:search({'q': 'Учебная компания'})),
 ("TC-28", "Граничный", "ФТ-02,07", "{'q': 'анализ ДатаЛаб', 'experience': 'Без опыта'}", ids(), lambda:search({'q': 'анализ ДатаЛаб', 'experience': 'Без опыта'})),
]

def main():
    results=[]
    for case_id, kind, req, data, expected, run in CASES:
        try:
            actual = run()
        except Exception as e:
            actual = {"exception": type(e).__name__, "message": str(e)}
        results.append(dict(id=case_id, type=kind, requirement=req, data=data,
                            expected=expected, actual=actual,
                            status="PASS" if actual == expected else "FAIL"))
    print(json.dumps(results, ensure_ascii=False, indent=2))
    passed = sum(r["status"]=="PASS" for r in results)
    print(f"PASS={passed}; FAIL={len(results)-passed}; TOTAL={len(results)}", file=sys.stderr)
    return int(passed != len(results))

if __name__ == "__main__":
    raise SystemExit(main())
