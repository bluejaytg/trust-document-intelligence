from services.api.app.integrations.aws.textract import AwsTextractOcr


class FakeTextract:
    def __init__(self):
        self.started = None
        self.calls = 0

    def start_document_analysis(self, **kwargs):
        self.started = kwargs
        return {"JobId": "job-123"}

    def get_document_analysis(self, **kwargs):
        self.calls += 1
        if self.calls == 1:
            return {
                "JobStatus": "SUCCEEDED",
                "Blocks": [
                    {"BlockType": "LINE", "Text": "Page one", "Page": 1},
                ],
                "NextToken": "next",
            }
        return {
            "JobStatus": "SUCCEEDED",
            "Blocks": [
                {"BlockType": "LINE", "Text": "Page two", "Page": 2},
            ],
        }


def test_textract_start_is_idempotent_and_notification_scoped() -> None:
    client = FakeTextract()
    adapter = AwsTextractOcr(
        client,
        sns_topic_arn="arn:aws:sns:us-east-1:123:topic",
        publish_role_arn="arn:aws:iam::123:role/textract",
    )
    job_id = adapter.start(
        bucket="bucket",
        object_key="tenants/t/batches/b/documents/d/file.pdf",
        client_request_token="a" * 64,
        job_tag="doc-id",
    )
    assert job_id == "job-123"
    assert client.started["ClientRequestToken"] == "a" * 64
    assert client.started["NotificationChannel"]["SNSTopicArn"].endswith(":topic")
    assert client.started["FeatureTypes"] == ["FORMS", "TABLES"]


def test_textract_results_are_paginated_by_page() -> None:
    adapter = AwsTextractOcr(FakeTextract(), sns_topic_arn="topic", publish_role_arn="role")
    assert adapter.get_page_texts("job-123") == ["Page one", "Page two"]
