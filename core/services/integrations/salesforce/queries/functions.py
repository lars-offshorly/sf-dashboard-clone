def divide_numeric_reports(*numeric_report_responses) -> dict:
    value = numeric_report_responses[0]["value"]
    for x in numeric_report_responses[1:]:
        if not x["value"]:
            value = 0
            break
        value /= x["value"]
    response = numeric_report_responses[0]
    response["value"] = value
    return response


def assign_group_names_for_numeric_reports(
    *numeric_report_responses: dict, group_names: list[str]
) -> tuple[dict, ...]:
    for i, x in enumerate(numeric_report_responses):
        x["group_name"] = group_names[i]
    return numeric_report_responses


def group_by(records_list: dict, field: str) -> list[dict]:
    groups = {}
    for x in records_list:
        if x[field] not in groups:
            groups[x[field]] = x
            groups[x[field]]["group_value"] = 0
        groups[x[field]]["group_value"] += 1
    return [v | {"group_name": k} for k, v in groups.items()]
