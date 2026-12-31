from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="VorgangDocumentVorgangsdeskriptorItem")


@_attrs_define
class VorgangDocumentVorgangsdeskriptorItem:
    """
    Attributes:
        titel (str | Unset):
        deskriptor (str | Unset):
    """

    titel: str | Unset = UNSET
    deskriptor: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        titel = self.titel

        deskriptor = self.deskriptor

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if titel is not UNSET:
            field_dict["titel"] = titel
        if deskriptor is not UNSET:
            field_dict["deskriptor"] = deskriptor

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        titel = d.pop("titel", UNSET)

        deskriptor = d.pop("deskriptor", UNSET)

        vorgang_document_vorgangsdeskriptor_item = cls(
            titel=titel,
            deskriptor=deskriptor,
        )

        vorgang_document_vorgangsdeskriptor_item.additional_properties = d
        return vorgang_document_vorgangsdeskriptor_item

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
