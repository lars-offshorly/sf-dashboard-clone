def get_dashboard_shared_sns_message(dashboard):
    return {
        "messageType": "dashboardShared",
        "dashboardId": dashboard["dashboard_id"],
        "name": dashboard["name"],
        "sharedBy": dashboard["shared_by"],
        "userId": dashboard["user_id"],
        "status": dashboard["status"],
    }


def get_dashboard_unshared_sns_message(dashboard):
    return {
        "messageType": "dashboardUnshared",
        "dashboardId": dashboard["dashboard_id"],
        "name": dashboard["name"],
        "sharedBy": dashboard["shared_by"],
        "userId": dashboard["user_id"],
    }


def get_widget_template_shared_sns_message(widget_template_id, shared_to):
    return {
        "messageType": "widgetTemplateShared",
        "id": widget_template_id,
        "sharedTo": shared_to,
    }
