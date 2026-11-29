import zipfile

import pytest

from app.services import store
from helpers import rich_document, texts


def test_a_new_document_is_listed_and_is_a_file_in_the_library(client):
    doc = client.post("/api/documents", json={"title": "Listed"}).json()
    ids = [r["id"] for r in client.get("/api/documents").json()["documents"]]
    assert doc["id"] in ids
    assert zipfile.is_zipfile(store._path(doc["id"]))


def test_trash_restore_and_purge_never_lose_the_file_early(client):
    doc = client.post("/api/documents", json={"title": "Trashed"}).json()
    assert client.delete(f"/api/documents/{doc['id']}").status_code == 200
    assert doc["id"] not in [r["id"] for r in client.get("/api/documents").json()["documents"]]
    assert doc["id"] in [r["id"] for r in client.get("/api/documents/trash").json()["documents"]]
    assert client.get(f"/api/documents/{doc['id']}").status_code == 404
    assert client.post(f"/api/documents/{doc['id']}/restore").status_code == 200
    assert client.get(f"/api/documents/{doc['id']}").json()["title"] == "Trashed"
    client.delete(f"/api/documents/{doc['id']}")
    assert client.delete(f"/api/documents/trash/{doc['id']}").status_code == 200
    assert client.post(f"/api/documents/{doc['id']}/restore").status_code == 404


def test_duplicate_is_a_new_document_with_the_same_content_and_pictures(client):
    doc, media = rich_document("Original")
    store.save(doc, media)
    copy = client.post(f"/api/documents/{doc['id']}/duplicate").json()
    assert copy["id"] != doc["id"]
    got, got_media = store.load(copy["id"])
    assert got["title"] == "Original (copy)"
    assert texts(got["tabs"][0]["body"]) == texts(doc["tabs"][0]["body"])
    assert got_media == media


def test_a_ftxt_download_imports_as_the_same_text(client):
    doc, media = rich_document("Carried")
    store.save(doc, media)
    data = client.get(f"/api/documents/{doc['id']}/download").content
    made = client.post("/api/documents/import", files=[("files", ("Carried.ftxt", data, "application/x-formtxt"))])
    assert made.status_code == 200, made.text
    new_id = made.json()["documents"][0]["id"]
    assert new_id != doc["id"]
    got, got_media = store.load(new_id)
    assert texts(got["tabs"][0]["body"]) == texts(doc["tabs"][0]["body"])
    assert got_media == media


def test_the_exchange_route_opens_a_ftxt_download_too(client):
    doc, media = rich_document("Sent as a copy")
    store.save(doc, media)
    data = client.get(f"/api/documents/{doc['id']}/download").content
    made = client.post("/api/exchange/import", files=[("files", ("copy.ftxt", data, "application/x-formtxt"))])
    assert made.status_code == 200, made.text
    assert made.json()["documents"][0]["title"] == "Sent as a copy"


@pytest.mark.parametrize("route", ["/api/documents/import", "/api/exchange/import"])
def test_a_broken_ftxt_is_refused_and_adds_nothing(client, route):
    before = len(client.get("/api/documents").json()["documents"])
    made = client.post(route, files=[("files", ("bad.ftxt", b"not a package", "application/x-formtxt"))])
    assert made.status_code == 415
    assert len(client.get("/api/documents").json()["documents"]) == before


def test_a_failed_write_leaves_the_saved_file_intact(client, monkeypatch):
    doc, media = rich_document("Safe")
    store.save(doc, media)
    path = store._path(doc["id"])
    before = path.read_bytes()
    monkeypatch.setattr(store.package, "pack", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
    try:
        store.save(doc, media)
    except OSError:
        pass
    assert path.read_bytes() == before


def _kept(doc_id):
    from app.core import config

    return (config.data_dir() / "Versions" / doc_id).exists(), (config.data_dir() / "Activity" / f"{doc_id}.json").exists()


def _with_history(client, title):
    from app.services import versions

    doc = client.post("/api/documents", json={"title": title}).json()
    assert client.post(f"/api/versions/{doc['id']}/name", json={"name": "Kept"}).status_code == 200
    versions.log(doc["id"], "edit", doc=doc)
    assert _kept(doc["id"]) == (True, True)
    assert client.delete(f"/api/documents/{doc['id']}").status_code == 200
    return doc["id"]


def test_deleting_a_document_for_good_also_removes_its_versions_and_activity(client):
    doc_id = _with_history(client, "Gone for good")
    assert _kept(doc_id) == (True, True)
    assert client.delete(f"/api/documents/trash/{doc_id}").status_code == 200
    assert _kept(doc_id) == (False, False)


def test_emptying_the_trash_also_removes_every_versions_and_activity_folder(client):
    first, second = _with_history(client, "Emptied one"), _with_history(client, "Emptied two")
    kept = client.post("/api/documents", json={"title": "Still here"}).json()
    assert client.post(f"/api/versions/{kept['id']}/name", json={"name": "Stay"}).status_code == 200
    assert client.delete("/api/documents/trash").status_code == 200
    assert _kept(first) == (False, False) and _kept(second) == (False, False)
    assert _kept(kept["id"])[0]
