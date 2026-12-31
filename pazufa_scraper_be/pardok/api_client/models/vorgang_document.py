from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.vorgang_document_aktualisiert_item import (
        VorgangDocumentAktualisiertItem,
    )
    from ..models.vorgang_document_angelegt_item import VorgangDocumentAngelegtItem
    from ..models.vorgang_document_id_item import VorgangDocumentIdItem
    from ..models.vorgang_document_nebeneintrag_item import (
        VorgangDocumentNebeneintragItem,
    )
    from ..models.vorgang_document_pdf_url_item import VorgangDocumentPdfUrlItem
    from ..models.vorgang_document_typ_item import VorgangDocumentTypItem
    from ..models.vorgang_document_unterlagen_item import VorgangDocumentUnterlagenItem
    from ..models.vorgang_document_vorgangsdeskriptor_item import (
        VorgangDocumentVorgangsdeskriptorItem,
    )
    from ..models.vorgang_document_vorgangsnummer_item import (
        VorgangDocumentVorgangsnummerItem,
    )
    from ..models.vorgang_document_vorgangstyp_item import (
        VorgangDocumentVorgangstypItem,
    )
    from ..models.vorgang_document_wahlperiode_item import (
        VorgangDocumentWahlperiodeItem,
    )


T = TypeVar("T", bound="VorgangDocument")


@_attrs_define
class VorgangDocument:
    """
    Attributes:
        typ (list[VorgangDocumentTypItem] | Unset):
        id (list[VorgangDocumentIdItem] | Unset):
        vorgangstyp (list[VorgangDocumentVorgangstypItem] | Unset):
        wahlperiode (list[VorgangDocumentWahlperiodeItem] | Unset):
        vorgangsnummer (list[VorgangDocumentVorgangsnummerItem] | Unset):
        aktualisiert (list[VorgangDocumentAktualisiertItem] | Unset):
        datum (str | Unset): Dokumentdatum als YYYY.MM.DD (max. Datum der Unterlagen); leerer String, wenn kein Datum
            vorhanden.
        angelegt (list[VorgangDocumentAngelegtItem] | Unset):
        vorgangsdeskriptor (list[VorgangDocumentVorgangsdeskriptorItem] | Unset):
        nebeneintrag (list[VorgangDocumentNebeneintragItem] | Unset):
        unterlagen (list[VorgangDocumentUnterlagenItem] | Unset):
        pdf_url (list[VorgangDocumentPdfUrlItem] | Unset):
    """

    typ: list[VorgangDocumentTypItem] | Unset = UNSET
    id: list[VorgangDocumentIdItem] | Unset = UNSET
    vorgangstyp: list[VorgangDocumentVorgangstypItem] | Unset = UNSET
    wahlperiode: list[VorgangDocumentWahlperiodeItem] | Unset = UNSET
    vorgangsnummer: list[VorgangDocumentVorgangsnummerItem] | Unset = UNSET
    aktualisiert: list[VorgangDocumentAktualisiertItem] | Unset = UNSET
    datum: str | Unset = UNSET
    angelegt: list[VorgangDocumentAngelegtItem] | Unset = UNSET
    vorgangsdeskriptor: list[VorgangDocumentVorgangsdeskriptorItem] | Unset = UNSET
    nebeneintrag: list[VorgangDocumentNebeneintragItem] | Unset = UNSET
    unterlagen: list[VorgangDocumentUnterlagenItem] | Unset = UNSET
    pdf_url: list[VorgangDocumentPdfUrlItem] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        typ: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.typ, Unset):
            typ = []
            for typ_item_data in self.typ:
                typ_item = typ_item_data.to_dict()
                typ.append(typ_item)

        id: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.id, Unset):
            id = []
            for id_item_data in self.id:
                id_item = id_item_data.to_dict()
                id.append(id_item)

        vorgangstyp: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.vorgangstyp, Unset):
            vorgangstyp = []
            for vorgangstyp_item_data in self.vorgangstyp:
                vorgangstyp_item = vorgangstyp_item_data.to_dict()
                vorgangstyp.append(vorgangstyp_item)

        wahlperiode: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.wahlperiode, Unset):
            wahlperiode = []
            for wahlperiode_item_data in self.wahlperiode:
                wahlperiode_item = wahlperiode_item_data.to_dict()
                wahlperiode.append(wahlperiode_item)

        vorgangsnummer: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.vorgangsnummer, Unset):
            vorgangsnummer = []
            for vorgangsnummer_item_data in self.vorgangsnummer:
                vorgangsnummer_item = vorgangsnummer_item_data.to_dict()
                vorgangsnummer.append(vorgangsnummer_item)

        aktualisiert: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.aktualisiert, Unset):
            aktualisiert = []
            for aktualisiert_item_data in self.aktualisiert:
                aktualisiert_item = aktualisiert_item_data.to_dict()
                aktualisiert.append(aktualisiert_item)

        datum = self.datum

        angelegt: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.angelegt, Unset):
            angelegt = []
            for angelegt_item_data in self.angelegt:
                angelegt_item = angelegt_item_data.to_dict()
                angelegt.append(angelegt_item)

        vorgangsdeskriptor: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.vorgangsdeskriptor, Unset):
            vorgangsdeskriptor = []
            for vorgangsdeskriptor_item_data in self.vorgangsdeskriptor:
                vorgangsdeskriptor_item = vorgangsdeskriptor_item_data.to_dict()
                vorgangsdeskriptor.append(vorgangsdeskriptor_item)

        nebeneintrag: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.nebeneintrag, Unset):
            nebeneintrag = []
            for nebeneintrag_item_data in self.nebeneintrag:
                nebeneintrag_item = nebeneintrag_item_data.to_dict()
                nebeneintrag.append(nebeneintrag_item)

        unterlagen: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.unterlagen, Unset):
            unterlagen = []
            for unterlagen_item_data in self.unterlagen:
                unterlagen_item = unterlagen_item_data.to_dict()
                unterlagen.append(unterlagen_item)

        pdf_url: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.pdf_url, Unset):
            pdf_url = []
            for pdf_url_item_data in self.pdf_url:
                pdf_url_item = pdf_url_item_data.to_dict()
                pdf_url.append(pdf_url_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if typ is not UNSET:
            field_dict["typ"] = typ
        if id is not UNSET:
            field_dict["id"] = id
        if vorgangstyp is not UNSET:
            field_dict["vorgangstyp"] = vorgangstyp
        if wahlperiode is not UNSET:
            field_dict["wahlperiode"] = wahlperiode
        if vorgangsnummer is not UNSET:
            field_dict["vorgangsnummer"] = vorgangsnummer
        if aktualisiert is not UNSET:
            field_dict["aktualisiert"] = aktualisiert
        if datum is not UNSET:
            field_dict["datum"] = datum
        if angelegt is not UNSET:
            field_dict["angelegt"] = angelegt
        if vorgangsdeskriptor is not UNSET:
            field_dict["vorgangsdeskriptor"] = vorgangsdeskriptor
        if nebeneintrag is not UNSET:
            field_dict["nebeneintrag"] = nebeneintrag
        if unterlagen is not UNSET:
            field_dict["unterlagen"] = unterlagen
        if pdf_url is not UNSET:
            field_dict["pdf_url"] = pdf_url

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.vorgang_document_aktualisiert_item import (
            VorgangDocumentAktualisiertItem,
        )
        from ..models.vorgang_document_angelegt_item import VorgangDocumentAngelegtItem
        from ..models.vorgang_document_id_item import VorgangDocumentIdItem
        from ..models.vorgang_document_nebeneintrag_item import (
            VorgangDocumentNebeneintragItem,
        )
        from ..models.vorgang_document_pdf_url_item import VorgangDocumentPdfUrlItem
        from ..models.vorgang_document_typ_item import VorgangDocumentTypItem
        from ..models.vorgang_document_unterlagen_item import (
            VorgangDocumentUnterlagenItem,
        )
        from ..models.vorgang_document_vorgangsdeskriptor_item import (
            VorgangDocumentVorgangsdeskriptorItem,
        )
        from ..models.vorgang_document_vorgangsnummer_item import (
            VorgangDocumentVorgangsnummerItem,
        )
        from ..models.vorgang_document_vorgangstyp_item import (
            VorgangDocumentVorgangstypItem,
        )
        from ..models.vorgang_document_wahlperiode_item import (
            VorgangDocumentWahlperiodeItem,
        )

        d = dict(src_dict)
        _typ = d.pop("typ", UNSET)
        typ: list[VorgangDocumentTypItem] | Unset = UNSET
        if _typ is not UNSET:
            typ = []
            for typ_item_data in _typ:
                typ_item = VorgangDocumentTypItem.from_dict(typ_item_data)

                typ.append(typ_item)

        _id = d.pop("id", UNSET)
        id: list[VorgangDocumentIdItem] | Unset = UNSET
        if _id is not UNSET:
            id = []
            for id_item_data in _id:
                id_item = VorgangDocumentIdItem.from_dict(id_item_data)

                id.append(id_item)

        _vorgangstyp = d.pop("vorgangstyp", UNSET)
        vorgangstyp: list[VorgangDocumentVorgangstypItem] | Unset = UNSET
        if _vorgangstyp is not UNSET:
            vorgangstyp = []
            for vorgangstyp_item_data in _vorgangstyp:
                vorgangstyp_item = VorgangDocumentVorgangstypItem.from_dict(
                    vorgangstyp_item_data
                )

                vorgangstyp.append(vorgangstyp_item)

        _wahlperiode = d.pop("wahlperiode", UNSET)
        wahlperiode: list[VorgangDocumentWahlperiodeItem] | Unset = UNSET
        if _wahlperiode is not UNSET:
            wahlperiode = []
            for wahlperiode_item_data in _wahlperiode:
                wahlperiode_item = VorgangDocumentWahlperiodeItem.from_dict(
                    wahlperiode_item_data
                )

                wahlperiode.append(wahlperiode_item)

        _vorgangsnummer = d.pop("vorgangsnummer", UNSET)
        vorgangsnummer: list[VorgangDocumentVorgangsnummerItem] | Unset = UNSET
        if _vorgangsnummer is not UNSET:
            vorgangsnummer = []
            for vorgangsnummer_item_data in _vorgangsnummer:
                vorgangsnummer_item = VorgangDocumentVorgangsnummerItem.from_dict(
                    vorgangsnummer_item_data
                )

                vorgangsnummer.append(vorgangsnummer_item)

        _aktualisiert = d.pop("aktualisiert", UNSET)
        aktualisiert: list[VorgangDocumentAktualisiertItem] | Unset = UNSET
        if _aktualisiert is not UNSET:
            aktualisiert = []
            for aktualisiert_item_data in _aktualisiert:
                aktualisiert_item = VorgangDocumentAktualisiertItem.from_dict(
                    aktualisiert_item_data
                )

                aktualisiert.append(aktualisiert_item)

        datum = d.pop("datum", UNSET)

        _angelegt = d.pop("angelegt", UNSET)
        angelegt: list[VorgangDocumentAngelegtItem] | Unset = UNSET
        if _angelegt is not UNSET:
            angelegt = []
            for angelegt_item_data in _angelegt:
                angelegt_item = VorgangDocumentAngelegtItem.from_dict(
                    angelegt_item_data
                )

                angelegt.append(angelegt_item)

        _vorgangsdeskriptor = d.pop("vorgangsdeskriptor", UNSET)
        vorgangsdeskriptor: list[VorgangDocumentVorgangsdeskriptorItem] | Unset = UNSET
        if _vorgangsdeskriptor is not UNSET:
            vorgangsdeskriptor = []
            for vorgangsdeskriptor_item_data in _vorgangsdeskriptor:
                vorgangsdeskriptor_item = (
                    VorgangDocumentVorgangsdeskriptorItem.from_dict(
                        vorgangsdeskriptor_item_data
                    )
                )

                vorgangsdeskriptor.append(vorgangsdeskriptor_item)

        _nebeneintrag = d.pop("nebeneintrag", UNSET)
        nebeneintrag: list[VorgangDocumentNebeneintragItem] | Unset = UNSET
        if _nebeneintrag is not UNSET:
            nebeneintrag = []
            for nebeneintrag_item_data in _nebeneintrag:
                nebeneintrag_item = VorgangDocumentNebeneintragItem.from_dict(
                    nebeneintrag_item_data
                )

                nebeneintrag.append(nebeneintrag_item)

        _unterlagen = d.pop("unterlagen", UNSET)
        unterlagen: list[VorgangDocumentUnterlagenItem] | Unset = UNSET
        if _unterlagen is not UNSET:
            unterlagen = []
            for unterlagen_item_data in _unterlagen:
                unterlagen_item = VorgangDocumentUnterlagenItem.from_dict(
                    unterlagen_item_data
                )

                unterlagen.append(unterlagen_item)

        _pdf_url = d.pop("pdf_url", UNSET)
        pdf_url: list[VorgangDocumentPdfUrlItem] | Unset = UNSET
        if _pdf_url is not UNSET:
            pdf_url = []
            for pdf_url_item_data in _pdf_url:
                pdf_url_item = VorgangDocumentPdfUrlItem.from_dict(pdf_url_item_data)

                pdf_url.append(pdf_url_item)

        vorgang_document = cls(
            typ=typ,
            id=id,
            vorgangstyp=vorgangstyp,
            wahlperiode=wahlperiode,
            vorgangsnummer=vorgangsnummer,
            aktualisiert=aktualisiert,
            datum=datum,
            angelegt=angelegt,
            vorgangsdeskriptor=vorgangsdeskriptor,
            nebeneintrag=nebeneintrag,
            unterlagen=unterlagen,
            pdf_url=pdf_url,
        )

        vorgang_document.additional_properties = d
        return vorgang_document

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
