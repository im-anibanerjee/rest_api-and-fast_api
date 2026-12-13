from pydantic import BaseModel, ConfigDict


class Schema(BaseModel):
    """ parent of every response schema; from_attributes lets it read sqlalchemy objects """

    model_config = ConfigDict(from_attributes=True)


class Page[T](Schema):
    """ one page of a long list, plus how many items there are in total """

    items: list[T]
    total: int
    page: int
    page_size: int
