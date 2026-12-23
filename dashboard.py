import csv

TITLE = "광회네 공장 온도 관제판"  # 대시보드 이름
THRESHOLD = 58  # 경보 기준값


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


def main():
    records = read_records()
    print_summary(summarize(records))


if __name__ == "__main__":
    main()
