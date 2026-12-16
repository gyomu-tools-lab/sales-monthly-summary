"""ツール共通の例外。"""


class ToolError(Exception):
    """利用者向けの日本語メッセージを持つエラーの基底クラス。"""


class CsvError(ToolError):
    """入力CSVが読めない・集計できない場合のエラー。"""


class SummaryError(ToolError):
    """集計結果のExcel出力に失敗した場合のエラー。"""
