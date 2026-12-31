from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="VorgangDocumentUnterlagenItemUrheberKoerperschaftItem")


@_attrs_define
class VorgangDocumentUnterlagenItemUrheberKoerperschaftItem:
    """
    Attributes:
        main (str | Unset):
        y (str | Unset):
    """

    main: str | Unset = UNSET
    y: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        main = self.main

        y = self.y

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if main is not UNSET:
            field_dict["main"] = main
        if y is not UNSET:
            field_dict["Y"] = y

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        main = d.pop("main", UNSET)

        y = d.pop("Y", UNSET)

        vorgang_document_unterlagen_item_urheber_koerperschaft_item = cls(
            main=main,
            y=y,
        )

        vorgang_document_unterlagen_item_urheber_koerperschaft_item.additional_properties = d
        return vorgang_document_unterlagen_item_urheber_koerperschaft_item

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
