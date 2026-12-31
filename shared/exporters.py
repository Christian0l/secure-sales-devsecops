"""Herencia y polimorfismo: cada exportador redefine write()."""
import csv
import json

from django.http import HttpResponse


class Exporter:
    content_type = "text/plain"
    extension = "txt"

    def __init__(self, filename, headers, rows):
        self.filename = filename
        self.headers = headers
        self.rows = rows

    def write(self, response):
        raise NotImplementedError

    def response(self):
        response = HttpResponse(content_type=self.content_type)
        response["Content-Disposition"] = (
            f'attachment; filename="{self.filename}.{self.extension}"'
        )
        self.write(response)
        return response


class CsvExporter(Exporter):
    content_type = "text/csv; charset=utf-8"
    extension = "csv"

    @staticmethod
    def safe(value):
        """Impide que Excel ejecute como fórmula un texto escrito por un usuario."""
        if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
            return "'" + value
        return value

    def write(self, response):
        response.write("\ufeff")  # BOM: Excel muestra bien las tildes
        writer = csv.writer(response)
        writer.writerow(self.headers)
        writer.writerows([self.safe(v) for v in row] for row in self.rows)


class JsonExporter(Exporter):
    content_type = "application/json"
    extension = "json"

    def write(self, response):
        data = [dict(zip(self.headers, row, strict=True)) for row in self.rows]
        json.dump(data, response, default=str, ensure_ascii=False, indent=2)


EXPORTERS = {"csv": CsvExporter, "json": JsonExporter}
