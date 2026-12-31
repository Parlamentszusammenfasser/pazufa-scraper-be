from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_vorgang_list_format import GetVorgangListFormat
from ...models.get_vorgang_list_response_400 import GetVorgangListResponse400
from ...models.get_vorgang_list_response_403 import GetVorgangListResponse403
from ...models.get_vorgang_list_response_422 import GetVorgangListResponse422
from ...models.get_vorgang_list_response_500 import GetVorgangListResponse500
from ...models.vorgang_list_response import VorgangListResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetVorgangListFormat | Unset = GetVorgangListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_deskriptor: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_titel: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_vorgangsposition: None | str | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_dokumentart: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_drucksache: None | str | Unset = UNSET,
    f_plenarprotokoll: None | str | Unset = UNSET,
    f_drucksachtyp: None | str | Unset = UNSET,
    f_initiative: list[str] | None | Unset = UNSET,
    f_urheber: list[str] | None | Unset = UNSET,
    f_ressort_fdf: list[str] | None | Unset = UNSET,
    f_beteiligungsbeitraege_anzeigen: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    json_cursor: None | str | Unset
    if isinstance(cursor, Unset):
        json_cursor = UNSET
    else:
        json_cursor = cursor
    params["cursor"] = json_cursor

    json_format_: str | Unset = UNSET
    if not isinstance(format_, Unset):
        json_format_ = format_.value

    params["format"] = json_format_

    json_f_aktualisiert_start: None | str | Unset
    if isinstance(f_aktualisiert_start, Unset):
        json_f_aktualisiert_start = UNSET
    else:
        json_f_aktualisiert_start = f_aktualisiert_start
    params["f.aktualisiert.start"] = json_f_aktualisiert_start

    json_f_aktualisiert_end: None | str | Unset
    if isinstance(f_aktualisiert_end, Unset):
        json_f_aktualisiert_end = UNSET
    else:
        json_f_aktualisiert_end = f_aktualisiert_end
    params["f.aktualisiert.end"] = json_f_aktualisiert_end

    json_f_deskriptor: list[str] | None | Unset
    if isinstance(f_deskriptor, Unset):
        json_f_deskriptor = UNSET
    elif isinstance(f_deskriptor, list):
        json_f_deskriptor = f_deskriptor

    else:
        json_f_deskriptor = f_deskriptor
    params["f.deskriptor"] = json_f_deskriptor

    json_f_id: list[str] | None | Unset
    if isinstance(f_id, Unset):
        json_f_id = UNSET
    elif isinstance(f_id, list):
        json_f_id = f_id

    else:
        json_f_id = f_id
    params["f.id"] = json_f_id

    json_f_titel: list[str] | None | Unset
    if isinstance(f_titel, Unset):
        json_f_titel = UNSET
    elif isinstance(f_titel, list):
        json_f_titel = f_titel

    else:
        json_f_titel = f_titel
    params["f.titel"] = json_f_titel

    json_f_vorgangstyp: list[str] | None | Unset
    if isinstance(f_vorgangstyp, Unset):
        json_f_vorgangstyp = UNSET
    elif isinstance(f_vorgangstyp, list):
        json_f_vorgangstyp = f_vorgangstyp

    else:
        json_f_vorgangstyp = f_vorgangstyp
    params["f.vorgangstyp"] = json_f_vorgangstyp

    json_f_vorgangsposition: None | str | Unset
    if isinstance(f_vorgangsposition, Unset):
        json_f_vorgangsposition = UNSET
    else:
        json_f_vorgangsposition = f_vorgangsposition
    params["f.vorgangsposition"] = json_f_vorgangsposition

    json_f_wahlperiode: list[str] | None | Unset
    if isinstance(f_wahlperiode, Unset):
        json_f_wahlperiode = UNSET
    elif isinstance(f_wahlperiode, list):
        json_f_wahlperiode = f_wahlperiode

    else:
        json_f_wahlperiode = f_wahlperiode
    params["f.wahlperiode"] = json_f_wahlperiode

    json_f_datum_start: None | str | Unset
    if isinstance(f_datum_start, Unset):
        json_f_datum_start = UNSET
    else:
        json_f_datum_start = f_datum_start
    params["f.datum.start"] = json_f_datum_start

    json_f_datum_end: None | str | Unset
    if isinstance(f_datum_end, Unset):
        json_f_datum_end = UNSET
    else:
        json_f_datum_end = f_datum_end
    params["f.datum.end"] = json_f_datum_end

    json_f_beratungsstand: list[str] | None | Unset
    if isinstance(f_beratungsstand, Unset):
        json_f_beratungsstand = UNSET
    elif isinstance(f_beratungsstand, list):
        json_f_beratungsstand = f_beratungsstand

    else:
        json_f_beratungsstand = f_beratungsstand
    params["f.beratungsstand"] = json_f_beratungsstand

    json_f_dokumentart: None | str | Unset
    if isinstance(f_dokumentart, Unset):
        json_f_dokumentart = UNSET
    else:
        json_f_dokumentart = f_dokumentart
    params["f.dokumentart"] = json_f_dokumentart

    json_f_dokumentnummer: list[str] | None | Unset
    if isinstance(f_dokumentnummer, Unset):
        json_f_dokumentnummer = UNSET
    elif isinstance(f_dokumentnummer, list):
        json_f_dokumentnummer = f_dokumentnummer

    else:
        json_f_dokumentnummer = f_dokumentnummer
    params["f.dokumentnummer"] = json_f_dokumentnummer

    json_f_drucksache: None | str | Unset
    if isinstance(f_drucksache, Unset):
        json_f_drucksache = UNSET
    else:
        json_f_drucksache = f_drucksache
    params["f.drucksache"] = json_f_drucksache

    json_f_plenarprotokoll: None | str | Unset
    if isinstance(f_plenarprotokoll, Unset):
        json_f_plenarprotokoll = UNSET
    else:
        json_f_plenarprotokoll = f_plenarprotokoll
    params["f.plenarprotokoll"] = json_f_plenarprotokoll

    json_f_drucksachtyp: None | str | Unset
    if isinstance(f_drucksachtyp, Unset):
        json_f_drucksachtyp = UNSET
    else:
        json_f_drucksachtyp = f_drucksachtyp
    params["f.drucksachtyp"] = json_f_drucksachtyp

    json_f_initiative: list[str] | None | Unset
    if isinstance(f_initiative, Unset):
        json_f_initiative = UNSET
    elif isinstance(f_initiative, list):
        json_f_initiative = f_initiative

    else:
        json_f_initiative = f_initiative
    params["f.initiative"] = json_f_initiative

    json_f_urheber: list[str] | None | Unset
    if isinstance(f_urheber, Unset):
        json_f_urheber = UNSET
    elif isinstance(f_urheber, list):
        json_f_urheber = f_urheber

    else:
        json_f_urheber = f_urheber
    params["f.urheber"] = json_f_urheber

    json_f_ressort_fdf: list[str] | None | Unset
    if isinstance(f_ressort_fdf, Unset):
        json_f_ressort_fdf = UNSET
    elif isinstance(f_ressort_fdf, list):
        json_f_ressort_fdf = f_ressort_fdf

    else:
        json_f_ressort_fdf = f_ressort_fdf
    params["f.ressort_fdf"] = json_f_ressort_fdf

    params["f.beteiligungsbeitraege_anzeigen"] = f_beteiligungsbeitraege_anzeigen

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/vorgang",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetVorgangListResponse400
    | GetVorgangListResponse403
    | GetVorgangListResponse422
    | GetVorgangListResponse500
    | VorgangListResponse
    | None
):
    if response.status_code == 200:
        response_200 = VorgangListResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetVorgangListResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = GetVorgangListResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 422:
        response_422 = GetVorgangListResponse422.from_dict(response.json())

        return response_422

    if response.status_code == 500:
        response_500 = GetVorgangListResponse500.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetVorgangListResponse400
    | GetVorgangListResponse403
    | GetVorgangListResponse422
    | GetVorgangListResponse500
    | VorgangListResponse
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetVorgangListFormat | Unset = GetVorgangListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_deskriptor: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_titel: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_vorgangsposition: None | str | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_dokumentart: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_drucksache: None | str | Unset = UNSET,
    f_plenarprotokoll: None | str | Unset = UNSET,
    f_drucksachtyp: None | str | Unset = UNSET,
    f_initiative: list[str] | None | Unset = UNSET,
    f_urheber: list[str] | None | Unset = UNSET,
    f_ressort_fdf: list[str] | None | Unset = UNSET,
    f_beteiligungsbeitraege_anzeigen: bool | Unset = False,
) -> Response[
    GetVorgangListResponse400
    | GetVorgangListResponse403
    | GetVorgangListResponse422
    | GetVorgangListResponse500
    | VorgangListResponse
]:
    """Liefert eine Liste von Metadaten zu Vorgängen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetVorgangListFormat | Unset): Steuert das Datenformat der Antwort, möglich sind
            JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht erlaubt
            (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-Ausgabe
            bleibt unverändert. Default: GetVorgangListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum der Entität.
            Selektiert Vorgänge mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime, z. B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Vorgänge mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder -Datetime, z.
            B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_deskriptor (list[str] | None | Unset): Deskriptor. Selektiert Vorgänge, die mit den
            angegebenen Deskriptoren verknüpft sind. Mehrere Werte (Pipe oder wiederholt): UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Selektiert Vorgänge mit einer der
            angegebenen IDs. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_titel (list[str] | None | Unset): Titel. Selektiert Vorgänge, die den angegebenen
            Suchbegriff im Titel enthalten. Mehrere Werte: ODER-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Selektiert Vorgänge, die dem
            angegebenen Vorgangstyp zugeordnet sind. Mehrere Werte: ODER-Suche, exakte Übereinstimmung
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangsposition (None | str | Unset): Vorgangsposition. Selektiert Vorgänge anhand der
            Position im Beratungsverfahren. Genau ein Wert aus: 'Basisdokumente' (mindestens ein
            Basisdokument), 'I Lesung' (erste, aber weder zweite noch dritte Lesung), 'II Lesung'
            (zweite, aber keine dritte Lesung), 'III Lesung' (dritte Lesung). Groß-/Kleinschreibung
            unabhängig.
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Selektiert Vorgänge, die
            der angegebenen Wahlperiode zugeordnet sind. Mehrere Werte: ODER-Suche.
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Vorgänge, deren
            Dokumentdatum ab diesem Wert liegt. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Vorgänge, die vor
            diesem Datum abgeschlossen sind (alle zugehörigen Dokumente haben Dokumentdatum bis zu
            diesem Wert). Format: YYYY-MM-DD.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Beratungsstand einem der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_dokumentart (None | str | Unset): Drucksache oder Plenarprotokoll. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument der angegebenen Dokumentart. Zulässig: P,
            Plenarprotokoll, D, Drucksache (Groß-/Kleinschreibung unabhängig). Wird durch f.drucksache
            bzw. f.plenarprotokoll überschrieben.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Dokumentnummer einer der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_drucksache (None | str | Unset): ID einer verknüpften Drucksache. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart Drucksache.
            Überschreibt f.dokumentart. Einzelwert.
        f_plenarprotokoll (None | str | Unset): ID eines verknüpften Plenarprotokolls. Selektiert
            Vorgänge mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart
            Plenarprotokoll. Überschreibt f.dokumentart. Einzelwert.
        f_drucksachtyp (None | str | Unset): Typ der Drucksache. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Drucksachetyp dem angegebenen Wert
            entspricht. Exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig). Einzelwert.
        f_initiative (list[str] | None | Unset): Initiative. Selektiert Vorgänge mit mindestens
            einem verknüpften Dokument (Basis-Initiative), in dem alle angegebenen Werte vorkommen.
            Mehrere Werte: UND-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_urheber (list[str] | None | Unset): Urheber. Selektiert Vorgänge mit mindestens einem
            verknüpften Dokument, in dem alle angegebenen Werte vorkommen. Mehrere Werte: UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_ressort_fdf (list[str] | None | Unset): Ressort (federführend). Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, in dem ein federführendes Ressort und alle
            angegebenen Suchbegriffe vorkommen. Mehrere Werte: UND-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_beteiligungsbeitraege_anzeigen (bool | Unset): Wenn true, werden die zugehörigen
            Beteiligungsbeiträge (Lobbyregister) in der Ausgabe als Feld 'beteiligungsbeitraege'
            ergänzt. Ohne Angabe wird das Feld nicht ergänzt; die Ausgabe bleibt unverändert. Default:
            False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetVorgangListResponse400 | GetVorgangListResponse403 | GetVorgangListResponse422 | GetVorgangListResponse500 | VorgangListResponse]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        format_=format_,
        f_aktualisiert_start=f_aktualisiert_start,
        f_aktualisiert_end=f_aktualisiert_end,
        f_deskriptor=f_deskriptor,
        f_id=f_id,
        f_titel=f_titel,
        f_vorgangstyp=f_vorgangstyp,
        f_vorgangsposition=f_vorgangsposition,
        f_wahlperiode=f_wahlperiode,
        f_datum_start=f_datum_start,
        f_datum_end=f_datum_end,
        f_beratungsstand=f_beratungsstand,
        f_dokumentart=f_dokumentart,
        f_dokumentnummer=f_dokumentnummer,
        f_drucksache=f_drucksache,
        f_plenarprotokoll=f_plenarprotokoll,
        f_drucksachtyp=f_drucksachtyp,
        f_initiative=f_initiative,
        f_urheber=f_urheber,
        f_ressort_fdf=f_ressort_fdf,
        f_beteiligungsbeitraege_anzeigen=f_beteiligungsbeitraege_anzeigen,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetVorgangListFormat | Unset = GetVorgangListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_deskriptor: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_titel: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_vorgangsposition: None | str | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_dokumentart: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_drucksache: None | str | Unset = UNSET,
    f_plenarprotokoll: None | str | Unset = UNSET,
    f_drucksachtyp: None | str | Unset = UNSET,
    f_initiative: list[str] | None | Unset = UNSET,
    f_urheber: list[str] | None | Unset = UNSET,
    f_ressort_fdf: list[str] | None | Unset = UNSET,
    f_beteiligungsbeitraege_anzeigen: bool | Unset = False,
) -> (
    GetVorgangListResponse400
    | GetVorgangListResponse403
    | GetVorgangListResponse422
    | GetVorgangListResponse500
    | VorgangListResponse
    | None
):
    """Liefert eine Liste von Metadaten zu Vorgängen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetVorgangListFormat | Unset): Steuert das Datenformat der Antwort, möglich sind
            JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht erlaubt
            (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-Ausgabe
            bleibt unverändert. Default: GetVorgangListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum der Entität.
            Selektiert Vorgänge mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime, z. B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Vorgänge mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder -Datetime, z.
            B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_deskriptor (list[str] | None | Unset): Deskriptor. Selektiert Vorgänge, die mit den
            angegebenen Deskriptoren verknüpft sind. Mehrere Werte (Pipe oder wiederholt): UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Selektiert Vorgänge mit einer der
            angegebenen IDs. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_titel (list[str] | None | Unset): Titel. Selektiert Vorgänge, die den angegebenen
            Suchbegriff im Titel enthalten. Mehrere Werte: ODER-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Selektiert Vorgänge, die dem
            angegebenen Vorgangstyp zugeordnet sind. Mehrere Werte: ODER-Suche, exakte Übereinstimmung
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangsposition (None | str | Unset): Vorgangsposition. Selektiert Vorgänge anhand der
            Position im Beratungsverfahren. Genau ein Wert aus: 'Basisdokumente' (mindestens ein
            Basisdokument), 'I Lesung' (erste, aber weder zweite noch dritte Lesung), 'II Lesung'
            (zweite, aber keine dritte Lesung), 'III Lesung' (dritte Lesung). Groß-/Kleinschreibung
            unabhängig.
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Selektiert Vorgänge, die
            der angegebenen Wahlperiode zugeordnet sind. Mehrere Werte: ODER-Suche.
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Vorgänge, deren
            Dokumentdatum ab diesem Wert liegt. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Vorgänge, die vor
            diesem Datum abgeschlossen sind (alle zugehörigen Dokumente haben Dokumentdatum bis zu
            diesem Wert). Format: YYYY-MM-DD.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Beratungsstand einem der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_dokumentart (None | str | Unset): Drucksache oder Plenarprotokoll. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument der angegebenen Dokumentart. Zulässig: P,
            Plenarprotokoll, D, Drucksache (Groß-/Kleinschreibung unabhängig). Wird durch f.drucksache
            bzw. f.plenarprotokoll überschrieben.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Dokumentnummer einer der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_drucksache (None | str | Unset): ID einer verknüpften Drucksache. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart Drucksache.
            Überschreibt f.dokumentart. Einzelwert.
        f_plenarprotokoll (None | str | Unset): ID eines verknüpften Plenarprotokolls. Selektiert
            Vorgänge mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart
            Plenarprotokoll. Überschreibt f.dokumentart. Einzelwert.
        f_drucksachtyp (None | str | Unset): Typ der Drucksache. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Drucksachetyp dem angegebenen Wert
            entspricht. Exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig). Einzelwert.
        f_initiative (list[str] | None | Unset): Initiative. Selektiert Vorgänge mit mindestens
            einem verknüpften Dokument (Basis-Initiative), in dem alle angegebenen Werte vorkommen.
            Mehrere Werte: UND-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_urheber (list[str] | None | Unset): Urheber. Selektiert Vorgänge mit mindestens einem
            verknüpften Dokument, in dem alle angegebenen Werte vorkommen. Mehrere Werte: UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_ressort_fdf (list[str] | None | Unset): Ressort (federführend). Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, in dem ein federführendes Ressort und alle
            angegebenen Suchbegriffe vorkommen. Mehrere Werte: UND-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_beteiligungsbeitraege_anzeigen (bool | Unset): Wenn true, werden die zugehörigen
            Beteiligungsbeiträge (Lobbyregister) in der Ausgabe als Feld 'beteiligungsbeitraege'
            ergänzt. Ohne Angabe wird das Feld nicht ergänzt; die Ausgabe bleibt unverändert. Default:
            False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetVorgangListResponse400 | GetVorgangListResponse403 | GetVorgangListResponse422 | GetVorgangListResponse500 | VorgangListResponse
    """

    return sync_detailed(
        client=client,
        limit=limit,
        cursor=cursor,
        format_=format_,
        f_aktualisiert_start=f_aktualisiert_start,
        f_aktualisiert_end=f_aktualisiert_end,
        f_deskriptor=f_deskriptor,
        f_id=f_id,
        f_titel=f_titel,
        f_vorgangstyp=f_vorgangstyp,
        f_vorgangsposition=f_vorgangsposition,
        f_wahlperiode=f_wahlperiode,
        f_datum_start=f_datum_start,
        f_datum_end=f_datum_end,
        f_beratungsstand=f_beratungsstand,
        f_dokumentart=f_dokumentart,
        f_dokumentnummer=f_dokumentnummer,
        f_drucksache=f_drucksache,
        f_plenarprotokoll=f_plenarprotokoll,
        f_drucksachtyp=f_drucksachtyp,
        f_initiative=f_initiative,
        f_urheber=f_urheber,
        f_ressort_fdf=f_ressort_fdf,
        f_beteiligungsbeitraege_anzeigen=f_beteiligungsbeitraege_anzeigen,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetVorgangListFormat | Unset = GetVorgangListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_deskriptor: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_titel: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_vorgangsposition: None | str | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_dokumentart: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_drucksache: None | str | Unset = UNSET,
    f_plenarprotokoll: None | str | Unset = UNSET,
    f_drucksachtyp: None | str | Unset = UNSET,
    f_initiative: list[str] | None | Unset = UNSET,
    f_urheber: list[str] | None | Unset = UNSET,
    f_ressort_fdf: list[str] | None | Unset = UNSET,
    f_beteiligungsbeitraege_anzeigen: bool | Unset = False,
) -> Response[
    GetVorgangListResponse400
    | GetVorgangListResponse403
    | GetVorgangListResponse422
    | GetVorgangListResponse500
    | VorgangListResponse
]:
    """Liefert eine Liste von Metadaten zu Vorgängen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetVorgangListFormat | Unset): Steuert das Datenformat der Antwort, möglich sind
            JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht erlaubt
            (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-Ausgabe
            bleibt unverändert. Default: GetVorgangListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum der Entität.
            Selektiert Vorgänge mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime, z. B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Vorgänge mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder -Datetime, z.
            B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_deskriptor (list[str] | None | Unset): Deskriptor. Selektiert Vorgänge, die mit den
            angegebenen Deskriptoren verknüpft sind. Mehrere Werte (Pipe oder wiederholt): UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Selektiert Vorgänge mit einer der
            angegebenen IDs. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_titel (list[str] | None | Unset): Titel. Selektiert Vorgänge, die den angegebenen
            Suchbegriff im Titel enthalten. Mehrere Werte: ODER-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Selektiert Vorgänge, die dem
            angegebenen Vorgangstyp zugeordnet sind. Mehrere Werte: ODER-Suche, exakte Übereinstimmung
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangsposition (None | str | Unset): Vorgangsposition. Selektiert Vorgänge anhand der
            Position im Beratungsverfahren. Genau ein Wert aus: 'Basisdokumente' (mindestens ein
            Basisdokument), 'I Lesung' (erste, aber weder zweite noch dritte Lesung), 'II Lesung'
            (zweite, aber keine dritte Lesung), 'III Lesung' (dritte Lesung). Groß-/Kleinschreibung
            unabhängig.
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Selektiert Vorgänge, die
            der angegebenen Wahlperiode zugeordnet sind. Mehrere Werte: ODER-Suche.
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Vorgänge, deren
            Dokumentdatum ab diesem Wert liegt. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Vorgänge, die vor
            diesem Datum abgeschlossen sind (alle zugehörigen Dokumente haben Dokumentdatum bis zu
            diesem Wert). Format: YYYY-MM-DD.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Beratungsstand einem der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_dokumentart (None | str | Unset): Drucksache oder Plenarprotokoll. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument der angegebenen Dokumentart. Zulässig: P,
            Plenarprotokoll, D, Drucksache (Groß-/Kleinschreibung unabhängig). Wird durch f.drucksache
            bzw. f.plenarprotokoll überschrieben.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Dokumentnummer einer der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_drucksache (None | str | Unset): ID einer verknüpften Drucksache. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart Drucksache.
            Überschreibt f.dokumentart. Einzelwert.
        f_plenarprotokoll (None | str | Unset): ID eines verknüpften Plenarprotokolls. Selektiert
            Vorgänge mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart
            Plenarprotokoll. Überschreibt f.dokumentart. Einzelwert.
        f_drucksachtyp (None | str | Unset): Typ der Drucksache. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Drucksachetyp dem angegebenen Wert
            entspricht. Exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig). Einzelwert.
        f_initiative (list[str] | None | Unset): Initiative. Selektiert Vorgänge mit mindestens
            einem verknüpften Dokument (Basis-Initiative), in dem alle angegebenen Werte vorkommen.
            Mehrere Werte: UND-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_urheber (list[str] | None | Unset): Urheber. Selektiert Vorgänge mit mindestens einem
            verknüpften Dokument, in dem alle angegebenen Werte vorkommen. Mehrere Werte: UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_ressort_fdf (list[str] | None | Unset): Ressort (federführend). Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, in dem ein federführendes Ressort und alle
            angegebenen Suchbegriffe vorkommen. Mehrere Werte: UND-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_beteiligungsbeitraege_anzeigen (bool | Unset): Wenn true, werden die zugehörigen
            Beteiligungsbeiträge (Lobbyregister) in der Ausgabe als Feld 'beteiligungsbeitraege'
            ergänzt. Ohne Angabe wird das Feld nicht ergänzt; die Ausgabe bleibt unverändert. Default:
            False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetVorgangListResponse400 | GetVorgangListResponse403 | GetVorgangListResponse422 | GetVorgangListResponse500 | VorgangListResponse]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        format_=format_,
        f_aktualisiert_start=f_aktualisiert_start,
        f_aktualisiert_end=f_aktualisiert_end,
        f_deskriptor=f_deskriptor,
        f_id=f_id,
        f_titel=f_titel,
        f_vorgangstyp=f_vorgangstyp,
        f_vorgangsposition=f_vorgangsposition,
        f_wahlperiode=f_wahlperiode,
        f_datum_start=f_datum_start,
        f_datum_end=f_datum_end,
        f_beratungsstand=f_beratungsstand,
        f_dokumentart=f_dokumentart,
        f_dokumentnummer=f_dokumentnummer,
        f_drucksache=f_drucksache,
        f_plenarprotokoll=f_plenarprotokoll,
        f_drucksachtyp=f_drucksachtyp,
        f_initiative=f_initiative,
        f_urheber=f_urheber,
        f_ressort_fdf=f_ressort_fdf,
        f_beteiligungsbeitraege_anzeigen=f_beteiligungsbeitraege_anzeigen,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetVorgangListFormat | Unset = GetVorgangListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_deskriptor: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_titel: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_vorgangsposition: None | str | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_dokumentart: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_drucksache: None | str | Unset = UNSET,
    f_plenarprotokoll: None | str | Unset = UNSET,
    f_drucksachtyp: None | str | Unset = UNSET,
    f_initiative: list[str] | None | Unset = UNSET,
    f_urheber: list[str] | None | Unset = UNSET,
    f_ressort_fdf: list[str] | None | Unset = UNSET,
    f_beteiligungsbeitraege_anzeigen: bool | Unset = False,
) -> (
    GetVorgangListResponse400
    | GetVorgangListResponse403
    | GetVorgangListResponse422
    | GetVorgangListResponse500
    | VorgangListResponse
    | None
):
    """Liefert eine Liste von Metadaten zu Vorgängen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetVorgangListFormat | Unset): Steuert das Datenformat der Antwort, möglich sind
            JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht erlaubt
            (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-Ausgabe
            bleibt unverändert. Default: GetVorgangListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum der Entität.
            Selektiert Vorgänge mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime, z. B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Vorgänge mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder -Datetime, z.
            B. 2022-12-06 oder 2022-12-06T10:00:00+02:00.
        f_deskriptor (list[str] | None | Unset): Deskriptor. Selektiert Vorgänge, die mit den
            angegebenen Deskriptoren verknüpft sind. Mehrere Werte (Pipe oder wiederholt): UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Selektiert Vorgänge mit einer der
            angegebenen IDs. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_titel (list[str] | None | Unset): Titel. Selektiert Vorgänge, die den angegebenen
            Suchbegriff im Titel enthalten. Mehrere Werte: ODER-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Selektiert Vorgänge, die dem
            angegebenen Vorgangstyp zugeordnet sind. Mehrere Werte: ODER-Suche, exakte Übereinstimmung
            (Groß-/Kleinschreibung unabhängig).
        f_vorgangsposition (None | str | Unset): Vorgangsposition. Selektiert Vorgänge anhand der
            Position im Beratungsverfahren. Genau ein Wert aus: 'Basisdokumente' (mindestens ein
            Basisdokument), 'I Lesung' (erste, aber weder zweite noch dritte Lesung), 'II Lesung'
            (zweite, aber keine dritte Lesung), 'III Lesung' (dritte Lesung). Groß-/Kleinschreibung
            unabhängig.
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Selektiert Vorgänge, die
            der angegebenen Wahlperiode zugeordnet sind. Mehrere Werte: ODER-Suche.
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Vorgänge, deren
            Dokumentdatum ab diesem Wert liegt. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Vorgänge, die vor
            diesem Datum abgeschlossen sind (alle zugehörigen Dokumente haben Dokumentdatum bis zu
            diesem Wert). Format: YYYY-MM-DD.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Beratungsstand einem der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_dokumentart (None | str | Unset): Drucksache oder Plenarprotokoll. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument der angegebenen Dokumentart. Zulässig: P,
            Plenarprotokoll, D, Drucksache (Groß-/Kleinschreibung unabhängig). Wird durch f.drucksache
            bzw. f.plenarprotokoll überschrieben.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Dokumentnummer einer der angegebenen Werte
            entspricht. Mehrere Werte: ODER-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung
            unabhängig).
        f_drucksache (None | str | Unset): ID einer verknüpften Drucksache. Selektiert Vorgänge
            mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart Drucksache.
            Überschreibt f.dokumentart. Einzelwert.
        f_plenarprotokoll (None | str | Unset): ID eines verknüpften Plenarprotokolls. Selektiert
            Vorgänge mit mindestens einem verknüpften Dokument mit dieser ID und Dokumentart
            Plenarprotokoll. Überschreibt f.dokumentart. Einzelwert.
        f_drucksachtyp (None | str | Unset): Typ der Drucksache. Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, dessen Drucksachetyp dem angegebenen Wert
            entspricht. Exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig). Einzelwert.
        f_initiative (list[str] | None | Unset): Initiative. Selektiert Vorgänge mit mindestens
            einem verknüpften Dokument (Basis-Initiative), in dem alle angegebenen Werte vorkommen.
            Mehrere Werte: UND-Suche, exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_urheber (list[str] | None | Unset): Urheber. Selektiert Vorgänge mit mindestens einem
            verknüpften Dokument, in dem alle angegebenen Werte vorkommen. Mehrere Werte: UND-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_ressort_fdf (list[str] | None | Unset): Ressort (federführend). Selektiert Vorgänge mit
            mindestens einem verknüpften Dokument, in dem ein federführendes Ressort und alle
            angegebenen Suchbegriffe vorkommen. Mehrere Werte: UND-Suche, Teilstringsuche
            (Groß-/Kleinschreibung unabhängig).
        f_beteiligungsbeitraege_anzeigen (bool | Unset): Wenn true, werden die zugehörigen
            Beteiligungsbeiträge (Lobbyregister) in der Ausgabe als Feld 'beteiligungsbeitraege'
            ergänzt. Ohne Angabe wird das Feld nicht ergänzt; die Ausgabe bleibt unverändert. Default:
            False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetVorgangListResponse400 | GetVorgangListResponse403 | GetVorgangListResponse422 | GetVorgangListResponse500 | VorgangListResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            limit=limit,
            cursor=cursor,
            format_=format_,
            f_aktualisiert_start=f_aktualisiert_start,
            f_aktualisiert_end=f_aktualisiert_end,
            f_deskriptor=f_deskriptor,
            f_id=f_id,
            f_titel=f_titel,
            f_vorgangstyp=f_vorgangstyp,
            f_vorgangsposition=f_vorgangsposition,
            f_wahlperiode=f_wahlperiode,
            f_datum_start=f_datum_start,
            f_datum_end=f_datum_end,
            f_beratungsstand=f_beratungsstand,
            f_dokumentart=f_dokumentart,
            f_dokumentnummer=f_dokumentnummer,
            f_drucksache=f_drucksache,
            f_plenarprotokoll=f_plenarprotokoll,
            f_drucksachtyp=f_drucksachtyp,
            f_initiative=f_initiative,
            f_urheber=f_urheber,
            f_ressort_fdf=f_ressort_fdf,
            f_beteiligungsbeitraege_anzeigen=f_beteiligungsbeitraege_anzeigen,
        )
    ).parsed
