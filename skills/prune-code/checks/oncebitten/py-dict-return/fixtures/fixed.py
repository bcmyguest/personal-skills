from pydantic import BaseModel


class Summary(BaseModel):
    count: int
    total: float


def summarize(rows) -> Summary:
    return Summary(count=len(rows), total=sum(row.amount for row in rows))
