from datetime import datetime, timezone
from typing import Annotated
from pydantic import AfterValidator, BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
def _ensure_utc(value:datetime)->datetime:
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
UTCDateTime=Annotated[datetime,AfterValidator(_ensure_utc)]
class InputSchema(BaseModel):
    model_config=ConfigDict(alias_generator=to_camel,populate_by_name=True)
class OutputSchema(BaseModel):
    model_config=ConfigDict(alias_generator=to_camel,populate_by_name=True,from_attributes=True)
