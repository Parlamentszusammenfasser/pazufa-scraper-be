from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_plenarprotokoll_list_format import GetPlenarprotokollListFormat
from ...models.get_plenarprotokoll_list_response_400 import (
    GetPlenarprotokollListResponse400,
)
from ...models.get_plenarprotokoll_list_response_403 import (
    GetPlenarprotokollListResponse403,
)
from ...models.get_plenarprotokoll_list_response_422 import (
    GetPlenarprotokollListResponse422,
)
from ...models.get_plenarprotokoll_list_response_500 import (
    GetPlenarprotokollListResponse500,
)
from ...models.plenarprotokoll_list_response import PlenarprotokollListResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetPlenarprotokollListFormat | Unset = GetPlenarprotokollListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_volltext: list[str] | None | Unset = UNSET,
    f_volltext_anzeigen: bool | Unset = False,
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

    json_f_beratungsstand: list[str] | None | Unset
    if isinstance(f_beratungsstand, Unset):
        json_f_beratungsstand = UNSET
    elif isinstance(f_beratungsstand, list):
        json_f_beratungsstand = f_beratungsstand

    else:
        json_f_beratungsstand = f_beratungsstand
    params["f.beratungsstand"] = json_f_beratungsstand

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

    json_f_dokumentnummer: list[str] | None | Unset
    if isinstance(f_dokumentnummer, Unset):
        json_f_dokumentnummer = UNSET
    elif isinstance(f_dokumentnummer, list):
        json_f_dokumentnummer = f_dokumentnummer

    else:
        json_f_dokumentnummer = f_dokumentnummer
    params["f.dokumentnummer"] = json_f_dokumentnummer

    json_f_id: list[str] | None | Unset
    if isinstance(f_id, Unset):
        json_f_id = UNSET
    elif isinstance(f_id, list):
        json_f_id = f_id

    else:
        json_f_id = f_id
    params["f.id"] = json_f_id

    json_f_vorgangstyp: list[str] | None | Unset
    if isinstance(f_vorgangstyp, Unset):
        json_f_vorgangstyp = UNSET
    elif isinstance(f_vorgangstyp, list):
        json_f_vorgangstyp = f_vorgangstyp

    else:
        json_f_vorgangstyp = f_vorgangstyp
    params["f.vorgangstyp"] = json_f_vorgangstyp

    json_f_wahlperiode: list[str] | None | Unset
    if isinstance(f_wahlperiode, Unset):
        json_f_wahlperiode = UNSET
    elif isinstance(f_wahlperiode, list):
        json_f_wahlperiode = f_wahlperiode

    else:
        json_f_wahlperiode = f_wahlperiode
    params["f.wahlperiode"] = json_f_wahlperiode

    json_f_volltext: list[str] | None | Unset
    if isinstance(f_volltext, Unset):
        json_f_volltext = UNSET
    elif isinstance(f_volltext, list):
        json_f_volltext = f_volltext

    else:
        json_f_volltext = f_volltext
    params["f.volltext"] = json_f_volltext

    params["f.volltext_anzeigen"] = f_volltext_anzeigen

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/plenarprotokoll",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetPlenarprotokollListResponse400
    | GetPlenarprotokollListResponse403
    | GetPlenarprotokollListResponse422
    | GetPlenarprotokollListResponse500
    | PlenarprotokollListResponse
    | None
):
    if response.status_code == 200:
        response_200 = PlenarprotokollListResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetPlenarprotokollListResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = GetPlenarprotokollListResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 422:
        response_422 = GetPlenarprotokollListResponse422.from_dict(response.json())

        return response_422

    if response.status_code == 500:
        response_500 = GetPlenarprotokollListResponse500.from_dict(response.json())

        return response_500

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetPlenarprotokollListResponse400
    | GetPlenarprotokollListResponse403
    | GetPlenarprotokollListResponse422
    | GetPlenarprotokollListResponse500
    | PlenarprotokollListResponse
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
    format_: GetPlenarprotokollListFormat | Unset = GetPlenarprotokollListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_volltext: list[str] | None | Unset = UNSET,
    f_volltext_anzeigen: bool | Unset = False,
) -> Response[
    GetPlenarprotokollListResponse400
    | GetPlenarprotokollListResponse403
    | GetPlenarprotokollListResponse422
    | GetPlenarprotokollListResponse500
    | PlenarprotokollListResponse
]:
    """Liefert eine Liste von Metadaten zu Plenarprotokollen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Mit f.volltext_anzeigen=true ist die Seitengröße auf 5 begrenzt:
            größere Werte ergeben HTTP 400, und ohne Angabe von limit werden 5 statt der sonst
            voreingestellten Anzahl geliefert. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetPlenarprotokollListFormat | Unset): Steuert das Datenformat der Antwort,
            möglich sind JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht
            erlaubt (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-
            Ausgabe bleibt unverändert. Default: GetPlenarprotokollListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Plenarprotokolle,
            deren Beratungsstand einem der angegebenen Werte entspricht. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Plenarprotokolle
            mit Dokumentdatum ab diesem Wert. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Plenarprotokolle mit
            Dokumentdatum bis zu diesem Wert. Format: YYYY-MM-DD.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Mehrere Werte: ODER-
            Suche.
        f_volltext (list[str] | None | Unset): Volltextsuche im Dokumenttext. Selektiert
            Plenarprotokolle, deren Volltext den angegebenen Suchbegriff enthält. Teilstringsuche
            (Groß-/Kleinschreibung unabhängig). Höchstens 1 Suchbegriff pro Anfrage; mehr ergibt HTTP
            400.
        f_volltext_anzeigen (bool | Unset): Wenn true, wird der Volltext des Dokuments in der
            Ausgabe als Feld 'volltext' ergänzt. Begrenzt die Seitengröße auf höchstens 5 Entitäten
            (siehe limit). Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetPlenarprotokollListResponse400 | GetPlenarprotokollListResponse403 | GetPlenarprotokollListResponse422 | GetPlenarprotokollListResponse500 | PlenarprotokollListResponse]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        format_=format_,
        f_aktualisiert_start=f_aktualisiert_start,
        f_aktualisiert_end=f_aktualisiert_end,
        f_beratungsstand=f_beratungsstand,
        f_datum_start=f_datum_start,
        f_datum_end=f_datum_end,
        f_dokumentnummer=f_dokumentnummer,
        f_id=f_id,
        f_vorgangstyp=f_vorgangstyp,
        f_wahlperiode=f_wahlperiode,
        f_volltext=f_volltext,
        f_volltext_anzeigen=f_volltext_anzeigen,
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
    format_: GetPlenarprotokollListFormat | Unset = GetPlenarprotokollListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_volltext: list[str] | None | Unset = UNSET,
    f_volltext_anzeigen: bool | Unset = False,
) -> (
    GetPlenarprotokollListResponse400
    | GetPlenarprotokollListResponse403
    | GetPlenarprotokollListResponse422
    | GetPlenarprotokollListResponse500
    | PlenarprotokollListResponse
    | None
):
    """Liefert eine Liste von Metadaten zu Plenarprotokollen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Mit f.volltext_anzeigen=true ist die Seitengröße auf 5 begrenzt:
            größere Werte ergeben HTTP 400, und ohne Angabe von limit werden 5 statt der sonst
            voreingestellten Anzahl geliefert. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetPlenarprotokollListFormat | Unset): Steuert das Datenformat der Antwort,
            möglich sind JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht
            erlaubt (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-
            Ausgabe bleibt unverändert. Default: GetPlenarprotokollListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Plenarprotokolle,
            deren Beratungsstand einem der angegebenen Werte entspricht. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Plenarprotokolle
            mit Dokumentdatum ab diesem Wert. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Plenarprotokolle mit
            Dokumentdatum bis zu diesem Wert. Format: YYYY-MM-DD.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Mehrere Werte: ODER-
            Suche.
        f_volltext (list[str] | None | Unset): Volltextsuche im Dokumenttext. Selektiert
            Plenarprotokolle, deren Volltext den angegebenen Suchbegriff enthält. Teilstringsuche
            (Groß-/Kleinschreibung unabhängig). Höchstens 1 Suchbegriff pro Anfrage; mehr ergibt HTTP
            400.
        f_volltext_anzeigen (bool | Unset): Wenn true, wird der Volltext des Dokuments in der
            Ausgabe als Feld 'volltext' ergänzt. Begrenzt die Seitengröße auf höchstens 5 Entitäten
            (siehe limit). Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetPlenarprotokollListResponse400 | GetPlenarprotokollListResponse403 | GetPlenarprotokollListResponse422 | GetPlenarprotokollListResponse500 | PlenarprotokollListResponse
    """

    return sync_detailed(
        client=client,
        limit=limit,
        cursor=cursor,
        format_=format_,
        f_aktualisiert_start=f_aktualisiert_start,
        f_aktualisiert_end=f_aktualisiert_end,
        f_beratungsstand=f_beratungsstand,
        f_datum_start=f_datum_start,
        f_datum_end=f_datum_end,
        f_dokumentnummer=f_dokumentnummer,
        f_id=f_id,
        f_vorgangstyp=f_vorgangstyp,
        f_wahlperiode=f_wahlperiode,
        f_volltext=f_volltext,
        f_volltext_anzeigen=f_volltext_anzeigen,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetPlenarprotokollListFormat | Unset = GetPlenarprotokollListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_volltext: list[str] | None | Unset = UNSET,
    f_volltext_anzeigen: bool | Unset = False,
) -> Response[
    GetPlenarprotokollListResponse400
    | GetPlenarprotokollListResponse403
    | GetPlenarprotokollListResponse422
    | GetPlenarprotokollListResponse500
    | PlenarprotokollListResponse
]:
    """Liefert eine Liste von Metadaten zu Plenarprotokollen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Mit f.volltext_anzeigen=true ist die Seitengröße auf 5 begrenzt:
            größere Werte ergeben HTTP 400, und ohne Angabe von limit werden 5 statt der sonst
            voreingestellten Anzahl geliefert. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetPlenarprotokollListFormat | Unset): Steuert das Datenformat der Antwort,
            möglich sind JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht
            erlaubt (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-
            Ausgabe bleibt unverändert. Default: GetPlenarprotokollListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Plenarprotokolle,
            deren Beratungsstand einem der angegebenen Werte entspricht. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Plenarprotokolle
            mit Dokumentdatum ab diesem Wert. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Plenarprotokolle mit
            Dokumentdatum bis zu diesem Wert. Format: YYYY-MM-DD.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Mehrere Werte: ODER-
            Suche.
        f_volltext (list[str] | None | Unset): Volltextsuche im Dokumenttext. Selektiert
            Plenarprotokolle, deren Volltext den angegebenen Suchbegriff enthält. Teilstringsuche
            (Groß-/Kleinschreibung unabhängig). Höchstens 1 Suchbegriff pro Anfrage; mehr ergibt HTTP
            400.
        f_volltext_anzeigen (bool | Unset): Wenn true, wird der Volltext des Dokuments in der
            Ausgabe als Feld 'volltext' ergänzt. Begrenzt die Seitengröße auf höchstens 5 Entitäten
            (siehe limit). Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetPlenarprotokollListResponse400 | GetPlenarprotokollListResponse403 | GetPlenarprotokollListResponse422 | GetPlenarprotokollListResponse500 | PlenarprotokollListResponse]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        format_=format_,
        f_aktualisiert_start=f_aktualisiert_start,
        f_aktualisiert_end=f_aktualisiert_end,
        f_beratungsstand=f_beratungsstand,
        f_datum_start=f_datum_start,
        f_datum_end=f_datum_end,
        f_dokumentnummer=f_dokumentnummer,
        f_id=f_id,
        f_vorgangstyp=f_vorgangstyp,
        f_wahlperiode=f_wahlperiode,
        f_volltext=f_volltext,
        f_volltext_anzeigen=f_volltext_anzeigen,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient,
    limit: int | Unset = 10,
    cursor: None | str | Unset = UNSET,
    format_: GetPlenarprotokollListFormat | Unset = GetPlenarprotokollListFormat.JSON,
    f_aktualisiert_start: None | str | Unset = UNSET,
    f_aktualisiert_end: None | str | Unset = UNSET,
    f_beratungsstand: list[str] | None | Unset = UNSET,
    f_datum_start: None | str | Unset = UNSET,
    f_datum_end: None | str | Unset = UNSET,
    f_dokumentnummer: list[str] | None | Unset = UNSET,
    f_id: list[str] | None | Unset = UNSET,
    f_vorgangstyp: list[str] | None | Unset = UNSET,
    f_wahlperiode: list[str] | None | Unset = UNSET,
    f_volltext: list[str] | None | Unset = UNSET,
    f_volltext_anzeigen: bool | Unset = False,
) -> (
    GetPlenarprotokollListResponse400
    | GetPlenarprotokollListResponse403
    | GetPlenarprotokollListResponse422
    | GetPlenarprotokollListResponse500
    | PlenarprotokollListResponse
    | None
):
    """Liefert eine Liste von Metadaten zu Plenarprotokollen

    Args:
        limit (int | Unset): Maximale Anzahl der in dieser Antwort enthaltenen Entitäten
            (Seitengröße). Zulässig sind Werte von 1 bis 200; Werte außerhalb dieses Bereichs werden
            mit HTTP 422 abgelehnt. Mit f.volltext_anzeigen=true ist die Seitengröße auf 5 begrenzt:
            größere Werte ergeben HTTP 400, und ohne Angabe von limit werden 5 statt der sonst
            voreingestellten Anzahl geliefert. Default: 10.
        cursor (None | str | Unset): Position des Cursors zur Anfrage weiterer Entitäten. Wird mit
            dem cursor-Wert der vorherigen Antwort gesetzt.
        format_ (GetPlenarprotokollListFormat | Unset): Steuert das Datenformat der Antwort,
            möglich sind JSON (voreingestellt) oder XML. Bei XML werden Zeichen, die XML 1.0 nicht
            erlaubt (Steuerzeichen außer Tab, LF und CR), aus den Textinhalten entfernt; die JSON-
            Ausgabe bleibt unverändert. Default: GetPlenarprotokollListFormat.JSON.
        f_aktualisiert_start (None | str | Unset): Frühestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum ab diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_aktualisiert_end (None | str | Unset): Spätestes Aktualisierungsdatum. Selektiert
            Plenarprotokolle mit Aktualisierungsdatum bis zu diesem Wert. Format: ISO-Datum oder
            -Datetime.
        f_beratungsstand (list[str] | None | Unset): Beratungsstand. Selektiert Plenarprotokolle,
            deren Beratungsstand einem der angegebenen Werte entspricht. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_datum_start (None | str | Unset): Frühestes Dokumentdatum. Selektiert Plenarprotokolle
            mit Dokumentdatum ab diesem Wert. Format: YYYY-MM-DD.
        f_datum_end (None | str | Unset): Spätestes Dokumentdatum. Selektiert Plenarprotokolle mit
            Dokumentdatum bis zu diesem Wert. Format: YYYY-MM-DD.
        f_dokumentnummer (list[str] | None | Unset): Dokumentnummer. Mehrere Werte: ODER-Suche,
            exakte Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_id (list[str] | None | Unset): ID der Entität. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_vorgangstyp (list[str] | None | Unset): Vorgangstyp. Mehrere Werte: ODER-Suche, exakte
            Übereinstimmung (Groß-/Kleinschreibung unabhängig).
        f_wahlperiode (list[str] | None | Unset): Nummer der Wahlperiode. Mehrere Werte: ODER-
            Suche.
        f_volltext (list[str] | None | Unset): Volltextsuche im Dokumenttext. Selektiert
            Plenarprotokolle, deren Volltext den angegebenen Suchbegriff enthält. Teilstringsuche
            (Groß-/Kleinschreibung unabhängig). Höchstens 1 Suchbegriff pro Anfrage; mehr ergibt HTTP
            400.
        f_volltext_anzeigen (bool | Unset): Wenn true, wird der Volltext des Dokuments in der
            Ausgabe als Feld 'volltext' ergänzt. Begrenzt die Seitengröße auf höchstens 5 Entitäten
            (siehe limit). Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetPlenarprotokollListResponse400 | GetPlenarprotokollListResponse403 | GetPlenarprotokollListResponse422 | GetPlenarprotokollListResponse500 | PlenarprotokollListResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            limit=limit,
            cursor=cursor,
            format_=format_,
            f_aktualisiert_start=f_aktualisiert_start,
            f_aktualisiert_end=f_aktualisiert_end,
            f_beratungsstand=f_beratungsstand,
            f_datum_start=f_datum_start,
            f_datum_end=f_datum_end,
            f_dokumentnummer=f_dokumentnummer,
            f_id=f_id,
            f_vorgangstyp=f_vorgangstyp,
            f_wahlperiode=f_wahlperiode,
            f_volltext=f_volltext,
            f_volltext_anzeigen=f_volltext_anzeigen,
        )
    ).parsed
