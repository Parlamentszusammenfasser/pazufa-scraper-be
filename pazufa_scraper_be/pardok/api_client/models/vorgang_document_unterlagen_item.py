from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.vorgang_document_unterlagen_item_aktualisiert_item import (
        VorgangDocumentUnterlagenItemAktualisiertItem,
    )
    from ..models.vorgang_document_unterlagen_item_angelegt_item import (
        VorgangDocumentUnterlagenItemAngelegtItem,
    )
    from ..models.vorgang_document_unterlagen_item_datum_item import (
        VorgangDocumentUnterlagenItemDatumItem,
    )
    from ..models.vorgang_document_unterlagen_item_dokumentart_item import (
        VorgangDocumentUnterlagenItemDokumentartItem,
    )
    from ..models.vorgang_document_unterlagen_item_dokumentnummer_item import (
        VorgangDocumentUnterlagenItemDokumentnummerItem,
    )
    from ..models.vorgang_document_unterlagen_item_drucksachentyp_item import (
        VorgangDocumentUnterlagenItemDrucksachentypItem,
    )
    from ..models.vorgang_document_unterlagen_item_dseit_item import (
        VorgangDocumentUnterlagenItemDseitItem,
    )
    from ..models.vorgang_document_unterlagen_item_erlaeuterung_item import (
        VorgangDocumentUnterlagenItemErlaeuterungItem,
    )
    from ..models.vorgang_document_unterlagen_item_fundstelle_item import (
        VorgangDocumentUnterlagenItemFundstelleItem,
    )
    from ..models.vorgang_document_unterlagen_item_heftnummer_item import (
        VorgangDocumentUnterlagenItemHeftnummerItem,
    )
    from ..models.vorgang_document_unterlagen_item_id_item import (
        VorgangDocumentUnterlagenItemIdItem,
    )
    from ..models.vorgang_document_unterlagen_item_jahrgang_item import (
        VorgangDocumentUnterlagenItemJahrgangItem,
    )
    from ..models.vorgang_document_unterlagen_item_pdf_url_item import (
        VorgangDocumentUnterlagenItemPdfUrlItem,
    )
    from ..models.vorgang_document_unterlagen_item_typ_item import (
        VorgangDocumentUnterlagenItemTypItem,
    )
    from ..models.vorgang_document_unterlagen_item_urheber_fraktion_item import (
        VorgangDocumentUnterlagenItemUrheberFraktionItem,
    )
    from ..models.vorgang_document_unterlagen_item_urheber_item import (
        VorgangDocumentUnterlagenItemUrheberItem,
    )
    from ..models.vorgang_document_unterlagen_item_urheber_koerperschaft_item import (
        VorgangDocumentUnterlagenItemUrheberKoerperschaftItem,
    )
    from ..models.vorgang_document_unterlagen_item_verkuendungsdatum_item import (
        VorgangDocumentUnterlagenItemVerkuendungsdatumItem,
    )
    from ..models.vorgang_document_unterlagen_item_wahlperiode_item import (
        VorgangDocumentUnterlagenItemWahlperiodeItem,
    )


T = TypeVar("T", bound="VorgangDocumentUnterlagenItem")


@_attrs_define
class VorgangDocumentUnterlagenItem:
    """
    Attributes:
        id (list[VorgangDocumentUnterlagenItemIdItem] | Unset):
        typ (list[VorgangDocumentUnterlagenItemTypItem] | Unset):
        dokumentart (list[VorgangDocumentUnterlagenItemDokumentartItem] | Unset):
        drucksachentyp (list[VorgangDocumentUnterlagenItemDrucksachentypItem] | Unset):
        dokumentnummer (list[VorgangDocumentUnterlagenItemDokumentnummerItem] | Unset):
        wahlperiode (list[VorgangDocumentUnterlagenItemWahlperiodeItem] | Unset):
        jahrgang (list[VorgangDocumentUnterlagenItemJahrgangItem] | Unset):
        heftnummer (list[VorgangDocumentUnterlagenItemHeftnummerItem] | Unset):
        verkuendungsdatum (list[VorgangDocumentUnterlagenItemVerkuendungsdatumItem] | Unset):
        urheber_fraktion (list[VorgangDocumentUnterlagenItemUrheberFraktionItem] | Unset):
        urheber_koerperschaft (list[VorgangDocumentUnterlagenItemUrheberKoerperschaftItem] | Unset):
        fundstelle (list[VorgangDocumentUnterlagenItemFundstelleItem] | Unset):
        datum (list[VorgangDocumentUnterlagenItemDatumItem] | Unset): Eingebettetes Dokumentdatum (Rohform DDAT): Array
            von {main: DD.MM.YYYY}. Nicht zu verwechseln mit dem skalaren datum auf Vorgang-/Drucksache-Ebene.
        aktualisiert (list[VorgangDocumentUnterlagenItemAktualisiertItem] | Unset):
        angelegt (list[VorgangDocumentUnterlagenItemAngelegtItem] | Unset):
        pdf_url (list[VorgangDocumentUnterlagenItemPdfUrlItem] | Unset):
        urheber (list[VorgangDocumentUnterlagenItemUrheberItem] | Unset):
        dseit (list[VorgangDocumentUnterlagenItemDseitItem] | Unset):
        erlaeuterung (list[VorgangDocumentUnterlagenItemErlaeuterungItem] | Unset): Erläuterung zum Dokument (Quelle:
            BEM.main). Fehlt, wenn keine Erläuterung vorhanden ist.
    """

    id: list[VorgangDocumentUnterlagenItemIdItem] | Unset = UNSET
    typ: list[VorgangDocumentUnterlagenItemTypItem] | Unset = UNSET
    dokumentart: list[VorgangDocumentUnterlagenItemDokumentartItem] | Unset = UNSET
    drucksachentyp: list[VorgangDocumentUnterlagenItemDrucksachentypItem] | Unset = (
        UNSET
    )
    dokumentnummer: list[VorgangDocumentUnterlagenItemDokumentnummerItem] | Unset = (
        UNSET
    )
    wahlperiode: list[VorgangDocumentUnterlagenItemWahlperiodeItem] | Unset = UNSET
    jahrgang: list[VorgangDocumentUnterlagenItemJahrgangItem] | Unset = UNSET
    heftnummer: list[VorgangDocumentUnterlagenItemHeftnummerItem] | Unset = UNSET
    verkuendungsdatum: (
        list[VorgangDocumentUnterlagenItemVerkuendungsdatumItem] | Unset
    ) = UNSET
    urheber_fraktion: list[VorgangDocumentUnterlagenItemUrheberFraktionItem] | Unset = (
        UNSET
    )
    urheber_koerperschaft: (
        list[VorgangDocumentUnterlagenItemUrheberKoerperschaftItem] | Unset
    ) = UNSET
    fundstelle: list[VorgangDocumentUnterlagenItemFundstelleItem] | Unset = UNSET
    datum: list[VorgangDocumentUnterlagenItemDatumItem] | Unset = UNSET
    aktualisiert: list[VorgangDocumentUnterlagenItemAktualisiertItem] | Unset = UNSET
    angelegt: list[VorgangDocumentUnterlagenItemAngelegtItem] | Unset = UNSET
    pdf_url: list[VorgangDocumentUnterlagenItemPdfUrlItem] | Unset = UNSET
    urheber: list[VorgangDocumentUnterlagenItemUrheberItem] | Unset = UNSET
    dseit: list[VorgangDocumentUnterlagenItemDseitItem] | Unset = UNSET
    erlaeuterung: list[VorgangDocumentUnterlagenItemErlaeuterungItem] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.id, Unset):
            id = []
            for id_item_data in self.id:
                id_item = id_item_data.to_dict()
                id.append(id_item)

        typ: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.typ, Unset):
            typ = []
            for typ_item_data in self.typ:
                typ_item = typ_item_data.to_dict()
                typ.append(typ_item)

        dokumentart: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.dokumentart, Unset):
            dokumentart = []
            for dokumentart_item_data in self.dokumentart:
                dokumentart_item = dokumentart_item_data.to_dict()
                dokumentart.append(dokumentart_item)

        drucksachentyp: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.drucksachentyp, Unset):
            drucksachentyp = []
            for drucksachentyp_item_data in self.drucksachentyp:
                drucksachentyp_item = drucksachentyp_item_data.to_dict()
                drucksachentyp.append(drucksachentyp_item)

        dokumentnummer: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.dokumentnummer, Unset):
            dokumentnummer = []
            for dokumentnummer_item_data in self.dokumentnummer:
                dokumentnummer_item = dokumentnummer_item_data.to_dict()
                dokumentnummer.append(dokumentnummer_item)

        wahlperiode: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.wahlperiode, Unset):
            wahlperiode = []
            for wahlperiode_item_data in self.wahlperiode:
                wahlperiode_item = wahlperiode_item_data.to_dict()
                wahlperiode.append(wahlperiode_item)

        jahrgang: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.jahrgang, Unset):
            jahrgang = []
            for jahrgang_item_data in self.jahrgang:
                jahrgang_item = jahrgang_item_data.to_dict()
                jahrgang.append(jahrgang_item)

        heftnummer: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.heftnummer, Unset):
            heftnummer = []
            for heftnummer_item_data in self.heftnummer:
                heftnummer_item = heftnummer_item_data.to_dict()
                heftnummer.append(heftnummer_item)

        verkuendungsdatum: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.verkuendungsdatum, Unset):
            verkuendungsdatum = []
            for verkuendungsdatum_item_data in self.verkuendungsdatum:
                verkuendungsdatum_item = verkuendungsdatum_item_data.to_dict()
                verkuendungsdatum.append(verkuendungsdatum_item)

        urheber_fraktion: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.urheber_fraktion, Unset):
            urheber_fraktion = []
            for urheber_fraktion_item_data in self.urheber_fraktion:
                urheber_fraktion_item = urheber_fraktion_item_data.to_dict()
                urheber_fraktion.append(urheber_fraktion_item)

        urheber_koerperschaft: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.urheber_koerperschaft, Unset):
            urheber_koerperschaft = []
            for urheber_koerperschaft_item_data in self.urheber_koerperschaft:
                urheber_koerperschaft_item = urheber_koerperschaft_item_data.to_dict()
                urheber_koerperschaft.append(urheber_koerperschaft_item)

        fundstelle: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.fundstelle, Unset):
            fundstelle = []
            for fundstelle_item_data in self.fundstelle:
                fundstelle_item = fundstelle_item_data.to_dict()
                fundstelle.append(fundstelle_item)

        datum: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.datum, Unset):
            datum = []
            for datum_item_data in self.datum:
                datum_item = datum_item_data.to_dict()
                datum.append(datum_item)

        aktualisiert: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.aktualisiert, Unset):
            aktualisiert = []
            for aktualisiert_item_data in self.aktualisiert:
                aktualisiert_item = aktualisiert_item_data.to_dict()
                aktualisiert.append(aktualisiert_item)

        angelegt: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.angelegt, Unset):
            angelegt = []
            for angelegt_item_data in self.angelegt:
                angelegt_item = angelegt_item_data.to_dict()
                angelegt.append(angelegt_item)

        pdf_url: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.pdf_url, Unset):
            pdf_url = []
            for pdf_url_item_data in self.pdf_url:
                pdf_url_item = pdf_url_item_data.to_dict()
                pdf_url.append(pdf_url_item)

        urheber: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.urheber, Unset):
            urheber = []
            for urheber_item_data in self.urheber:
                urheber_item = urheber_item_data.to_dict()
                urheber.append(urheber_item)

        dseit: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.dseit, Unset):
            dseit = []
            for dseit_item_data in self.dseit:
                dseit_item = dseit_item_data.to_dict()
                dseit.append(dseit_item)

        erlaeuterung: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.erlaeuterung, Unset):
            erlaeuterung = []
            for erlaeuterung_item_data in self.erlaeuterung:
                erlaeuterung_item = erlaeuterung_item_data.to_dict()
                erlaeuterung.append(erlaeuterung_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if id is not UNSET:
            field_dict["id"] = id
        if typ is not UNSET:
            field_dict["typ"] = typ
        if dokumentart is not UNSET:
            field_dict["dokumentart"] = dokumentart
        if drucksachentyp is not UNSET:
            field_dict["drucksachentyp"] = drucksachentyp
        if dokumentnummer is not UNSET:
            field_dict["dokumentnummer"] = dokumentnummer
        if wahlperiode is not UNSET:
            field_dict["wahlperiode"] = wahlperiode
        if jahrgang is not UNSET:
            field_dict["jahrgang"] = jahrgang
        if heftnummer is not UNSET:
            field_dict["heftnummer"] = heftnummer
        if verkuendungsdatum is not UNSET:
            field_dict["verkuendungsdatum"] = verkuendungsdatum
        if urheber_fraktion is not UNSET:
            field_dict["urheber_fraktion"] = urheber_fraktion
        if urheber_koerperschaft is not UNSET:
            field_dict["urheber_koerperschaft"] = urheber_koerperschaft
        if fundstelle is not UNSET:
            field_dict["fundstelle"] = fundstelle
        if datum is not UNSET:
            field_dict["datum"] = datum
        if aktualisiert is not UNSET:
            field_dict["aktualisiert"] = aktualisiert
        if angelegt is not UNSET:
            field_dict["angelegt"] = angelegt
        if pdf_url is not UNSET:
            field_dict["pdf_url"] = pdf_url
        if urheber is not UNSET:
            field_dict["urheber"] = urheber
        if dseit is not UNSET:
            field_dict["dseit"] = dseit
        if erlaeuterung is not UNSET:
            field_dict["erlaeuterung"] = erlaeuterung

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.vorgang_document_unterlagen_item_aktualisiert_item import (
            VorgangDocumentUnterlagenItemAktualisiertItem,
        )
        from ..models.vorgang_document_unterlagen_item_angelegt_item import (
            VorgangDocumentUnterlagenItemAngelegtItem,
        )
        from ..models.vorgang_document_unterlagen_item_datum_item import (
            VorgangDocumentUnterlagenItemDatumItem,
        )
        from ..models.vorgang_document_unterlagen_item_dokumentart_item import (
            VorgangDocumentUnterlagenItemDokumentartItem,
        )
        from ..models.vorgang_document_unterlagen_item_dokumentnummer_item import (
            VorgangDocumentUnterlagenItemDokumentnummerItem,
        )
        from ..models.vorgang_document_unterlagen_item_drucksachentyp_item import (
            VorgangDocumentUnterlagenItemDrucksachentypItem,
        )
        from ..models.vorgang_document_unterlagen_item_dseit_item import (
            VorgangDocumentUnterlagenItemDseitItem,
        )
        from ..models.vorgang_document_unterlagen_item_erlaeuterung_item import (
            VorgangDocumentUnterlagenItemErlaeuterungItem,
        )
        from ..models.vorgang_document_unterlagen_item_fundstelle_item import (
            VorgangDocumentUnterlagenItemFundstelleItem,
        )
        from ..models.vorgang_document_unterlagen_item_heftnummer_item import (
            VorgangDocumentUnterlagenItemHeftnummerItem,
        )
        from ..models.vorgang_document_unterlagen_item_id_item import (
            VorgangDocumentUnterlagenItemIdItem,
        )
        from ..models.vorgang_document_unterlagen_item_jahrgang_item import (
            VorgangDocumentUnterlagenItemJahrgangItem,
        )
        from ..models.vorgang_document_unterlagen_item_pdf_url_item import (
            VorgangDocumentUnterlagenItemPdfUrlItem,
        )
        from ..models.vorgang_document_unterlagen_item_typ_item import (
            VorgangDocumentUnterlagenItemTypItem,
        )
        from ..models.vorgang_document_unterlagen_item_urheber_fraktion_item import (
            VorgangDocumentUnterlagenItemUrheberFraktionItem,
        )
        from ..models.vorgang_document_unterlagen_item_urheber_item import (
            VorgangDocumentUnterlagenItemUrheberItem,
        )
        from ..models.vorgang_document_unterlagen_item_urheber_koerperschaft_item import (
            VorgangDocumentUnterlagenItemUrheberKoerperschaftItem,
        )
        from ..models.vorgang_document_unterlagen_item_verkuendungsdatum_item import (
            VorgangDocumentUnterlagenItemVerkuendungsdatumItem,
        )
        from ..models.vorgang_document_unterlagen_item_wahlperiode_item import (
            VorgangDocumentUnterlagenItemWahlperiodeItem,
        )

        d = dict(src_dict)
        _id = d.pop("id", UNSET)
        id: list[VorgangDocumentUnterlagenItemIdItem] | Unset = UNSET
        if _id is not UNSET:
            id = []
            for id_item_data in _id:
                id_item = VorgangDocumentUnterlagenItemIdItem.from_dict(id_item_data)

                id.append(id_item)

        _typ = d.pop("typ", UNSET)
        typ: list[VorgangDocumentUnterlagenItemTypItem] | Unset = UNSET
        if _typ is not UNSET:
            typ = []
            for typ_item_data in _typ:
                typ_item = VorgangDocumentUnterlagenItemTypItem.from_dict(typ_item_data)

                typ.append(typ_item)

        _dokumentart = d.pop("dokumentart", UNSET)
        dokumentart: list[VorgangDocumentUnterlagenItemDokumentartItem] | Unset = UNSET
        if _dokumentart is not UNSET:
            dokumentart = []
            for dokumentart_item_data in _dokumentart:
                dokumentart_item = (
                    VorgangDocumentUnterlagenItemDokumentartItem.from_dict(
                        dokumentart_item_data
                    )
                )

                dokumentart.append(dokumentart_item)

        _drucksachentyp = d.pop("drucksachentyp", UNSET)
        drucksachentyp: (
            list[VorgangDocumentUnterlagenItemDrucksachentypItem] | Unset
        ) = UNSET
        if _drucksachentyp is not UNSET:
            drucksachentyp = []
            for drucksachentyp_item_data in _drucksachentyp:
                drucksachentyp_item = (
                    VorgangDocumentUnterlagenItemDrucksachentypItem.from_dict(
                        drucksachentyp_item_data
                    )
                )

                drucksachentyp.append(drucksachentyp_item)

        _dokumentnummer = d.pop("dokumentnummer", UNSET)
        dokumentnummer: (
            list[VorgangDocumentUnterlagenItemDokumentnummerItem] | Unset
        ) = UNSET
        if _dokumentnummer is not UNSET:
            dokumentnummer = []
            for dokumentnummer_item_data in _dokumentnummer:
                dokumentnummer_item = (
                    VorgangDocumentUnterlagenItemDokumentnummerItem.from_dict(
                        dokumentnummer_item_data
                    )
                )

                dokumentnummer.append(dokumentnummer_item)

        _wahlperiode = d.pop("wahlperiode", UNSET)
        wahlperiode: list[VorgangDocumentUnterlagenItemWahlperiodeItem] | Unset = UNSET
        if _wahlperiode is not UNSET:
            wahlperiode = []
            for wahlperiode_item_data in _wahlperiode:
                wahlperiode_item = (
                    VorgangDocumentUnterlagenItemWahlperiodeItem.from_dict(
                        wahlperiode_item_data
                    )
                )

                wahlperiode.append(wahlperiode_item)

        _jahrgang = d.pop("jahrgang", UNSET)
        jahrgang: list[VorgangDocumentUnterlagenItemJahrgangItem] | Unset = UNSET
        if _jahrgang is not UNSET:
            jahrgang = []
            for jahrgang_item_data in _jahrgang:
                jahrgang_item = VorgangDocumentUnterlagenItemJahrgangItem.from_dict(
                    jahrgang_item_data
                )

                jahrgang.append(jahrgang_item)

        _heftnummer = d.pop("heftnummer", UNSET)
        heftnummer: list[VorgangDocumentUnterlagenItemHeftnummerItem] | Unset = UNSET
        if _heftnummer is not UNSET:
            heftnummer = []
            for heftnummer_item_data in _heftnummer:
                heftnummer_item = VorgangDocumentUnterlagenItemHeftnummerItem.from_dict(
                    heftnummer_item_data
                )

                heftnummer.append(heftnummer_item)

        _verkuendungsdatum = d.pop("verkuendungsdatum", UNSET)
        verkuendungsdatum: (
            list[VorgangDocumentUnterlagenItemVerkuendungsdatumItem] | Unset
        ) = UNSET
        if _verkuendungsdatum is not UNSET:
            verkuendungsdatum = []
            for verkuendungsdatum_item_data in _verkuendungsdatum:
                verkuendungsdatum_item = (
                    VorgangDocumentUnterlagenItemVerkuendungsdatumItem.from_dict(
                        verkuendungsdatum_item_data
                    )
                )

                verkuendungsdatum.append(verkuendungsdatum_item)

        _urheber_fraktion = d.pop("urheber_fraktion", UNSET)
        urheber_fraktion: (
            list[VorgangDocumentUnterlagenItemUrheberFraktionItem] | Unset
        ) = UNSET
        if _urheber_fraktion is not UNSET:
            urheber_fraktion = []
            for urheber_fraktion_item_data in _urheber_fraktion:
                urheber_fraktion_item = (
                    VorgangDocumentUnterlagenItemUrheberFraktionItem.from_dict(
                        urheber_fraktion_item_data
                    )
                )

                urheber_fraktion.append(urheber_fraktion_item)

        _urheber_koerperschaft = d.pop("urheber_koerperschaft", UNSET)
        urheber_koerperschaft: (
            list[VorgangDocumentUnterlagenItemUrheberKoerperschaftItem] | Unset
        ) = UNSET
        if _urheber_koerperschaft is not UNSET:
            urheber_koerperschaft = []
            for urheber_koerperschaft_item_data in _urheber_koerperschaft:
                urheber_koerperschaft_item = (
                    VorgangDocumentUnterlagenItemUrheberKoerperschaftItem.from_dict(
                        urheber_koerperschaft_item_data
                    )
                )

                urheber_koerperschaft.append(urheber_koerperschaft_item)

        _fundstelle = d.pop("fundstelle", UNSET)
        fundstelle: list[VorgangDocumentUnterlagenItemFundstelleItem] | Unset = UNSET
        if _fundstelle is not UNSET:
            fundstelle = []
            for fundstelle_item_data in _fundstelle:
                fundstelle_item = VorgangDocumentUnterlagenItemFundstelleItem.from_dict(
                    fundstelle_item_data
                )

                fundstelle.append(fundstelle_item)

        _datum = d.pop("datum", UNSET)
        datum: list[VorgangDocumentUnterlagenItemDatumItem] | Unset = UNSET
        if _datum is not UNSET:
            datum = []
            for datum_item_data in _datum:
                datum_item = VorgangDocumentUnterlagenItemDatumItem.from_dict(
                    datum_item_data
                )

                datum.append(datum_item)

        _aktualisiert = d.pop("aktualisiert", UNSET)
        aktualisiert: list[VorgangDocumentUnterlagenItemAktualisiertItem] | Unset = (
            UNSET
        )
        if _aktualisiert is not UNSET:
            aktualisiert = []
            for aktualisiert_item_data in _aktualisiert:
                aktualisiert_item = (
                    VorgangDocumentUnterlagenItemAktualisiertItem.from_dict(
                        aktualisiert_item_data
                    )
                )

                aktualisiert.append(aktualisiert_item)

        _angelegt = d.pop("angelegt", UNSET)
        angelegt: list[VorgangDocumentUnterlagenItemAngelegtItem] | Unset = UNSET
        if _angelegt is not UNSET:
            angelegt = []
            for angelegt_item_data in _angelegt:
                angelegt_item = VorgangDocumentUnterlagenItemAngelegtItem.from_dict(
                    angelegt_item_data
                )

                angelegt.append(angelegt_item)

        _pdf_url = d.pop("pdf_url", UNSET)
        pdf_url: list[VorgangDocumentUnterlagenItemPdfUrlItem] | Unset = UNSET
        if _pdf_url is not UNSET:
            pdf_url = []
            for pdf_url_item_data in _pdf_url:
                pdf_url_item = VorgangDocumentUnterlagenItemPdfUrlItem.from_dict(
                    pdf_url_item_data
                )

                pdf_url.append(pdf_url_item)

        _urheber = d.pop("urheber", UNSET)
        urheber: list[VorgangDocumentUnterlagenItemUrheberItem] | Unset = UNSET
        if _urheber is not UNSET:
            urheber = []
            for urheber_item_data in _urheber:
                urheber_item = VorgangDocumentUnterlagenItemUrheberItem.from_dict(
                    urheber_item_data
                )

                urheber.append(urheber_item)

        _dseit = d.pop("dseit", UNSET)
        dseit: list[VorgangDocumentUnterlagenItemDseitItem] | Unset = UNSET
        if _dseit is not UNSET:
            dseit = []
            for dseit_item_data in _dseit:
                dseit_item = VorgangDocumentUnterlagenItemDseitItem.from_dict(
                    dseit_item_data
                )

                dseit.append(dseit_item)

        _erlaeuterung = d.pop("erlaeuterung", UNSET)
        erlaeuterung: list[VorgangDocumentUnterlagenItemErlaeuterungItem] | Unset = (
            UNSET
        )
        if _erlaeuterung is not UNSET:
            erlaeuterung = []
            for erlaeuterung_item_data in _erlaeuterung:
                erlaeuterung_item = (
                    VorgangDocumentUnterlagenItemErlaeuterungItem.from_dict(
                        erlaeuterung_item_data
                    )
                )

                erlaeuterung.append(erlaeuterung_item)

        vorgang_document_unterlagen_item = cls(
            id=id,
            typ=typ,
            dokumentart=dokumentart,
            drucksachentyp=drucksachentyp,
            dokumentnummer=dokumentnummer,
            wahlperiode=wahlperiode,
            jahrgang=jahrgang,
            heftnummer=heftnummer,
            verkuendungsdatum=verkuendungsdatum,
            urheber_fraktion=urheber_fraktion,
            urheber_koerperschaft=urheber_koerperschaft,
            fundstelle=fundstelle,
            datum=datum,
            aktualisiert=aktualisiert,
            angelegt=angelegt,
            pdf_url=pdf_url,
            urheber=urheber,
            dseit=dseit,
            erlaeuterung=erlaeuterung,
        )

        vorgang_document_unterlagen_item.additional_properties = d
        return vorgang_document_unterlagen_item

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
