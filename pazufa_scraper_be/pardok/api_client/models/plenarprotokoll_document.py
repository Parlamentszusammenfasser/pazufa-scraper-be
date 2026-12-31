from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.plenarprotokoll_document_aktualisiert_item import (
        PlenarprotokollDocumentAktualisiertItem,
    )
    from ..models.plenarprotokoll_document_angelegt_item import (
        PlenarprotokollDocumentAngelegtItem,
    )
    from ..models.plenarprotokoll_document_dokumentart_item import (
        PlenarprotokollDocumentDokumentartItem,
    )
    from ..models.plenarprotokoll_document_dokumentnummer_item import (
        PlenarprotokollDocumentDokumentnummerItem,
    )
    from ..models.plenarprotokoll_document_drucksachentyp_item import (
        PlenarprotokollDocumentDrucksachentypItem,
    )
    from ..models.plenarprotokoll_document_dseit_item import (
        PlenarprotokollDocumentDseitItem,
    )
    from ..models.plenarprotokoll_document_erlaeuterung_item import (
        PlenarprotokollDocumentErlaeuterungItem,
    )
    from ..models.plenarprotokoll_document_fundstelle_item import (
        PlenarprotokollDocumentFundstelleItem,
    )
    from ..models.plenarprotokoll_document_id_item import PlenarprotokollDocumentIdItem
    from ..models.plenarprotokoll_document_jahrgang_item import (
        PlenarprotokollDocumentJahrgangItem,
    )
    from ..models.plenarprotokoll_document_pdf_url_item import (
        PlenarprotokollDocumentPdfUrlItem,
    )
    from ..models.plenarprotokoll_document_titel_item import (
        PlenarprotokollDocumentTitelItem,
    )
    from ..models.plenarprotokoll_document_typ_item import (
        PlenarprotokollDocumentTypItem,
    )
    from ..models.plenarprotokoll_document_urheber_fraktion_item import (
        PlenarprotokollDocumentUrheberFraktionItem,
    )
    from ..models.plenarprotokoll_document_urheber_item import (
        PlenarprotokollDocumentUrheberItem,
    )
    from ..models.plenarprotokoll_document_urheber_koerperschaft_item import (
        PlenarprotokollDocumentUrheberKoerperschaftItem,
    )
    from ..models.plenarprotokoll_document_verkuendungsdatum_item import (
        PlenarprotokollDocumentVerkuendungsdatumItem,
    )
    from ..models.plenarprotokoll_document_vorgangsbezug_item import (
        PlenarprotokollDocumentVorgangsbezugItem,
    )
    from ..models.plenarprotokoll_document_wahlperiode_item import (
        PlenarprotokollDocumentWahlperiodeItem,
    )


T = TypeVar("T", bound="PlenarprotokollDocument")


@_attrs_define
class PlenarprotokollDocument:
    """
    Attributes:
        typ (list[PlenarprotokollDocumentTypItem] | Unset):
        dokumentart (list[PlenarprotokollDocumentDokumentartItem] | Unset):
        dokumentnummer (list[PlenarprotokollDocumentDokumentnummerItem] | Unset):
        drucksachentyp (list[PlenarprotokollDocumentDrucksachentypItem] | Unset):
        id (list[PlenarprotokollDocumentIdItem] | Unset):
        titel (list[PlenarprotokollDocumentTitelItem] | Unset):
        urheber_koerperschaft (list[PlenarprotokollDocumentUrheberKoerperschaftItem] | Unset):
        urheber (list[PlenarprotokollDocumentUrheberItem] | Unset):
        dseit (list[PlenarprotokollDocumentDseitItem] | Unset):
        wahlperiode (list[PlenarprotokollDocumentWahlperiodeItem] | Unset):
        jahrgang (list[PlenarprotokollDocumentJahrgangItem] | Unset):
        verkuendungsdatum (list[PlenarprotokollDocumentVerkuendungsdatumItem] | Unset):
        urheber_fraktion (list[PlenarprotokollDocumentUrheberFraktionItem] | Unset):
        fundstelle (list[PlenarprotokollDocumentFundstelleItem] | Unset):
        datum (str | Unset): Dokumentdatum als YYYY.MM.DD; leerer String, wenn kein Datum vorhanden.
        aktualisiert (list[PlenarprotokollDocumentAktualisiertItem] | Unset):
        angelegt (list[PlenarprotokollDocumentAngelegtItem] | Unset):
        vorgangsbezug (list[PlenarprotokollDocumentVorgangsbezugItem] | Unset):
        pdf_url (list[PlenarprotokollDocumentPdfUrlItem] | Unset):
        erlaeuterung (list[PlenarprotokollDocumentErlaeuterungItem] | Unset): Erläuterung zum Dokument (Quelle:
            BEM.main). Fehlt, wenn keine Erläuterung vorhanden ist.
    """

    typ: list[PlenarprotokollDocumentTypItem] | Unset = UNSET
    dokumentart: list[PlenarprotokollDocumentDokumentartItem] | Unset = UNSET
    dokumentnummer: list[PlenarprotokollDocumentDokumentnummerItem] | Unset = UNSET
    drucksachentyp: list[PlenarprotokollDocumentDrucksachentypItem] | Unset = UNSET
    id: list[PlenarprotokollDocumentIdItem] | Unset = UNSET
    titel: list[PlenarprotokollDocumentTitelItem] | Unset = UNSET
    urheber_koerperschaft: (
        list[PlenarprotokollDocumentUrheberKoerperschaftItem] | Unset
    ) = UNSET
    urheber: list[PlenarprotokollDocumentUrheberItem] | Unset = UNSET
    dseit: list[PlenarprotokollDocumentDseitItem] | Unset = UNSET
    wahlperiode: list[PlenarprotokollDocumentWahlperiodeItem] | Unset = UNSET
    jahrgang: list[PlenarprotokollDocumentJahrgangItem] | Unset = UNSET
    verkuendungsdatum: list[PlenarprotokollDocumentVerkuendungsdatumItem] | Unset = (
        UNSET
    )
    urheber_fraktion: list[PlenarprotokollDocumentUrheberFraktionItem] | Unset = UNSET
    fundstelle: list[PlenarprotokollDocumentFundstelleItem] | Unset = UNSET
    datum: str | Unset = UNSET
    aktualisiert: list[PlenarprotokollDocumentAktualisiertItem] | Unset = UNSET
    angelegt: list[PlenarprotokollDocumentAngelegtItem] | Unset = UNSET
    vorgangsbezug: list[PlenarprotokollDocumentVorgangsbezugItem] | Unset = UNSET
    pdf_url: list[PlenarprotokollDocumentPdfUrlItem] | Unset = UNSET
    erlaeuterung: list[PlenarprotokollDocumentErlaeuterungItem] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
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

        dokumentnummer: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.dokumentnummer, Unset):
            dokumentnummer = []
            for dokumentnummer_item_data in self.dokumentnummer:
                dokumentnummer_item = dokumentnummer_item_data.to_dict()
                dokumentnummer.append(dokumentnummer_item)

        drucksachentyp: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.drucksachentyp, Unset):
            drucksachentyp = []
            for drucksachentyp_item_data in self.drucksachentyp:
                drucksachentyp_item = drucksachentyp_item_data.to_dict()
                drucksachentyp.append(drucksachentyp_item)

        id: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.id, Unset):
            id = []
            for id_item_data in self.id:
                id_item = id_item_data.to_dict()
                id.append(id_item)

        titel: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.titel, Unset):
            titel = []
            for titel_item_data in self.titel:
                titel_item = titel_item_data.to_dict()
                titel.append(titel_item)

        urheber_koerperschaft: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.urheber_koerperschaft, Unset):
            urheber_koerperschaft = []
            for urheber_koerperschaft_item_data in self.urheber_koerperschaft:
                urheber_koerperschaft_item = urheber_koerperschaft_item_data.to_dict()
                urheber_koerperschaft.append(urheber_koerperschaft_item)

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

        fundstelle: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.fundstelle, Unset):
            fundstelle = []
            for fundstelle_item_data in self.fundstelle:
                fundstelle_item = fundstelle_item_data.to_dict()
                fundstelle.append(fundstelle_item)

        datum = self.datum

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

        vorgangsbezug: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.vorgangsbezug, Unset):
            vorgangsbezug = []
            for vorgangsbezug_item_data in self.vorgangsbezug:
                vorgangsbezug_item = vorgangsbezug_item_data.to_dict()
                vorgangsbezug.append(vorgangsbezug_item)

        pdf_url: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.pdf_url, Unset):
            pdf_url = []
            for pdf_url_item_data in self.pdf_url:
                pdf_url_item = pdf_url_item_data.to_dict()
                pdf_url.append(pdf_url_item)

        erlaeuterung: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.erlaeuterung, Unset):
            erlaeuterung = []
            for erlaeuterung_item_data in self.erlaeuterung:
                erlaeuterung_item = erlaeuterung_item_data.to_dict()
                erlaeuterung.append(erlaeuterung_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if typ is not UNSET:
            field_dict["typ"] = typ
        if dokumentart is not UNSET:
            field_dict["dokumentart"] = dokumentart
        if dokumentnummer is not UNSET:
            field_dict["dokumentnummer"] = dokumentnummer
        if drucksachentyp is not UNSET:
            field_dict["drucksachentyp"] = drucksachentyp
        if id is not UNSET:
            field_dict["id"] = id
        if titel is not UNSET:
            field_dict["titel"] = titel
        if urheber_koerperschaft is not UNSET:
            field_dict["urheber_koerperschaft"] = urheber_koerperschaft
        if urheber is not UNSET:
            field_dict["urheber"] = urheber
        if dseit is not UNSET:
            field_dict["dseit"] = dseit
        if wahlperiode is not UNSET:
            field_dict["wahlperiode"] = wahlperiode
        if jahrgang is not UNSET:
            field_dict["jahrgang"] = jahrgang
        if verkuendungsdatum is not UNSET:
            field_dict["verkuendungsdatum"] = verkuendungsdatum
        if urheber_fraktion is not UNSET:
            field_dict["urheber_fraktion"] = urheber_fraktion
        if fundstelle is not UNSET:
            field_dict["fundstelle"] = fundstelle
        if datum is not UNSET:
            field_dict["datum"] = datum
        if aktualisiert is not UNSET:
            field_dict["aktualisiert"] = aktualisiert
        if angelegt is not UNSET:
            field_dict["angelegt"] = angelegt
        if vorgangsbezug is not UNSET:
            field_dict["vorgangsbezug"] = vorgangsbezug
        if pdf_url is not UNSET:
            field_dict["pdf_url"] = pdf_url
        if erlaeuterung is not UNSET:
            field_dict["erlaeuterung"] = erlaeuterung

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.plenarprotokoll_document_aktualisiert_item import (
            PlenarprotokollDocumentAktualisiertItem,
        )
        from ..models.plenarprotokoll_document_angelegt_item import (
            PlenarprotokollDocumentAngelegtItem,
        )
        from ..models.plenarprotokoll_document_dokumentart_item import (
            PlenarprotokollDocumentDokumentartItem,
        )
        from ..models.plenarprotokoll_document_dokumentnummer_item import (
            PlenarprotokollDocumentDokumentnummerItem,
        )
        from ..models.plenarprotokoll_document_drucksachentyp_item import (
            PlenarprotokollDocumentDrucksachentypItem,
        )
        from ..models.plenarprotokoll_document_dseit_item import (
            PlenarprotokollDocumentDseitItem,
        )
        from ..models.plenarprotokoll_document_erlaeuterung_item import (
            PlenarprotokollDocumentErlaeuterungItem,
        )
        from ..models.plenarprotokoll_document_fundstelle_item import (
            PlenarprotokollDocumentFundstelleItem,
        )
        from ..models.plenarprotokoll_document_id_item import (
            PlenarprotokollDocumentIdItem,
        )
        from ..models.plenarprotokoll_document_jahrgang_item import (
            PlenarprotokollDocumentJahrgangItem,
        )
        from ..models.plenarprotokoll_document_pdf_url_item import (
            PlenarprotokollDocumentPdfUrlItem,
        )
        from ..models.plenarprotokoll_document_titel_item import (
            PlenarprotokollDocumentTitelItem,
        )
        from ..models.plenarprotokoll_document_typ_item import (
            PlenarprotokollDocumentTypItem,
        )
        from ..models.plenarprotokoll_document_urheber_fraktion_item import (
            PlenarprotokollDocumentUrheberFraktionItem,
        )
        from ..models.plenarprotokoll_document_urheber_item import (
            PlenarprotokollDocumentUrheberItem,
        )
        from ..models.plenarprotokoll_document_urheber_koerperschaft_item import (
            PlenarprotokollDocumentUrheberKoerperschaftItem,
        )
        from ..models.plenarprotokoll_document_verkuendungsdatum_item import (
            PlenarprotokollDocumentVerkuendungsdatumItem,
        )
        from ..models.plenarprotokoll_document_vorgangsbezug_item import (
            PlenarprotokollDocumentVorgangsbezugItem,
        )
        from ..models.plenarprotokoll_document_wahlperiode_item import (
            PlenarprotokollDocumentWahlperiodeItem,
        )

        d = dict(src_dict)
        _typ = d.pop("typ", UNSET)
        typ: list[PlenarprotokollDocumentTypItem] | Unset = UNSET
        if _typ is not UNSET:
            typ = []
            for typ_item_data in _typ:
                typ_item = PlenarprotokollDocumentTypItem.from_dict(typ_item_data)

                typ.append(typ_item)

        _dokumentart = d.pop("dokumentart", UNSET)
        dokumentart: list[PlenarprotokollDocumentDokumentartItem] | Unset = UNSET
        if _dokumentart is not UNSET:
            dokumentart = []
            for dokumentart_item_data in _dokumentart:
                dokumentart_item = PlenarprotokollDocumentDokumentartItem.from_dict(
                    dokumentart_item_data
                )

                dokumentart.append(dokumentart_item)

        _dokumentnummer = d.pop("dokumentnummer", UNSET)
        dokumentnummer: list[PlenarprotokollDocumentDokumentnummerItem] | Unset = UNSET
        if _dokumentnummer is not UNSET:
            dokumentnummer = []
            for dokumentnummer_item_data in _dokumentnummer:
                dokumentnummer_item = (
                    PlenarprotokollDocumentDokumentnummerItem.from_dict(
                        dokumentnummer_item_data
                    )
                )

                dokumentnummer.append(dokumentnummer_item)

        _drucksachentyp = d.pop("drucksachentyp", UNSET)
        drucksachentyp: list[PlenarprotokollDocumentDrucksachentypItem] | Unset = UNSET
        if _drucksachentyp is not UNSET:
            drucksachentyp = []
            for drucksachentyp_item_data in _drucksachentyp:
                drucksachentyp_item = (
                    PlenarprotokollDocumentDrucksachentypItem.from_dict(
                        drucksachentyp_item_data
                    )
                )

                drucksachentyp.append(drucksachentyp_item)

        _id = d.pop("id", UNSET)
        id: list[PlenarprotokollDocumentIdItem] | Unset = UNSET
        if _id is not UNSET:
            id = []
            for id_item_data in _id:
                id_item = PlenarprotokollDocumentIdItem.from_dict(id_item_data)

                id.append(id_item)

        _titel = d.pop("titel", UNSET)
        titel: list[PlenarprotokollDocumentTitelItem] | Unset = UNSET
        if _titel is not UNSET:
            titel = []
            for titel_item_data in _titel:
                titel_item = PlenarprotokollDocumentTitelItem.from_dict(titel_item_data)

                titel.append(titel_item)

        _urheber_koerperschaft = d.pop("urheber_koerperschaft", UNSET)
        urheber_koerperschaft: (
            list[PlenarprotokollDocumentUrheberKoerperschaftItem] | Unset
        ) = UNSET
        if _urheber_koerperschaft is not UNSET:
            urheber_koerperschaft = []
            for urheber_koerperschaft_item_data in _urheber_koerperschaft:
                urheber_koerperschaft_item = (
                    PlenarprotokollDocumentUrheberKoerperschaftItem.from_dict(
                        urheber_koerperschaft_item_data
                    )
                )

                urheber_koerperschaft.append(urheber_koerperschaft_item)

        _urheber = d.pop("urheber", UNSET)
        urheber: list[PlenarprotokollDocumentUrheberItem] | Unset = UNSET
        if _urheber is not UNSET:
            urheber = []
            for urheber_item_data in _urheber:
                urheber_item = PlenarprotokollDocumentUrheberItem.from_dict(
                    urheber_item_data
                )

                urheber.append(urheber_item)

        _dseit = d.pop("dseit", UNSET)
        dseit: list[PlenarprotokollDocumentDseitItem] | Unset = UNSET
        if _dseit is not UNSET:
            dseit = []
            for dseit_item_data in _dseit:
                dseit_item = PlenarprotokollDocumentDseitItem.from_dict(dseit_item_data)

                dseit.append(dseit_item)

        _wahlperiode = d.pop("wahlperiode", UNSET)
        wahlperiode: list[PlenarprotokollDocumentWahlperiodeItem] | Unset = UNSET
        if _wahlperiode is not UNSET:
            wahlperiode = []
            for wahlperiode_item_data in _wahlperiode:
                wahlperiode_item = PlenarprotokollDocumentWahlperiodeItem.from_dict(
                    wahlperiode_item_data
                )

                wahlperiode.append(wahlperiode_item)

        _jahrgang = d.pop("jahrgang", UNSET)
        jahrgang: list[PlenarprotokollDocumentJahrgangItem] | Unset = UNSET
        if _jahrgang is not UNSET:
            jahrgang = []
            for jahrgang_item_data in _jahrgang:
                jahrgang_item = PlenarprotokollDocumentJahrgangItem.from_dict(
                    jahrgang_item_data
                )

                jahrgang.append(jahrgang_item)

        _verkuendungsdatum = d.pop("verkuendungsdatum", UNSET)
        verkuendungsdatum: (
            list[PlenarprotokollDocumentVerkuendungsdatumItem] | Unset
        ) = UNSET
        if _verkuendungsdatum is not UNSET:
            verkuendungsdatum = []
            for verkuendungsdatum_item_data in _verkuendungsdatum:
                verkuendungsdatum_item = (
                    PlenarprotokollDocumentVerkuendungsdatumItem.from_dict(
                        verkuendungsdatum_item_data
                    )
                )

                verkuendungsdatum.append(verkuendungsdatum_item)

        _urheber_fraktion = d.pop("urheber_fraktion", UNSET)
        urheber_fraktion: list[PlenarprotokollDocumentUrheberFraktionItem] | Unset = (
            UNSET
        )
        if _urheber_fraktion is not UNSET:
            urheber_fraktion = []
            for urheber_fraktion_item_data in _urheber_fraktion:
                urheber_fraktion_item = (
                    PlenarprotokollDocumentUrheberFraktionItem.from_dict(
                        urheber_fraktion_item_data
                    )
                )

                urheber_fraktion.append(urheber_fraktion_item)

        _fundstelle = d.pop("fundstelle", UNSET)
        fundstelle: list[PlenarprotokollDocumentFundstelleItem] | Unset = UNSET
        if _fundstelle is not UNSET:
            fundstelle = []
            for fundstelle_item_data in _fundstelle:
                fundstelle_item = PlenarprotokollDocumentFundstelleItem.from_dict(
                    fundstelle_item_data
                )

                fundstelle.append(fundstelle_item)

        datum = d.pop("datum", UNSET)

        _aktualisiert = d.pop("aktualisiert", UNSET)
        aktualisiert: list[PlenarprotokollDocumentAktualisiertItem] | Unset = UNSET
        if _aktualisiert is not UNSET:
            aktualisiert = []
            for aktualisiert_item_data in _aktualisiert:
                aktualisiert_item = PlenarprotokollDocumentAktualisiertItem.from_dict(
                    aktualisiert_item_data
                )

                aktualisiert.append(aktualisiert_item)

        _angelegt = d.pop("angelegt", UNSET)
        angelegt: list[PlenarprotokollDocumentAngelegtItem] | Unset = UNSET
        if _angelegt is not UNSET:
            angelegt = []
            for angelegt_item_data in _angelegt:
                angelegt_item = PlenarprotokollDocumentAngelegtItem.from_dict(
                    angelegt_item_data
                )

                angelegt.append(angelegt_item)

        _vorgangsbezug = d.pop("vorgangsbezug", UNSET)
        vorgangsbezug: list[PlenarprotokollDocumentVorgangsbezugItem] | Unset = UNSET
        if _vorgangsbezug is not UNSET:
            vorgangsbezug = []
            for vorgangsbezug_item_data in _vorgangsbezug:
                vorgangsbezug_item = PlenarprotokollDocumentVorgangsbezugItem.from_dict(
                    vorgangsbezug_item_data
                )

                vorgangsbezug.append(vorgangsbezug_item)

        _pdf_url = d.pop("pdf_url", UNSET)
        pdf_url: list[PlenarprotokollDocumentPdfUrlItem] | Unset = UNSET
        if _pdf_url is not UNSET:
            pdf_url = []
            for pdf_url_item_data in _pdf_url:
                pdf_url_item = PlenarprotokollDocumentPdfUrlItem.from_dict(
                    pdf_url_item_data
                )

                pdf_url.append(pdf_url_item)

        _erlaeuterung = d.pop("erlaeuterung", UNSET)
        erlaeuterung: list[PlenarprotokollDocumentErlaeuterungItem] | Unset = UNSET
        if _erlaeuterung is not UNSET:
            erlaeuterung = []
            for erlaeuterung_item_data in _erlaeuterung:
                erlaeuterung_item = PlenarprotokollDocumentErlaeuterungItem.from_dict(
                    erlaeuterung_item_data
                )

                erlaeuterung.append(erlaeuterung_item)

        plenarprotokoll_document = cls(
            typ=typ,
            dokumentart=dokumentart,
            dokumentnummer=dokumentnummer,
            drucksachentyp=drucksachentyp,
            id=id,
            titel=titel,
            urheber_koerperschaft=urheber_koerperschaft,
            urheber=urheber,
            dseit=dseit,
            wahlperiode=wahlperiode,
            jahrgang=jahrgang,
            verkuendungsdatum=verkuendungsdatum,
            urheber_fraktion=urheber_fraktion,
            fundstelle=fundstelle,
            datum=datum,
            aktualisiert=aktualisiert,
            angelegt=angelegt,
            vorgangsbezug=vorgangsbezug,
            pdf_url=pdf_url,
            erlaeuterung=erlaeuterung,
        )

        plenarprotokoll_document.additional_properties = d
        return plenarprotokoll_document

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
