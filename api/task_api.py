from api.generic_api import GenericApi
from api.api_result import ApiResult
from models.task import Task, TaskAnswer
from models.page import Page
from models.model_parser import ModelParser


class TaskApi:
    def __init__(self, task_generic_api: GenericApi[Task], page_generic_api: GenericApi[Page]):
        self.task_generic_api = task_generic_api
        self.page_generic_api = page_generic_api
        self.client = task_generic_api.client
        self.endpoint = task_generic_api.endpoint

    def get_task_by_id(self, task_id: int ) -> ApiResult[Task]:
        return self.task_generic_api.get_by_id(task_id)

    def create_task(self, task_data: dict) -> ApiResult[Task]:
        return self.task_generic_api.create(task_data)

    def update_task(self, task_id: int | str, task_data: dict) -> ApiResult[Task]:
        return self.task_generic_api.update(item_id=task_id, data=task_data)

    def delete_task(self, task_id: int | str) -> ApiResult[Task]:
        return self.task_generic_api.delete(item_id=task_id)


    def get_tasks(self, **kwargs) -> ApiResult[Page[Task]]:
        query_params = {
            "page": 0, 
            "size": 5, 
            "sortBy": "createdAt", 
            "sortDir": "desc"
        }
        query_params.update(kwargs)
        return self.page_generic_api.get_page(
            sub_endpoint=None,
            params=query_params,
            list_key="content",
            inner_model=Task
        )

    def get_my_tasks(self, **kwargs) -> ApiResult[Page[Task]]:
        query_params = {
            "page": 0, 
            "size": 5, 
            "sortBy": "createdAt", 
            "sortDir": "desc"
        }
        query_params.update(kwargs)
        return self.page_generic_api.get_page(
            sub_endpoint="my",
            params=query_params,
            list_key="content",
            inner_model=Task
        )

    def get_my_task_by_id(self, task_id: int | str) -> ApiResult[Task]:
        response = self.client.get(self.endpoint, "my", task_id)
        model = None
        if 200 <= response.status_code < 300 and response.content:
            model = ModelParser.parse(response.json(), Task)
        return ApiResult(response=response, data=model)


    def submit_answer(self, task_id: int | str, answer_data: dict) -> ApiResult[TaskAnswer]:
        response = self.client.post(self.endpoint, task_id, "answers", data=answer_data)
        model = None
        if 200 <= response.status_code < 300 and response.content:
            model = ModelParser.parse(response.json(), TaskAnswer)
        return ApiResult(response=response, data=model)
