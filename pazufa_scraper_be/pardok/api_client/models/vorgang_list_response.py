from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.vorgang_document import VorgangDocument


T = TypeVar("T", bound="VorgangListResponse")


@_attrs_define
class VorgangListResponse:
    """
    Attributes:
        num_found (int): Gesamtanzahl der Treffer
        documents (list[VorgangDocument]): Vorgang-Dokumente mit eingebetteter Unterlagen-Liste
        cursor (None | str | Unset): Cursor für die nächste Seite
    """

    num_found: int
    documents: list[VorgangDocument]
    cursor: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        num_found = self.num_found

        documents = []
        for documents_item_data in self.documents:
            documents_item = documents_item_data.to_dict()
            documents.append(documents_item)

        cursor: None | str | Unset
        if isinstance(self.cursor, Unset):
            cursor = UNSET
        else:
            cursor = self.cursor

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "numFound": num_found,
                "documents": documents,
            }
        )
        if cursor is not UNSET:
            field_dict["cursor"] = cursor

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.vorgang_document import VorgangDocument

        d = dict(src_dict)
        num_found = d.pop("numFound")

        documents = []
        _documents = d.pop("documents")
        for documents_item_data in _documents:
            documents_item = VorgangDocument.from_dict(documents_item_data)

            documents.append(documents_item)

        def _parse_cursor(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        cursor = _parse_cursor(d.pop("cursor", UNSET))

        vorgang_list_response = cls(
            num_found=num_found,
            documents=documents,
            cursor=cursor,
        )

        vorgang_list_response.additional_properties = d
        return vorgang_list_response

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
