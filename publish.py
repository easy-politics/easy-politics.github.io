"""새 뉴스를 웹사이트에 올린다.
사용법: python publish.py <db_get 결과 파일>  (파일 없이 실행하면 아직 안 올라간 것만 올린다)"""
import json, re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE / "days.json"
FIELDS = ("date", "time", "summary", "issues", "watch")

def git(*a, check=True):
    r = subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True, encoding="utf-8", timeout=90)
    if check and r.returncode:
        sys.exit(f"git {a[0]} 실패: {r.stderr.strip()}")
    return r.stdout.strip()

days = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
if len(sys.argv) > 1:
    line = next(l for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if l.lstrip().startswith("{"))
    raw = json.loads(line)
    raw = raw.get("data", raw)
    day = {k: raw[k] for k in FIELDS if k in raw}
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", day.get("date", "")) or not day.get("issues"):
        sys.exit("날짜나 뉴스가 없는 파일이라 올리지 않았어요.")
    if any(not i.get("title") or not i.get("easy") for i in day["issues"]):
        sys.exit("제목이나 설명이 빈 뉴스가 있어 올리지 않았어요.")
    days = sorted([d for d in days if d["date"] != day["date"]] + [day], key=lambda d: d["date"], reverse=True)[:90]
    OUT.write_text(json.dumps(days, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{day['date']} 뉴스 {len(day['issues'])}개를 days.json에 넣었어요.")

if not (HERE / ".git").exists() or not git("remote"):
    sys.exit("아직 GitHub에 연결되지 않아 파일만 만들었어요.")
git("add", "index.html", "img", "days.json", "publish.py", "README.md", ".gitignore")
if git("status", "--porcelain", "--untracked-files=no"):
    git("commit", "-m", f"뉴스 업데이트 {days[0]['date']} {days[0].get('time', '')}".strip())
git("push", "origin", "main")
print("웹사이트에 올렸어요. 1~2분 뒤에 보여요.")
