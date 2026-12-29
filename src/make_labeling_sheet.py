"""뽑은 댓글을 직접 분류할 엑셀 표로 만든다. (pip install openpyxl)

실행: python src/make_labeling_sheet.py data/sample100.csv data/labeling100.xlsx "2차 "
"""
import csv
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

GUIDE = [
    ("구분", "언제 고르나"),
    ("긍정", "영화가 좋았다, 재밌었다고 하거나 영화를 옹호하는 댓글. 아쉬운 점이 있어도 결론이 좋으면 긍정"),
    ("부정", "영화나 각본, 연출, 캐릭터에 실망하거나 비판하는 댓글. '의리로 보는 영화'처럼 돌려 말한 불만도 부정"),
    ("애매", "영화를 평가하지만 좋은 점과 나쁜 점이 비슷해 어느 쪽인지 정하기 어려운 댓글"),
    ("무관", "영화가 좋은지 나쁜지 말하지 않은 댓글. 설정 질문, 떡밥, 단순 농담, 유튜버나 영상 이야기, 다른 영화 이야기"),
    ("조롱", "영화나 제작진을 농담이나 비유로 놀리면 '예'. '개노잼'처럼 직접 비판하기만 하면 비워 둔다"),
]


def fill(sheet, rows, widths):
    for r, row in enumerate(rows, 1):
        for c, value in enumerate(row, 1):
            cell = sheet.cell(r, c, value)
            if isinstance(value, str):
                cell.data_type = "s"  # '='로 시작하는 댓글이 수식이 되지 않게 한다
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for c, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(c)].width = width
        head = sheet.cell(1, c)
        head.font, head.fill = Font(bold=True), PatternFill("solid", fgColor="F3F3F3")


def main():
    source, target, prefix = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "")
    with open(source, encoding="utf-8-sig") as f:
        sample = list(csv.DictReader(f))
    book = Workbook()
    sheet = book.active
    sheet.title = prefix + "분류"
    kind = {"review": "리뷰", "shorts": "쇼츠·유머"}
    fill(sheet, [["번호", "댓글", "분류", "조롱", "영상"]] + [
        [int(r["번호"]), r["text"], None, None, f'{kind[r["group"]]} / {r["channel"]}'] for r in sample],
        [6, 52, 11, 9, 24])
    sheet.freeze_panes = "A2"
    last = len(sample) + 1
    for column, options in (("C", "긍정,부정,애매,무관"), ("D", "예")):
        rule = DataValidation(type="list", formula1=f'"{options}"', allow_blank=True)
        sheet.add_data_validation(rule)
        rule.add(f"{column}2:{column}{last}")
    fill(book.create_sheet(prefix + "기준"), GUIDE, [10, 80])
    book.save(target)


if __name__ == "__main__":
    main()
