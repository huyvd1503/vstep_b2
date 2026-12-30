"""Đọc bảng trong cum_tu.md và cập nhật dữ liệu thẻ trong flashcard.html."""
import json
import re
from pathlib import Path

goc = Path(__file__).resolve().parent
the = []
for so, dong in enumerate((goc / "cum_tu.md").read_text(encoding="utf-8").splitlines(), 1):
    if not re.match(r"\|\s*\d", dong):
        continue
    o = [x.strip() for x in dong.strip().strip("|").split("|")]
    # Ô cuối trống có thể bị strip mất
    o += [""] * (6 - len(o))
    if len(o) != 6 or not all(o[:5]):
        raise SystemExit(f"cum_tu.md dòng {so}: cần đủ ngày, cụm từ, phiên âm, cách đọc, nghĩa")
    the.append(dict(zip(("ngay", "tu", "ipa", "doc", "nghia", "cau"), (x.replace("*", "") for x in o))))

tu = [t["tu"] for t in the]
trung = {t for t in tu if tu.count(t) > 1}
if trung:
    raise SystemExit(f"Cụm từ bị trùng: {', '.join(sorted(trung))}")

trang = goc / "flashcard.html"
du_lieu = json.dumps(the, ensure_ascii=False, indent=1).replace("<", "\\u003c")
moi, n = re.subn(
    r'(<script id="du-lieu" type="application/json">).*?(</script>)',
    lambda m: m[1] + "\n" + du_lieu + "\n" + m[2],
    trang.read_text(encoding="utf-8"),
    flags=re.S,
)
if n != 1:
    raise SystemExit("Không tìm thấy khối dữ liệu trong flashcard.html")
trang.write_text(moi, encoding="utf-8")
print(f"Đã cập nhật {len(the)} thẻ")
