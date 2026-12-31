from enum import StrEnum


class GetPlenarprotokollListFormat(StrEnum):
    JSON = "json"
    XML = "xml"

    def __str__(self) -> str:
        return str(self.value)
