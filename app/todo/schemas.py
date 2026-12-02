from pydantic import BaseModel, Field, model_validator


class CreateTodo(BaseModel):
    title: str = Field(min_length=5, max_length=255)
    description: str = Field(default="", max_length=500)
    is_done: bool = Field(default=False)


class UpdateTodo(BaseModel):
    title: str | None = Field(default=None)
    description: str | None = Field(default=None)
    is_done: bool | None = Field(default=None)

    @model_validator(mode="after")
    def update_todo_data(self):
        if self.title is None and self.description is None and self.is_done is None:
            raise ValueError(
                "Atleast one field from title, description and is_none is required"
            )
        return self
