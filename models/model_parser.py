from dataclasses import fields, is_dataclass
from typing import TypeVar, get_type_hints, get_origin, get_args

T = TypeVar("T")


class ModelParser:
    @staticmethod
    def parse(data: dict, model: type[T], list_key: str | None = None, inner_model: type | None = None) -> T:
        model_fields = {field.name for field in fields(model)}
        type_hints = get_type_hints(model)

        filtered_data = {}
        for key, value in data.items():
            if key not in model_fields:
                continue

            if value is not None:
                field_type = type_hints.get(key)
                origin = get_origin(field_type)
                args = get_args(field_type)

                if origin is list and args and is_dataclass(args[0]) and isinstance(value, list):
                    value = [ModelParser.parse(item, model=args[0]) for item in value] # type: ignore
                else:
                    target_cls = next((arg for arg in args if is_dataclass(arg)), field_type)
                    if is_dataclass(target_cls) and isinstance(value, dict):
                        value = ModelParser.parse(value, model=target_cls) # type: ignore

            filtered_data[key] = value

        if inner_model and list_key:
            raw_data = data[list_key]
            filtered_data[list_key] = [
                ModelParser.parse(item, model=inner_model) for item in raw_data
            ]

        return model(**filtered_data)
