from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    """Maps the API's camelCase to snake_case. Unknown fields are ignored.

    Validation errors do not print the input, because it can hold tokens or passwords.
    """

    model_config = ConfigDict(alias_generator=to_camel, hide_input_in_errors=True)
