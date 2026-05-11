import io
from typing import Dict

import requests

from core.conf import settings
from core.services.domain.modules import OrchestrationClient, DataFormulationClient
from core.services.domain.modules.data_formulation.exceptions import (
    DownloadTaskIsPendingException,
)


def download_data_formulation_task_result(
    task_id: str, organization_slug: str
) -> Dict[str, io.StringIO]:
    data_formulation_client = DataFormulationClient(
        settings.DATA_FORMULATION_TOKEN, organization_slug  # type: ignore
    )
    orchestration_client = OrchestrationClient(
        settings.ORCHESTRATION_TOKEN, organization_slug  # type: ignore
    )
    response = data_formulation_client.send_graphql_request(
        f"""{{ backgroundTasks(limit: 1, offset: 0, orderBy: "id", id_In: [{task_id}]) {{
            items {{
                status
                result
            }}
        }}
        }}"""
    )

    task_data = response["data"]["backgroundTasks"]["items"][0]
    status = task_data["status"]
    if status == "completed":
        file_name_to_id = task_data["result"]
    elif status == "pending":
        raise DownloadTaskIsPendingException(task_id=task_id)
    else:
        raise Warning("Download task failed.")

    file_ids = list(file_name_to_id.values())
    orchestration_response = orchestration_client.get_files(pks=file_ids)
    download_urls = {
        f["id"]: f["presignedDownloadUrl"] for f in orchestration_response["results"]
    }

    results = [
        (
            file_id,
            io.StringIO(requests.get(download_url, timeout=60).content.decode("utf-8")),
        )
        for (file_id, download_url) in download_urls.items()
    ]

    file_names = list(file_name_to_id.keys())
    file_name_to_content = {}
    for file_id, content in results:
        original_name = file_names[file_ids.index(file_id)]
        file_name_to_content[original_name] = content

    return file_name_to_content
