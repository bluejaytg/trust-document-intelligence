import os

import boto3

from services.api.app.integrations.aws.bedrock import AwsBedrockExtractor
from services.api.app.integrations.aws.comprehend import AwsComprehendSanitizer
from services.api.app.integrations.aws.textract import AwsTextractOcr
from services.api.app.services.aws_document_processor import AwsDocumentProcessor
from services.api.app.services.aws_state_repository import AwsStateRepository


def build_processor() -> AwsDocumentProcessor:
    region = os.environ["AWS_REGION"]
    session = boto3.session.Session(region_name=region)
    dynamodb = session.resource("dynamodb")
    state = AwsStateRepository(dynamodb.Table(os.environ["STATE_TABLE"]))
    textract = AwsTextractOcr(
        session.client("textract"),
        sns_topic_arn=os.environ["TEXTRACT_SNS_TOPIC_ARN"],
        publish_role_arn=os.environ["TEXTRACT_PUBLISH_ROLE_ARN"],
    )
    sanitizer = AwsComprehendSanitizer(
        session.client("comprehend"),
        score_threshold=float(os.getenv("PII_SCORE_THRESHOLD", "0.80")),
    )
    extractor = AwsBedrockExtractor(
        session.client("bedrock-runtime"),
        model_id=os.environ["BEDROCK_MODEL_ID"],
    )
    return AwsDocumentProcessor(
        s3_client=session.client("s3"),
        textract=textract,
        sanitizer=sanitizer,
        extractor=extractor,
        state=state,
        max_document_bytes=int(os.getenv("MAX_DOCUMENT_MB", "10")) * 1024 * 1024,
    )
