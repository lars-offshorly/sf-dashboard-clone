import json


class JsonLoadClient:
    def __init__(self, file_name: str):
        self.file_name = file_name

    def _load_data(self, key=None):
        with open(self.file_name, "r", encoding="utf-8") as json_file:
            data = json.load(json_file)
            if key:
                return data.get(key, [])
            return data

    def get_categories(self):
        return self._load_data("categories")

    def get_widget_types(self):
        return self._load_data("widget_types")

    def get_widget_categories(self):
        return self._load_data("widget_categories")

    def get_dashboard_templates(self):
        return self._load_data("dashboard_templates")

    def get_widget_templates_by_uid(self):
        return self._load_data("widget_templates_with_uid")
