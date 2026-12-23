import csv
from html import escape

TITLE = "광회네 공장 온도 관제판"  # 대시보드 이름
THRESHOLD = 58  # 경보 기준값
BAR_BASE = 45  # 막대 시작 온도


def read_records():  # 센서 기록 읽기
    with open("sensor_log.csv", newline="", encoding="utf-8") as file:
        return [(row["시간"], float(row["온도"])) for row in csv.DictReader(file)]


def summarize(records):  # 요약 숫자 계산
    temperatures = [temperature for _, temperature in records]
    hottest_time, hottest = max(records, key=lambda record: record[1])
    return {
        "count": len(records),  # 기록 수
        "average": sum(temperatures) / len(temperatures),  # 평균 온도
        "hottest": hottest,  # 가장 높은 온도
        "hottest_time": hottest_time,  # 가장 높은 시간
        "alerts": sum(temperature > THRESHOLD for temperature in temperatures),  # 초과 횟수
    }


def print_summary(summary):  # 요약 출력
    print(TITLE)
    print(f'기록 수: {summary["count"]}개')
    print(f'평균 온도: {summary["average"]:.1f}도')
    print(f'가장 높은 온도: {summary["hottest"]}도 ({summary["hottest_time"]})')
    print(f'기준값({THRESHOLD}도) 초과 횟수: {summary["alerts"]}회')


def print_board(records):  # 상황판 출력
    print()
    for time, temperature in records:
        bar = "■" * max(0, int(temperature - BAR_BASE))  # 1도마다 한 칸
        alert = " 경보" if temperature > THRESHOLD else ""  # 초과 표시
        print(f"{time} {temperature} {bar}{alert}")


def make_chart(records):  # 막대 그래프 SVG
    width, height = 820, 300  # 그래프 크기
    left, right, top, bottom = 44, 60, 24, 32  # 여백
    highest = max(70, max(temperature for _, temperature in records) + 5)  # 세로축 끝
    plot_width = width - left - right
    plot_height = height - top - bottom
    step = plot_width / len(records)  # 막대 간격
    bar_width = min(44, step * 0.6)  # 막대 너비

    def y(value):  # 온도의 세로 위치
        return top + plot_height * (1 - value / highest)

    parts = []
    for tick in range(0, int(highest) + 1, 20):  # 눈금
        parts.append(f'<line class="grid" x1="{left}" x2="{width - right}" y1="{y(tick):.1f}" y2="{y(tick):.1f}"/>')
        parts.append(f'<text x="{left - 8}" y="{y(tick) + 4:.1f}" text-anchor="end">{tick}</text>')
    for index, (time, temperature) in enumerate(records):  # 막대
        center = left + step * (index + 0.5)
        kind = "alert" if temperature > THRESHOLD else "normal"
        parts.append(
            f'<rect class="{kind}" x="{center - bar_width / 2:.1f}" y="{y(temperature):.1f}" '
            f'width="{bar_width:.1f}" height="{y(0) - y(temperature):.1f}" rx="3">'
            f"<title>{escape(time)} {temperature}도</title></rect>"
        )
        parts.append(f'<text class="value" x="{center:.1f}" y="{y(temperature) + 34:.1f}" text-anchor="middle">{temperature}</text>')
        parts.append(f'<text x="{center:.1f}" y="{height - 10}" text-anchor="middle">{escape(time)}</text>')
    parts.append(f'<line class="limit" x1="{left}" x2="{width - right}" y1="{y(THRESHOLD):.1f}" y2="{y(THRESHOLD):.1f}"/>')  # 기준선
    parts.append(f'<text x="{width - right + 6}" y="{y(THRESHOLD) + 4:.1f}">{THRESHOLD}도</text>')
    return f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="시간별 온도 막대 그래프">{"".join(parts)}</svg>'


def write_report(records, summary):  # 웹 대시보드 저장
    cards = [
        ("기록 수", f'{summary["count"]}개', ""),
        ("평균 온도", f'{summary["average"]:.1f}도', ""),
        ("가장 높은 온도", f'{summary["hottest"]}도', summary["hottest_time"]),
        ("경보 수", f'{summary["alerts"]}회', f"{THRESHOLD}도 초과"),
    ]
    card_html = "".join(
        f'<div class="card"><p>{name}</p><strong>{value}</strong><small>{escape(note)}</small></div>'
        for name, value, note in cards
    )
    row_html = "".join(
        f'<tr><td>{escape(time)}</td><td>{temperature}도</td><td>{"🔴 경보" if temperature > THRESHOLD else "정상"}</td></tr>'
        for time, temperature in records
    )
    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(TITLE)}</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #f3f6fb; color: #1b2433; font-family: "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; }}
header {{ background: #1f5fbf; color: #fff; padding: 24px 0; }}
header h1, main {{ width: min(920px, 100% - 32px); margin: 0 auto; }}
h1 {{ font-size: 26px; }}
h2 {{ font-size: 18px; margin: 0 0 12px; }}
main {{ padding: 24px 0 40px; display: grid; gap: 20px; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }}
.card, section {{ background: #fff; border: 1px solid #dbe3ef; border-radius: 10px; padding: 18px; }}
.card p {{ margin: 0; color: #56637a; font-size: 14px; }}
.card strong {{ display: block; margin: 6px 0 2px; font-size: 28px; }}
.card small {{ color: #56637a; }}
svg {{ width: 100%; height: auto; display: block; }}
svg text {{ font-size: 13px; fill: #56637a; }}
svg .value {{ fill: #fff; font-weight: 700; }}
.normal {{ fill: #2a78d6; }}
.alert {{ fill: #d03b3b; }}
.grid {{ stroke: #e6ebf3; }}
.limit {{ stroke: #1b2433; stroke-dasharray: 5 4; }}
.legend {{ margin: 0 0 8px; color: #56637a; font-size: 14px; }}
.legend i {{ display: inline-block; width: 12px; height: 12px; border-radius: 3px; margin: 0 5px 0 12px; }}
.legend i:first-child {{ margin-left: 0; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: 9px 8px; border-bottom: 1px solid #e6ebf3; text-align: left; }}
th {{ color: #56637a; font-size: 14px; }}
</style>
</head>
<body>
<header><h1>{escape(TITLE)}</h1></header>
<main>
<div class="cards">{card_html}</div>
<section><h2>시간별 온도 (도)</h2>
<p class="legend"><i style="background:#2a78d6"></i>정상<i style="background:#d03b3b"></i>경보 ({THRESHOLD}도 초과)</p>
{make_chart(records)}</section>
<section><h2>전체 기록</h2>
<table><thead><tr><th>시간</th><th>온도</th><th>상태</th></tr></thead><tbody>{row_html}</tbody></table></section>
</main>
</body>
</html>
"""
    with open("report.html", "w", encoding="utf-8") as file:
        file.write(page)


def main():
    records = sorted(read_records())  # 시간 순서
    summary = summarize(records)
    print_summary(summary)
    print_board(records)
    write_report(records, summary)


if __name__ == "__main__":
    main()
