from services.api.app.api import uploads


def test_upload_s3_client_forces_sigv4(monkeypatch):
    captured: dict[str, object] = {}
    sentinel = object()

    def fake_client(service_name: str, **kwargs):
        captured["service_name"] = service_name
        captured.update(kwargs)
        return sentinel

    monkeypatch.setattr("boto3.client", fake_client)

    client = uploads._create_s3_client()

    assert client is sentinel
    assert captured["service_name"] == "s3"
    assert captured["region_name"] == uploads.settings.aws_region
    assert captured["config"].signature_version == "s3v4"
