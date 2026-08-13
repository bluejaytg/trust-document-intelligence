from collections import defaultdict


class AwsTextractOcr:
    def __init__(self, client, *, sns_topic_arn: str, publish_role_arn: str) -> None:
        self.client = client
        self.sns_topic_arn = sns_topic_arn
        self.publish_role_arn = publish_role_arn

    def start(
        self,
        *,
        bucket: str,
        object_key: str,
        client_request_token: str,
        job_tag: str,
    ) -> str:
        response = self.client.start_document_analysis(
            DocumentLocation={"S3Object": {"Bucket": bucket, "Name": object_key}},
            FeatureTypes=["FORMS", "TABLES"],
            ClientRequestToken=client_request_token[:64],
            JobTag=job_tag[:64],
            NotificationChannel={
                "SNSTopicArn": self.sns_topic_arn,
                "RoleArn": self.publish_role_arn,
            },
        )
        return response["JobId"]

    def get_page_texts(self, job_id: str) -> list[str]:
        lines_by_page: dict[int, list[str]] = defaultdict(list)
        next_token: str | None = None
        while True:
            kwargs = {"JobId": job_id, "MaxResults": 1000}
            if next_token:
                kwargs["NextToken"] = next_token
            response = self.client.get_document_analysis(**kwargs)
            if response.get("JobStatus") != "SUCCEEDED":
                raise RuntimeError(f"Textract job is not complete: {response.get('JobStatus')}")
            for block in response.get("Blocks", []):
                if block.get("BlockType") == "LINE" and block.get("Text"):
                    page = int(block.get("Page", 1))
                    lines_by_page[page].append(block["Text"])
            next_token = response.get("NextToken")
            if not next_token:
                break
        return ["\n".join(lines_by_page[page]) for page in sorted(lines_by_page)]
