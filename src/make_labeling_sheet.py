"""data/sample200.csv를 직접 분류할 엑셀 표로 만든다. (pip install openpyxl)

실행: python src/make_labeling_sheet.py
"""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

DATA = Path(__file__).resolve().parent.parent / "data"
GUIDE = [
    ("구분", "언제 고르나"),
    ("긍정", "영화가 좋았다, 재밌었다고 하거나 영화를 옹호하는 댓글"),
    ("부정", "영화나 각본, 연출, 캐릭터에 실망하거나 비판하는 댓글. 비꼬는 말도 뜻이 나쁘면 부정"),
    ("애매", "좋은 점과 나쁜 점이 비슷하게 섞였거나, 영화 이야기인데 좋은지 나쁜지 알 수 없는 댓글"),
    ("무관", "영화 평가가 아닌 댓글. 유튜버 이야기, 설정 질문, 단순 농담, 다른 영화 이야기"),
    ("조롱", "영화를 웃음거리로 삼거나 비꼬면 '예'. 아니면 비워 둔다. 위 네 가지 분류와 따로 표시한다"),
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
    with open(DATA / "sample200.csv", encoding="utf-8-sig") as f:
        sample = list(csv.DictReader(f))
    book = Workbook()
    sheet = book.active
    sheet.title = "분류"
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
    fill(book.create_sheet("기준"), GUIDE, [10, 80])
    book.save(DATA / "labeling200.xlsx")


if __name__ == "__main__":
    main()
